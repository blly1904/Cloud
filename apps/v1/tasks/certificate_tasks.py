"""
证书定时任务

"""
import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from v1.tasks.dynamic_scheduler import execute_celery_task

logger = logging.getLogger(__name__)


def _do_check_certificate_renewal():
    """
    业务函数：检查即将过期的证书并触发续签
    检查 30 天内即将过期的证书，标记为需要续签
    """
    from v1.models.certificate import Certificate, CertificateOperationLog

    threshold = timezone.now() + timedelta(days=30)
    certs_to_renew = Certificate.objects.filter(
        status="active",
        auto_renew=True,
        not_after__lte=threshold,
        not_after__gt=timezone.now(),
        renewal_reminder_sent=False,
    ).select_related("domain", "domain__business_line")

    renewal_list = []
    for cert in certs_to_renew:
        # 触发续签任务
        trigger_renewal.delay(cert.id)
        renewal_list.append(
            {
                "certificate_id": cert.id,
                "domain": cert.domain.domain,
                "expires_at": cert.not_after.isoformat(),
                "days_remaining": cert.days_until_expiry,
            }
        )

        # 标记已发送提醒
        cert.renewal_reminder_sent = True
        cert.save(update_fields=["renewal_reminder_sent"])

        logger.info(
            f"Certificate renewal triggered: {cert.domain.domain}, "
            f"expires in {cert.days_until_expiry} days"
        )

    return {
        "renewal_triggered": len(renewal_list),
        "certificates": renewal_list,
    }


def _do_trigger_renewal(certificate_id: int):
    """业务函数：触发单个证书续签（仅记录日志，对接 CA API 留给具体实现）"""
    from v1.models.certificate import Certificate, CertificateOperationLog

    try:
        cert = Certificate.objects.select_related("domain").get(id=certificate_id)

        # TODO: 调用 CA API 进行续签（如 Let's Encrypt、AWS ACM 等）
        # renewal_result = letsencrypt.renew(cert)

        logger.info(
            f"Certificate renewal task triggered for: {cert.domain.domain} "
            f"(ID: {certificate_id})"
        )

        CertificateOperationLog.objects.create(
            certificate=cert,
            operation_type="renew",
            detail={
                "message": "续签任务已触发",
                "triggered_at": timezone.now().isoformat(),
            },
        )

        return {"success": True, "certificate_id": certificate_id}

    except Certificate.DoesNotExist:
        logger.error(f"Certificate not found: {certificate_id}")
        return {"success": False, "error": "Certificate not found"}
    except Exception as e:
        logger.error(f"Certificate renewal failed: {e}")
        return {"success": False, "error": str(e)}


def _do_generate_daily_stats():
    """业务函数：按业务线和过期分档统计当日证书分布"""
    from v1.models.certificate import Certificate, CertificateStats
    from v1.models.domain import BusinessLine

    today = timezone.now().date()
    stats_created = []

    for business_line in BusinessLine.objects.filter(status="active"):
        certs = Certificate.objects.filter(
            domain__business_line=business_line,
            status="active",
        )

        counts = {
            "tier_7": 0,
            "tier_30": 0,
            "tier_90": 0,
            "tier_other": 0,
        }

        for cert in certs:
            tier = cert.expiry_tier
            if tier == "expired":
                continue
            if tier in counts:
                counts[tier] += 1

        stat, created = CertificateStats.objects.update_or_create(
            business_line=business_line,
            stat_date=today,
            defaults={
                "tier_7_count": counts["tier_7"],
                "tier_30_count": counts["tier_30"],
                "tier_90_count": counts["tier_90"],
                "tier_other_count": counts["tier_other"],
                "total_count": sum(counts.values()),
            },
        )
        stats_created.append(
            {
                "business_line": business_line.name,
                "created": created,
                "updated": not created,
                "counts": counts,
            }
        )

        logger.info(
            f"Certificate stats updated for {business_line.name}: "
            f"total={sum(counts.values())}, "
            f"tier_7={counts['tier_7']}, "
            f"tier_30={counts['tier_30']}, "
            f"tier_90={counts['tier_90']}, "
            f"tier_other={counts['tier_other']}"
        )

    return {"date": today.isoformat(), "stats": stats_created}


def _do_verify_all_certificates():
    """业务函数：批量验证所有证书的可用性（并行）"""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    from v1.models.certificate import Certificate
    from v1.api.certificate import check_certificate

    certs = list(
        Certificate.objects.filter(status="active").select_related("domain")
    )
    if not certs:
        return {"total": 0, "reachable": 0, "valid": 0, "results": []}

    # 探测项域名收集 - 并行探测（I/O 密集，线程池较合适）
    domains = [c.domain.domain for c in certs]

    def probe(d):
        try:
            return d, check_certificate(d, 443)
        except Exception as e:
            return d, {"domain": d, "reachable": False, "valid": False, "error": str(e)}

    check_results: dict[str, dict] = {}
    # 最多 16 个并发，避免拉爆出口流量
    max_workers = min(16, len(domains))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(probe, d) for d in domains]
        for fut in as_completed(futures):
            d, r = fut.result()
            check_results[d] = r

    # 按 cert 顺序写库
    results = []
    matched_count = 0
    for cert in certs:
        result = check_results.get(cert.domain.domain, {})
        # 与库内 not_after 对账
        if result.get("not_after") and cert.not_after:
            try:
                from datetime import datetime as _dt
                remote = _dt.fromisoformat(result["not_after"])
                result["db_not_after"] = cert.not_after.isoformat()
                result["db_remote_match"] = (
                    remote.date() == cert.not_after.date()
                )
                if result["db_remote_match"]:
                    matched_count += 1
            except Exception:
                pass

        cert.last_verify_time = timezone.now()
        cert.last_verify_result = "valid" if result.get("valid") else "invalid"
        cert.save(update_fields=["last_verify_time", "last_verify_result"])

        results.append(
            {
                "certificate_id": cert.id,
                "domain": cert.domain.domain,
                "result": result,
            }
        )

    valid_count = sum(1 for r in results if r["result"].get("valid"))
    reachable_count = sum(1 for r in results if r["result"].get("reachable"))

    logger.info(
        f"Certificate verification completed: "
        f"{len(results)} total, "
        f"{reachable_count} reachable, "
        f"{valid_count} valid, "
        f"{matched_count} matched with DB"
    )

    return {
        "total": len(results),
        "reachable": reachable_count,
        "valid": valid_count,
        "db_matched": matched_count,
        "results": results,
    }


@shared_task(name="v1.tasks.certificate_tasks.check_certificate_renewal")
def check_certificate_renewal():
    """Celery 入口：每8小时执行一次"""
    return execute_celery_task(
        "v1.tasks.certificate_tasks.check_certificate_renewal",
        _do_check_certificate_renewal,
    )


@shared_task(name="v1.tasks.certificate_tasks.trigger_renewal")
def trigger_renewal(certificate_id: int):
    """Celery 入口：触发单个证书续签"""
    return execute_celery_task(
        "v1.tasks.certificate_tasks.trigger_renewal",
        _do_trigger_renewal,
        certificate_id,
    )


@shared_task(name="v1.tasks.certificate_tasks.generate_daily_certificate_stats")
def generate_daily_certificate_stats():
    """Celery 入口：每天00:00生成证书统计"""
    return execute_celery_task(
        "v1.tasks.certificate_tasks.generate_daily_certificate_stats",
        _do_generate_daily_stats,
    )


@shared_task(name="v1.tasks.certificate_tasks.verify_all_certificates")
def verify_all_certificates():
    """Celery 入口：批量验证所有证书"""
    return execute_celery_task(
        "v1.tasks.certificate_tasks.verify_all_certificates",
        _do_verify_all_certificates,
    )
