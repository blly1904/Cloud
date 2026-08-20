"""
请求耗时统计中间件
"""
import logging
import time
from typing import Callable

from django.http import HttpRequest, HttpResponse

logger = logging.getLogger(__name__)


class RequestMetricsMiddleware:
    """
    请求耗时统计中间件

    统计每个请求的处理时间，并记录到日志
    可选保存到数据库用于统计分析
    """

    def __init__(self, get_response: Callable):
        self.get_response = get_response
        self.slow_request_threshold_ms = 1000  # 慢请求阈值：1秒

    def __call__(self, request: HttpRequest) -> HttpResponse:
        # 记录开始时间
        start_time = time.perf_counter()

        # 处理请求
        response = self.get_response(request)

        # 计算耗时
        duration_ms = (time.perf_counter() - start_time) * 1000

        # 添加耗时头信息
        response["X-Request-Duration-Ms"] = f"{duration_ms:.2f}"

        # 记录日志
        self._log_request(request, response, duration_ms)

        # 保存到数据库（可选，根据配置决定）
        self._save_request_metrics(request, response, duration_ms)

        return response

    def _log_request(
        self, request: HttpRequest, response: HttpResponse, duration_ms: float
    ):
        """记录请求日志"""

        # 获取用户信息
        user = getattr(request, "user", None)
        user_id = (
            user.id if user and getattr(user, "is_authenticated", False) else "anonymous"
        )

        # 构建日志信息
        log_data = {
            "method": request.method,
            "path": request.path,
            "status_code": response.status_code,
            "duration_ms": round(duration_ms, 2),
            "user_id": user_id,
            "remote_addr": self._get_client_ip(request),
        }

        # 根据耗时级别使用不同的日志级别
        if duration_ms > self.slow_request_threshold_ms:
            logger.warning(f"Slow request detected: {log_data}")
        else:
            logger.info(
                f"Request: {request.method} {request.path} "
                f"completed in {duration_ms:.2f}ms ({response.status_code})"
            )

    def _get_client_ip(self, request: HttpRequest) -> str:
        """获取客户端IP"""
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "unknown")

    def _save_request_metrics(
        self, request: HttpRequest, response: HttpResponse, duration_ms: float
    ):
        """保存请求指标到数据库"""
        try:
            from v1.models.system import RequestMetrics

            tenant = getattr(request, "tenant", None)
            user = getattr(request, "account", None)  # 使用 account 而非 user

            RequestMetrics.objects.create(
                tenant=tenant,
                user=user if user and getattr(user, "is_authenticated", False) else None,
                method=request.method,
                path=request.path[:255],
                status_code=response.status_code,
                duration_ms=duration_ms,
            )
        except Exception:
            # 不影响主流程，但记录异常以便排查
            logger.exception("保存 RequestMetrics 失败: path=%s", request.path)
