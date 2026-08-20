# -*- coding: utf-8 -*-
"""
服务健康模块 - API 接口
"""
import time
import logging
import re
import requests
from typing import Optional

from django.utils import timezone
from django.db.models import Avg, Count
from datetime import timedelta
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from v1.models.service import Service, ServiceTeam, ServiceHealthLog, ServiceHealthStats
from v1.serializers.service import (
    ServiceTeamSerializer,
    ServiceTeamSimpleSerializer,
    ServiceListSerializer,
    ServiceDetailSerializer,
    ServiceCreateSerializer,
    ServiceTokenSerializer,
    ServiceHealthLogSerializer,
    ServiceHealthLogCreateSerializer,
    HealthCheckRequestSerializer,
    HealthCheckResultSerializer,
    ServiceHealthStatsSerializer,
    HealthStatsQuerySerializer,
)
from v1.core.permissions import get_tenant_filter
from v1.core.permissions import apply_data_scope

logger = logging.getLogger(__name__)


def build_health_check_url(url: str, health_check_path: str) -> str:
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


class ServiceTeamViewSet(viewsets.ModelViewSet):
    """负责团队 CRUD"""

    queryset = ServiceTeam.objects.all()
    serializer_class = ServiceTeamSerializer

    @extend_schema(tags=['服务健康'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = get_tenant_filter(self.request, queryset)
        queryset = apply_data_scope(queryset, self.request, "tenant_id")

        # 状态过滤
        status_filter = self.request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # 搜索
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(name__icontains=search)

        return queryset.order_by("-id")

    def get_serializer_class(self):
        if self.action == "list":
            return ServiceTeamSerializer
        if self.action == "options":
            return ServiceTeamSimpleSerializer
        return ServiceTeamSerializer

    @extend_schema(tags=['服务健康'])
    @action(detail=False, methods=["get"])
    def options(self, request):
        """下拉选项"""
        queryset = self.get_queryset()
        serializer = ServiceTeamSimpleSerializer(queryset, many=True)
        return Response(serializer.data)


class ServiceViewSet(viewsets.ModelViewSet):
    """HTTP 服务 CRUD"""

    queryset = Service.objects.all()

    @extend_schema(tags=['服务健康'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    def get_serializer_class(self):
        if self.action == "list":
            return ServiceListSerializer
        if self.action == "retrieve":
            return ServiceDetailSerializer
        if self.action in ["create", "update", "partial_update"]:
            return ServiceCreateSerializer
        return ServiceListSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = get_tenant_filter(self.request, queryset)
        queryset = apply_data_scope(queryset, self.request, "tenant_id")

        # 环境过滤
        environment = self.request.query_params.get("environment")
        if environment:
            queryset = queryset.filter(environment=environment)

        # 团队过滤
        team_id = self.request.query_params.get("team_id")
        if team_id:
            queryset = queryset.filter(team_id=team_id)

        # 状态过滤
        status_filter = self.request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # 健康状态过滤
        health_status = self.request.query_params.get("health_status")
        if health_status:
            queryset = queryset.filter(last_check_status=health_status)

        # 搜索
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(name__icontains=search)

        return queryset.select_related("team", "tenant").order_by("-id")

    def perform_create(self, serializer):
        tenant = getattr(self.request, "tenant", None)
        account = getattr(self.request, "account", None)
        service = serializer.save(tenant=tenant)
        # 创建时自动生成 Token
        token = service.generate_token()
        service.set_token(token)

    @extend_schema(tags=['服务健康'])
    @action(detail=True, methods=["post"])
    def health_check(self, request, pk=None):
        """
        手动触发健康检查

        POST /api/v1/health/services/{id}/health_check/
        """
        service = self.get_object()
        serializer = HealthCheckRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        check_token = serializer.validated_data.get("check_token", False)

        result = self._perform_health_check(service, check_token=check_token)

        # 记录日志
        ServiceHealthLog.objects.create(
            service=service,
            status_code=result.get("status_code"),
            is_healthy=result["is_healthy"],
            response_time_ms=result.get("response_time_ms"),
            error_message=result.get("error_message", ""),
            response_body_preview=result.get("response_body_preview", ""),
            checked_at=result["checked_at"],
        )

        # 更新服务状态
        service.last_check_time = result["checked_at"]
        service.last_check_status = "healthy" if result["is_healthy"] else "unhealthy"
        service.last_check_response_time = result.get("response_time_ms")
        service.save(update_fields=["last_check_time", "last_check_status", "last_check_response_time", "updated_at"])

        return Response(result)

    def _perform_health_check(self, service: Service, check_token: bool = False) -> dict:
        """执行健康检查"""
        url = build_health_check_url(service.url, service.health_check_path)
        headers = {}

        if check_token and service.encrypted_token:
            token = service.get_token()
            headers["X-Health-Check-Token"] = token

        start_time = time.perf_counter()
        checked_at = timezone.now()
        result = {
            "service_id": service.id,
            "service_name": service.name,
            "url": service.url,
            "health_check_path": service.health_check_path,
            "is_healthy": False,
            "status_code": None,
            "response_time_ms": None,
            "error_message": "",
            "response_body_preview": "",
            "checked_at": checked_at,
        }

        try:
            response = requests.get(
                url,
                timeout=service.timeout_seconds,
                headers=headers,
                allow_redirects=True,
            )

            response_time_ms = int((time.perf_counter() - start_time) * 1000)
            result["response_time_ms"] = response_time_ms
            result["status_code"] = response.status_code

            # 判断是否健康
            expected_codes = service.expected_status_codes or []
            if expected_codes:
                result["is_healthy"] = response.status_code in expected_codes
            else:
                result["is_healthy"] = 200 <= response.status_code < 300

            # 保存响应体预览
            result["response_body_preview"] = response.text[:500] if response.text else ""

        except requests.Timeout:
            result["error_message"] = f"请求超时 ({service.timeout_seconds}s)"
        except requests.ConnectionError as e:
            result["error_message"] = f"连接失败: {str(e)}"
        except Exception as e:
            result["error_message"] = f"检查异常: {str(e)}"

        return result

    @extend_schema(tags=['服务健康'])
    @action(detail=True, methods=["post"])
    def token(self, request, pk=None):
        """
        Token 管理操作

        POST /api/v1/health/services/{id}/token/
        Body: {"action": "generate" | "reveal"}
        """
        service = self.get_object()
        serializer = ServiceTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action_type = serializer.validated_data["action"]

        if action_type == "generate":
            token = service.generate_token()
            service.set_token(token)
            return Response({
                "message": "Token 已重新生成",
                "token": token,  # 只在生成时返回完整 Token
            })

        elif action_type == "reveal":
            token = service.get_token()
            return Response({
                "token": token,
                "token_created_at": service.token_created_at,
                "token_last_reset_at": service.token_last_reset_at,
            })

        return Response({"error": "未知操作"}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(tags=['服务健康'])
    @action(detail=False, methods=["get"])
    def stats(self, request):
        """
        获取所有服务的健康率统计

        GET /api/v1/health/services/stats/
        """
        environment = request.query_params.get("environment")
        team_id = request.query_params.get("team_id")

        queryset = self.get_queryset()
        if environment:
            queryset = queryset.filter(environment=environment)
        if team_id:
            queryset = queryset.filter(team_id=team_id)

        cutoff = timezone.now() - timedelta(hours=24)
        stats_data = []

        for service in queryset:
            logs = service.health_logs.filter(checked_at__gte=cutoff)
            total = logs.count()
            if total == 0:
                health_rate = None
                avg_response_time = None
            else:
                healthy_count = logs.filter(is_healthy=True).count()
                health_rate = round((healthy_count / total) * 100, 2)
                avg_response_time = logs.aggregate(avg=Avg("response_time_ms"))["avg"]

            stats_data.append({
                "service_id": service.id,
                "service_name": service.name,
                "environment": service.environment,
                "team_id": service.team_id,
                "team_name": service.team.name if service.team else None,
                "last_check_status": service.last_check_status,
                "last_check_time": service.last_check_time,
                "total_checks_24h": total,
                "health_rate_24h": health_rate,
                "avg_response_time_ms": round(avg_response_time, 2) if avg_response_time else None,
            })

        return Response(stats_data)


class ServiceHealthLogViewSet(viewsets.ReadOnlyModelViewSet):
    """健康检查日志查询（只读）"""

    queryset = ServiceHealthLog.objects.all()
    serializer_class = ServiceHealthLogSerializer

    @extend_schema(tags=['服务健康'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()

        service_id = self.request.query_params.get("service_id")
        if service_id:
            queryset = queryset.filter(service_id=service_id)

        is_healthy = self.request.query_params.get("is_healthy")
        if is_healthy is not None:
            queryset = queryset.filter(is_healthy=is_healthy.lower() == "true")

        start_time = self.request.query_params.get("start_time")
        if start_time:
            queryset = queryset.filter(checked_at__gte=start_time)

        end_time = self.request.query_params.get("end_time")
        if end_time:
            queryset = queryset.filter(checked_at__lte=end_time)

        # 权限过滤
        queryset = get_tenant_filter(self.request, queryset)

        return queryset.select_related("service").order_by("-checked_at")


class ServiceHealthStatsViewSet(viewsets.ReadOnlyModelViewSet):
    """健康率统计查询（只读）"""

    queryset = ServiceHealthStats.objects.all()
    serializer_class = ServiceHealthStatsSerializer

    @extend_schema(tags=['服务健康'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['服务健康'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = get_tenant_filter(self.request, queryset)
        queryset = apply_data_scope(queryset, self.request, "tenant_id")

        serializer = HealthStatsQuerySerializer(data=self.request.query_params)
        serializer.is_valid(raise_exception=True)
        params = serializer.validated_data

        if params.get("environment"):
            queryset = queryset.filter(environment=params["environment"])
        if params.get("team_id"):
            queryset = queryset.filter(team_id=params["team_id"])
        if params.get("service_id"):
            queryset = queryset.filter(service_id=params["service_id"])
        if params.get("start_date"):
            queryset = queryset.filter(stats_date__gte=params["start_date"])
        if params.get("end_date"):
            queryset = queryset.filter(stats_date__lte=params["end_date"])

        return queryset.select_related("service", "team", "tenant").order_by("-stats_date")


class BatchHealthCheckView(APIView):
    """
    批量健康检查

    POST /api/v1/health/batch-check/
    """

    @extend_schema(tags=['服务健康'])
    def post(self, request):
        service_ids = request.data.get("service_ids", [])
        environment = request.data.get("environment")
        check_token = request.data.get("check_token", False)

        queryset = Service.objects.filter(status="active")
        queryset = get_tenant_filter(request, queryset)
        queryset = apply_data_scope(queryset, request, "tenant_id")

        if service_ids:
            queryset = queryset.filter(id__in=service_ids)
        elif environment:
            queryset = queryset.filter(environment=environment)
        else:
            return Response(
                {"error": "请提供 service_ids 或 environment"},
                status=status.HTTP_400_BAD_REQUEST
            )

        results = []
        for service in queryset:
            service_view = ServiceViewSet()
            service_view.request = request
            result = service_view._perform_health_check(service, check_token=check_token)

            # 记录日志
            ServiceHealthLog.objects.create(
                service=service,
                status_code=result.get("status_code"),
                is_healthy=result["is_healthy"],
                response_time_ms=result.get("response_time_ms"),
                error_message=result.get("error_message", ""),
                response_body_preview=result.get("response_body_preview", ""),
                checked_at=result["checked_at"],
            )

            # 更新服务状态
            service.last_check_time = result["checked_at"]
            service.last_check_status = "healthy" if result["is_healthy"] else "unhealthy"
            service.last_check_response_time = result.get("response_time_ms")
            service.save(update_fields=["last_check_time", "last_check_status", "last_check_response_time", "updated_at"])

            results.append(result)

        healthy_count = sum(1 for r in results if r["is_healthy"])
        return Response({
            "total": len(results),
            "healthy": healthy_count,
            "unhealthy": len(results) - healthy_count,
            "results": results,
        })
