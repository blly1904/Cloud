"""
数据库实例定时任务
"""
import logging

from celery import shared_task
from django.utils import timezone

from v1.core.crypto import CertificateKeyManager
from v1.serializers.instance import generate_random_password
from v1.tasks.dynamic_scheduler import execute_celery_task, log_info

logger = logging.getLogger(__name__)


def _do_rotate_instance_passwords():
    """
    业务函数：随机轮换每个实例的所有账号密码
    """
    from v1.models.instance import InstanceAccount

    threshold = timezone.now()
    accounts_to_rotate = InstanceAccount.objects.filter(
        is_active=True,
    ).select_related("instance")

    rotated_count = 0
    failed_count = 0
    results = []

    for account in accounts_to_rotate:
        should_rotate = False

        if account.last_rotation_time:
            hours_since_rotation = (
                threshold - account.last_rotation_time
            ).total_seconds() / 3600
            should_rotate = hours_since_rotation >= account.rotation_interval_hours
        else:
            should_rotate = True

        if should_rotate:
            try:
                new_password = generate_random_password(32)
                encrypted_password, password_hash = CertificateKeyManager.encrypt_private_key(
                    new_password
                )

                account.encrypted_password = encrypted_password
                account.password_hash = password_hash
                account.last_rotation_time = threshold
                account.save()

                rotated_count += 1
                results.append(
                    {
                        "account_id": account.id,
                        "username": account.username,
                        "instance": str(account.instance),
                        "status": "rotated",
                    }
                )

                logger.info(
                    f"Password rotated for account {account.username} "
                    f"on instance {account.instance}"
                )

            except Exception as e:
                failed_count += 1
                results.append(
                    {
                        "account_id": account.id,
                        "username": account.username,
                        "instance": str(account.instance),
                        "status": "failed",
                        "error": str(e),
                    }
                )
                logger.error(
                    f"Failed to rotate password for account {account.username}: {e}"
                )

    logger.info(
        f"Password rotation completed: {rotated_count} rotated, {failed_count} failed"
    )

    return {
        "total": accounts_to_rotate.count(),
        "rotated": rotated_count,
        "failed": failed_count,
        "results": results,
    }


def _do_generate_daily_instance_stats():
    """
    业务函数：按部门和集群维度统计实例数量
    """
    from v1.models.instance import (
        DatabaseInstance,
        InstanceStats,
        InstanceDepartment,
        DatabaseCluster,
    )

    today = timezone.now().date()
    stats_created = []

    for tenant in DatabaseInstance.objects.values_list("tenant", flat=True).distinct():
        instances = DatabaseInstance.objects.filter(tenant_id=tenant, is_active=True)

        for department in InstanceDepartment.objects.filter(tenant_id=tenant, status=True):
            for db_type in instances.values_list("db_type", flat=True).distinct():
                dept_instances = instances.filter(
                    department=department, db_type=db_type
                )

                if dept_instances.exists():
                    stat, created = InstanceStats.objects.update_or_create(
                        tenant_id=tenant,
                        stat_date=today,
                        department=department,
                        cluster=None,
                        db_type=db_type,
                        defaults={
                            "total_count": dept_instances.count(),
                            "online_count": dept_instances.filter(status="online").count(),
                            "offline_count": dept_instances.filter(status="offline").count(),
                            "error_count": dept_instances.filter(status="error").count(),
                        },
                    )
                    stats_created.append(
                        {
                            "tenant_id": tenant,
                            "department": department.name,
                            "db_type": db_type,
                            "created": created,
                            "updated": not created,
                        }
                    )

        for cluster in DatabaseCluster.objects.filter(tenant_id=tenant, status=True):
            for db_type in instances.values_list("db_type", flat=True).distinct():
                cluster_instances = instances.filter(
                    cluster=cluster, db_type=db_type
                )

                if cluster_instances.exists():
                    stat, created = InstanceStats.objects.update_or_create(
                        tenant_id=tenant,
                        stat_date=today,
                        department=None,
                        cluster=cluster,
                        db_type=db_type,
                        defaults={
                            "total_count": cluster_instances.count(),
                            "online_count": cluster_instances.filter(status="online").count(),
                            "offline_count": cluster_instances.filter(status="offline").count(),
                            "error_count": cluster_instances.filter(status="error").count(),
                        },
                    )
                    stats_created.append(
                        {
                            "tenant_id": tenant,
                            "cluster": cluster.name,
                            "db_type": db_type,
                            "created": created,
                            "updated": not created,
                        }
                    )

        logger.info(
            f"Instance stats generated for tenant {tenant}: "
            f"{len([s for s in stats_created if s.get('tenant_id') == tenant])} records"
        )

    return {
        "date": today.isoformat(),
        "total_records": len(stats_created),
        "details": stats_created,
    }


def _do_probe_all_instances():
    """
    业务函数：探测所有实例的端口可达性
    可通过 Celery Beat 定时触发（如每5分钟）
    """
    from v1.models.instance import DatabaseInstance, InstanceProbeLog
    from v1.api.instance import probe_port

    instances = DatabaseInstance.objects.filter(is_active=True)
    results = []

    for instance in instances:
        result = probe_port(instance.host, instance.port)

        response_time_ms = result.get("response_time_ms")
        is_reachable = result.get("is_reachable", False)
        error_message = result.get("error_message", "")

        instance.last_check_time = timezone.now()
        instance.last_check_result = "reachable" if is_reachable else "unreachable"

        if not is_reachable and instance.status == "online":
            instance.status = "offline"
            logger.warning(
                f"Instance {instance.name} ({instance.host}:{instance.port}) "
                f"is not reachable"
            )

        instance.save(update_fields=["last_check_time", "last_check_result", "status"])

        InstanceProbeLog.objects.create(
            tenant=instance.tenant,
            instance=instance,
            is_reachable=is_reachable,
            response_time_ms=response_time_ms,
            error_message=error_message,
        )

        results.append(
            {
                "instance_id": instance.id,
                "instance_name": instance.name,
                "host": instance.host,
                "port": instance.port,
                "is_reachable": is_reachable,
                "response_time_ms": response_time_ms,
                "error_message": error_message,
            }
        )

    reachable_count = sum(1 for r in results if r["is_reachable"])

    logger.info(
        f"Instance probe completed: {len(results)} total, {reachable_count} reachable"
    )

    return {
        "total": len(results),
        "reachable": reachable_count,
        "unreachable": len(results) - reachable_count,
        "results": results,
    }


def _do_probe_single_instance(instance_id: int | None = None):
    """
    业务函数：探测单个或所有实例的端口可达性。

    Args:
        instance_id: 指定的实例 ID，传入 None/0 则遍历所有实例（等价于 probe_all_instances）

    用于手动触发或通过 API 调用。
    """
    from v1.models.instance import DatabaseInstance, InstanceProbeLog
    from v1.api.instance import probe_port

    if instance_id:
        try:
            instance = DatabaseInstance.objects.get(id=instance_id)
        except DatabaseInstance.DoesNotExist:
            logger.error(f"Instance not found: {instance_id}")
            return {"success": False, "error": "Instance not found"}

        result = probe_port(instance.host, instance.port)

        response_time_ms = result.get("response_time_ms")
        is_reachable = result.get("is_reachable", False)
        error_message = result.get("error_message", "")

        instance.last_check_time = timezone.now()
        instance.last_check_result = "reachable" if is_reachable else "unreachable"

        if not is_reachable and instance.status == "online":
            instance.status = "offline"

        instance.save(update_fields=["last_check_time", "last_check_result", "status"])

        InstanceProbeLog.objects.create(
            tenant=instance.tenant,
            instance=instance,
            is_reachable=is_reachable,
            response_time_ms=response_time_ms,
            error_message=error_message,
        )

        logger.info(
            f"Instance {instance.name} ({instance.host}:{instance.port}) "
            f"probe result: {'reachable' if is_reachable else 'unreachable'}"
        )

        return {
            "success": True,
            "instance_id": instance_id,
            "instance_name": instance.name,
            "host": instance.host,
            "port": instance.port,
            "is_reachable": is_reachable,
            "response_time_ms": response_time_ms,
            "error_message": error_message,
        }

    # 未指定 instance_id：遍历所有实例
    instances = DatabaseInstance.objects.filter(is_active=True)
    results = []

    for instance in instances:
        result = probe_port(instance.host, instance.port)

        response_time_ms = result.get("response_time_ms")
        is_reachable = result.get("is_reachable", False)
        error_message = result.get("error_message", "")

        instance.last_check_time = timezone.now()
        instance.last_check_result = "reachable" if is_reachable else "unreachable"

        if not is_reachable and instance.status == "online":
            instance.status = "offline"

        instance.save(update_fields=["last_check_time", "last_check_result", "status"])

        InstanceProbeLog.objects.create(
            tenant=instance.tenant,
            instance=instance,
            is_reachable=is_reachable,
            response_time_ms=response_time_ms,
            error_message=error_message,
        )

        results.append(
            {
                "instance_id": instance.id,
                "instance_name": instance.name,
                "host": instance.host,
                "port": instance.port,
                "is_reachable": is_reachable,
                "response_time_ms": response_time_ms,
                "error_message": error_message,
            }
        )

    reachable_count = sum(1 for r in results if r["is_reachable"])
    logger.info(
        f"Instance probe (single -> all) completed: {len(results)} total, {reachable_count} reachable"
    )

    return {
        "success": True,
        "mode": "all",
        "total": len(results),
        "reachable": reachable_count,
        "unreachable": len(results) - reachable_count,
        "results": results,
    }


@shared_task(name="v1.tasks.instance_tasks.rotate_instance_passwords")
def rotate_instance_passwords():
    """Celery 入口：每 12 小时执行一次，随机轮换所有实例账号密码"""
    return execute_celery_task(
        "v1.tasks.instance_tasks.rotate_instance_passwords",
        _do_rotate_instance_passwords,
    )


@shared_task(name="v1.tasks.instance_tasks.generate_daily_instance_stats")
def generate_daily_instance_stats():
    """Celery 入口：每天 00:00 执行，按部门/集群维度统计实例数量"""
    return execute_celery_task(
        "v1.tasks.instance_tasks.generate_daily_instance_stats",
        _do_generate_daily_instance_stats,
    )


@shared_task(name="v1.tasks.instance_tasks.probe_all_instances")
def probe_all_instances():
    """Celery 入口：每 5 分钟执行一次，探测所有实例端口可达性"""
    return execute_celery_task(
        "v1.tasks.instance_tasks.probe_all_instances",
        _do_probe_all_instances,
    )


@shared_task(name="v1.tasks.instance_tasks.probe_single_instance")
def probe_single_instance(instance_id: int | None = None):
    """Celery 入口：手动触发，探测单个实例端口可达性。
    """
    return execute_celery_task(
        "v1.tasks.instance_tasks.probe_single_instance",
        _do_probe_single_instance,
        instance_id,
    )