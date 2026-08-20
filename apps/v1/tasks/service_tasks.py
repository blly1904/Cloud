# -*- coding: utf-8 -*-
"""
服务健康 - 定时任务
"""
import logging
import re
import time
import requests
from decimal import Decimal
from datetime import timedelta
from typing import List

from celery import shared_task
from django.db import transaction
from django.db.models import Avg, Count
from django.utils import timezone

from v1.models.service import Service, ServiceHealthLog, ServiceHealthStats
from v1.tasks.dynamic_scheduler import execute_celery_task, log_info, log_warning, log_error, log_debug

logger = logging.getLogger(__name__)


def _build_health_url(url: str, health_check_path: str) -> str:
    """拼装健康检查完整 URL，容忍历史脏数据。

    - url 缺少协议头时默认补 https://
    - health_check_path 不以 / 开头时自动补
    """
    base = (url or "").strip().rstrip("/")
    if base and not re.match(r"^https?://", base, re.IGNORECASE):
        base = "https://" + base
    path = (health_check_path or "").strip()
    if path and not path.startswith("/"):
        path = "/" + path
    return f"{base}{path}"


def reset_service_tokens():
    """
    重置所有服务的巡检 Token

    每隔 8 小时执行一次：
    1. 遍历所有启用的服务
    2. 生成新 Token 并加密存储
    3. 记录日志
    """
    log_info("=" * 50)
    log_info("开始执行：重置所有服务 Token")
    log_info("=" * 50)

    services = Service.objects.filter(status="active")
    total = services.count()
    success_count = 0
    failed_count = 0

    for service in services:
        try:
            new_token = service.generate_token()
            service.set_token(new_token)
            success_count += 1
            log_debug(f"服务 [{service.name}] Token 已重置")
        except Exception as e:
            failed_count += 1
            log_error(f"服务 [{service.name}] Token 重置失败: {e}")
            logger.exception(f"服务 Token 重置失败: {service.name}")

    log_info(f"Token 重置完成: 总计 {total}, 成功 {success_count}, 失败 {failed_count}")
    return {
        "total": total,
        "success": success_count,
        "failed": failed_count,
    }


def calculate_health_stats():
    """
    计算健康率统计

    每天 00:00 执行：
    1. 获取昨天的日期范围（24小时内）
    2. 按服务和团队维度统计
    3. 写入 ServiceHealthStats 表
    """
    log_info("=" * 50)
    log_info("开始执行：健康率统计")
    log_info("=" * 50)

    today = timezone.now().date()
    stats_date = today - timedelta(days=1)
    start_time = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
    end_time = start_time + timedelta(days=1)

    log_info(f"统计日期范围: {start_time} ~ {end_time}")

    services = Service.objects.filter(status="active")
    total = services.count()
    processed = 0

    for service in services:
        try:
            logs = ServiceHealthLog.objects.filter(
                service=service,
                checked_at__gte=start_time,
                checked_at__lt=end_time,
            )

            total_checks = logs.count()
            if total_checks == 0:
                log_debug(f"服务 [{service.name}] 无巡检记录，跳过")
                continue

            successful_checks = logs.filter(is_healthy=True).count()
            failed_checks = total_checks - successful_checks
            health_rate = round((successful_checks / total_checks) * 100, 2)

            avg_response_time = logs.aggregate(avg=Avg("response_time_ms"))["avg"] or 0

            # 使用事务确保原子性
            with transaction.atomic():
                stats, created = ServiceHealthStats.objects.update_or_create(
                    service=service,
                    stats_date=stats_date,
                    defaults={
                        "environment": service.environment,
                        "team": service.team,
                        "tenant": service.tenant,
                        "total_checks": total_checks,
                        "successful_checks": successful_checks,
                        "failed_checks": failed_checks,
                        "health_rate": Decimal(str(health_rate)),
                        "avg_response_time_ms": Decimal(str(round(avg_response_time, 2))),
                    },
                )

            action = "创建" if created else "更新"
            log_debug(f"服务 [{service.name}] 统计已{action}: 健康率 {health_rate}%")

        except Exception as e:
            log_error(f"服务 [{service.name}] 统计失败: {e}")
            logger.exception(f"健康率统计失败: {service.name}")

        processed += 1

    log_info(f"健康率统计完成: 处理 {processed} 个服务")
    return {
        "stats_date": str(stats_date),
        "processed": processed,
    }


def scheduled_health_check():
    """
    定时执行健康检查（可选，每小时执行一次）

    用于持续监控：
    1. 获取所有启用的服务
    2. 发送 HTTP 请求
    3. 记录日志
    4. 更新服务状态
    """
    log_info("开始执行：定时健康检查")

    services = Service.objects.filter(status="active")
    total = services.count()
    healthy_count = 0
    unhealthy_count = 0

    for service in services:
        try:
            result = _perform_check(service)

            ServiceHealthLog.objects.create(
                service=service,
                status_code=result.get("status_code"),
                is_healthy=result["is_healthy"],
                response_time_ms=result.get("response_time_ms"),
                error_message=result.get("error_message", ""),
                checked_at=result["checked_at"],
            )

            service.last_check_time = result["checked_at"]
            service.last_check_status = "healthy" if result["is_healthy"] else "unhealthy"
            service.last_check_response_time = result.get("response_time_ms")
            service.save(update_fields=["last_check_time", "last_check_status", "last_check_response_time", "updated_at"])

            if result["is_healthy"]:
                healthy_count += 1
            else:
                unhealthy_count += 1
                log_warning(f"服务 [{service.name}] 健康检查失败: {result.get('error_message', 'Unknown error')}")

            log_debug(f"服务 [{service.name}] 检查完成: {'健康' if result['is_healthy'] else '不健康'}")

        except Exception as e:
            unhealthy_count += 1
            log_error(f"服务 [{service.name}] 检查异常: {e}")
            logger.exception(f"定时健康检查异常: {service.name}")

    log_info(f"定时健康检查完成: 总计 {total}, 健康 {healthy_count}, 不健康 {unhealthy_count}")
    return {
        "total": total,
        "healthy": healthy_count,
        "unhealthy": unhealthy_count,
    }


def _perform_check(service: Service) -> dict:
    """执行单个服务健康检查"""
    url = _build_health_url(service.url, service.health_check_path)
    checked_at = timezone.now()
    result = {
        "is_healthy": False,
        "status_code": None,
        "response_time_ms": None,
        "error_message": "",
        "checked_at": checked_at,
    }

    try:
        start_time = time.perf_counter()
        response = requests.get(
            url,
            timeout=service.timeout_seconds,
            allow_redirects=True,
        )
        response_time_ms = int((time.perf_counter() - start_time) * 1000)

        result["response_time_ms"] = response_time_ms
        result["status_code"] = response.status_code

        expected_codes = service.expected_status_codes or []
        if expected_codes:
            result["is_healthy"] = response.status_code in expected_codes
        else:
            result["is_healthy"] = 200 <= response.status_code < 300

    except requests.Timeout:
        result["error_message"] = f"请求超时 ({service.timeout_seconds}s)"
    except requests.ConnectionError as e:
        result["error_message"] = f"连接失败: {str(e)}"
    except Exception as e:
        result["error_message"] = f"检查异常: {str(e)}"

    return result

@shared_task(name='v1.tasks.service_tasks.reset_service_tokens')
def reset_service_tokens_task():
    """Celery 入口：每 8 小时执行一次，重置所有服务的巡检 Token"""
    return execute_celery_task(
        'v1.tasks.service_tasks.reset_service_tokens',
        reset_service_tokens,
    )


@shared_task(name='v1.tasks.service_tasks.scheduled_health_check')
def scheduled_health_check_task():
    """Celery 入口：每 1 小时执行一次，巡检所有启用服务"""
    return execute_celery_task(
        'v1.tasks.service_tasks.scheduled_health_check',
        scheduled_health_check,
    )


@shared_task(name='v1.tasks.service_tasks.calculate_health_stats')
def calculate_health_stats_task():
    """Celery 入口：每天 00:00 执行，统计昨天的健康率"""
    return execute_celery_task(
        'v1.tasks.service_tasks.calculate_health_stats',
        calculate_health_stats,
    )
