"""
数据库实例管理 API 视图
"""
import socket
import time
from datetime import datetime

from django.db.models import Count
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from v1.core.permissions import require_role, require_permission
from v1.models.instance import (
    InstanceDepartment,
    DatabaseCluster,
    DatabaseInstance,
    InstanceAccount,
    InstanceStats,
    InstanceProbeLog,
)
from v1.serializers.instance import (
    InstanceDepartmentSerializer,
    InstanceDepartmentSimpleSerializer,
    DatabaseClusterSerializer,
    DatabaseClusterSimpleSerializer,
    DatabaseInstanceSerializer,
    DatabaseInstanceDetailSerializer,
    InstanceAccountSerializer,
    InstanceAccountCreateSerializer,
    InstanceStatsSerializer,
    InstanceProbeLogSerializer,
    InstanceStatsSummarySerializer,
    InstanceProbeResultSerializer,
)


def get_tenant_filter(request, queryset):
    """获取组织过滤"""
    tenant = getattr(request, "tenant", None)
    if tenant:
        return queryset.filter(tenant=tenant)
    return queryset


class InstanceDepartmentViewSet(viewsets.ModelViewSet):
    """部门视图集"""
    queryset = InstanceDepartment.objects.all()
    serializer_class = InstanceDepartmentSerializer
    filterset_fields = ["status", "parent"]
    search_fields = ["name", "code"]
    ordering_fields = ["id", "name", "code", "created_at"]

    class Pagination(PageNumberPagination):
        page_size = 10
        page_size_query_param = 'page_size'
        max_page_size = 100

    pagination_class = Pagination

    def get_queryset(self):
        queryset = super().get_queryset()
        return get_tenant_filter(self.request, queryset)

    def get_serializer_class(self):
        if self.action == "select_options":
            return InstanceDepartmentSimpleSerializer
        return InstanceDepartmentSerializer

    def perform_create(self, serializer):
        tenant = getattr(self.request, "tenant", None)
        serializer.save(tenant=tenant)

    @extend_schema(tags=['实例管理'], summary="获取部门下拉选项")
    @action(detail=False, methods=["get"])
    def select_options(self, request):
        """获取部门下拉选项"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(tags=['实例管理'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class DatabaseClusterViewSet(viewsets.ModelViewSet):
    """数据库集群视图集"""
    queryset = DatabaseCluster.objects.all()
    serializer_class = DatabaseClusterSerializer
    filterset_fields = ["status", "cluster_type"]
    search_fields = ["name", "code"]
    ordering_fields = ["id", "name", "code", "created_at"]

    class Pagination(PageNumberPagination):
        page_size = 10
        page_size_query_param = 'page_size'
        max_page_size = 100

    pagination_class = Pagination

    def get_queryset(self):
        queryset = super().get_queryset()
        return get_tenant_filter(self.request, queryset)

    def get_serializer_class(self):
        if self.action == "select_options":
            return DatabaseClusterSimpleSerializer
        return DatabaseClusterSerializer

    def perform_create(self, serializer):
        tenant = getattr(self.request, "tenant", None)
        serializer.save(tenant=tenant)

    @extend_schema(tags=['实例管理'], summary="获取集群下拉选项")
    @action(detail=False, methods=["get"])
    def select_options(self, request):
        """获取集群下拉选项"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(tags=['实例管理'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class DatabaseInstanceViewSet(viewsets.ModelViewSet):
    """数据库实例视图集"""
    queryset = DatabaseInstance.objects.select_related(
        "cluster", "department"
    ).all()
    serializer_class = DatabaseInstanceSerializer
    filterset_fields = ["cluster", "department", "db_type", "status", "is_active"]
    search_fields = ["name", "code", "host"]
    ordering_fields = ["id", "name", "code", "created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        return get_tenant_filter(self.request, queryset)

    def get_serializer_class(self):
        if self.action == "detail":
            return DatabaseInstanceDetailSerializer
        return DatabaseInstanceSerializer

    def perform_create(self, serializer):
        tenant = getattr(self.request, "tenant", None)
        serializer.save(tenant=tenant)

    @extend_schema(tags=['实例管理'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @extend_schema(tags=['实例管理'], summary="探测实例端口可达性")
    @action(detail=True, methods=["post"])
    def probe(self, request, pk=None):
        """探测实例端口是否可达"""
        instance = self.get_object()
        result = probe_port(instance.host, instance.port)

        response_time_ms = result.get("response_time_ms")
        is_reachable = result.get("is_reachable", False)
        error_message = result.get("error_message", "")

        instance.last_check_time = timezone.now()
        instance.last_check_result = "reachable" if is_reachable else "unreachable"
        instance.save(update_fields=["last_check_time", "last_check_result"])

        InstanceProbeLog.objects.create(
            tenant=instance.tenant,
            instance=instance,
            is_reachable=is_reachable,
            response_time_ms=response_time_ms,
            error_message=error_message,
        )

        result["instance_id"] = instance.id
        result["instance_name"] = instance.name

        serializer = InstanceProbeResultSerializer(result)
        return Response(serializer.data)

    @extend_schema(
        tags=['实例管理'],
        summary="批量探测实例端口",
        description="探测多个实例的端口可达性",
    )
    @action(detail=False, methods=["post"])
    def probe_batch(self, request):
        """批量探测多个实例"""
        instance_ids = request.data.get("instance_ids", [])
        if not instance_ids:
            return Response(
                {"error": "instance_ids 不能为空"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        queryset = self.get_queryset().filter(id__in=instance_ids)
        results = []

        for instance in queryset:
            result = probe_port(instance.host, instance.port)

            response_time_ms = result.get("response_time_ms")
            is_reachable = result.get("is_reachable", False)
            error_message = result.get("error_message", "")

            instance.last_check_time = timezone.now()
            instance.last_check_result = "reachable" if is_reachable else "unreachable"
            instance.save(update_fields=["last_check_time", "last_check_result"])

            InstanceProbeLog.objects.create(
                tenant=instance.tenant,
                instance=instance,
                is_reachable=is_reachable,
                response_time_ms=response_time_ms,
                error_message=error_message,
            )

            result["instance_id"] = instance.id
            result["instance_name"] = instance.name
            results.append(result)

        serializer = InstanceProbeResultSerializer(results, many=True)
        return Response(serializer.data)

    @extend_schema(tags=['实例管理'], summary="获取实例统计汇总")
    @action(detail=False, methods=["get"])
    def summary(self, request):
        """获取实例统计汇总"""
        queryset = self.get_queryset()

        total = queryset.count()
        online = queryset.filter(status="online").count()
        offline = queryset.filter(status="offline").count()
        error = queryset.filter(status="error").count()

        stats_by_department = (
            queryset.values("department__name")
            .annotate(count=Count("id"))
            .exclude(department__isnull=True)
            .values("department__name", "count")
        )

        stats_by_cluster = (
            queryset.values("cluster__name")
            .annotate(count=Count("id"))
            .exclude(cluster__isnull=True)
            .values("cluster__name", "count")
        )

        stats_by_type = (
            queryset.values("db_type")
            .annotate(count=Count("id"))
            .values("db_type", "count")
        )

        summary_data = {
            "total_instances": total,
            "online_instances": online,
            "offline_instances": offline,
            "error_instances": error,
            "stats_by_department": list(stats_by_department),
            "stats_by_cluster": list(stats_by_cluster),
            "stats_by_type": list(stats_by_type),
        }

        serializer = InstanceStatsSummarySerializer(summary_data)
        return Response(serializer.data)


class InstanceAccountViewSet(viewsets.ModelViewSet):
    """实例账号视图集"""
    queryset = InstanceAccount.objects.select_related("instance").all()
    serializer_class = InstanceAccountSerializer
    filterset_fields = ["instance", "is_active"]
    search_fields = ["username", "instance__name"]
    ordering_fields = ["id", "username", "created_at"]

    class Pagination(PageNumberPagination):
        page_size = 10
        page_size_query_param = 'page_size'
        max_page_size = 100

    pagination_class = Pagination

    def get_queryset(self):
        queryset = super().get_queryset()
        return get_tenant_filter(self.request, queryset)

    def get_serializer_class(self):
        if self.action == "create":
            return InstanceAccountCreateSerializer
        return InstanceAccountSerializer

    @extend_schema(tags=['实例管理'])
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()

        response_serializer = InstanceAccountSerializer(instance)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(tags=['实例管理'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @extend_schema(tags=['实例管理'], summary="获取账号密码")
    @action(detail=True, methods=["get"])
    def password(self, request, pk=None):
        """获取解密后的密码"""
        account = self.get_object()
        try:
            from v1.core.crypto import CertificateKeyManager

            password = CertificateKeyManager.decrypt_private_key(
                account.encrypted_password,
                account.password_hash,
            )
            return Response({"account_id": account.id, "username": account.username, "password": password})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(tags=['实例管理'], summary="轮换账号密码")
    @action(detail=True, methods=["post"])
    def rotate_password(self, request, pk=None):
        """手动轮换账号密码"""
        account = self.get_object()
        try:
            from v1.core.crypto import CertificateKeyManager
            from v1.serializers.instance import generate_random_password

            new_password = generate_random_password(32)
            encrypted_password, password_hash = CertificateKeyManager.encrypt_private_key(new_password)

            account.encrypted_password = encrypted_password
            account.password_hash = password_hash
            account.last_rotation_time = timezone.now()
            account.save()

            return Response({
                "account_id": account.id,
                "username": account.username,
                "password": new_password,
                "last_rotation_time": account.last_rotation_time,
            })
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class InstanceStatsViewSet(viewsets.ReadOnlyModelViewSet):
    """实例统计视图集（只读）"""
    queryset = InstanceStats.objects.select_related("department", "cluster").all()
    serializer_class = InstanceStatsSerializer
    filterset_fields = ["stat_date", "department", "cluster", "db_type"]
    ordering_fields = ["id", "stat_date"]

    def get_queryset(self):
        queryset = super().get_queryset()
        return get_tenant_filter(self.request, queryset)

    @extend_schema(tags=['实例管理'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)


class InstanceProbeLogViewSet(viewsets.ReadOnlyModelViewSet):
    """端口探测日志视图集（只读）"""
    queryset = InstanceProbeLog.objects.select_related("instance").all()
    serializer_class = InstanceProbeLogSerializer
    filterset_fields = ["instance", "is_reachable", "probe_method"]
    ordering_fields = ["id", "created_at"]

    class Pagination(PageNumberPagination):
        page_size = 10
        page_size_query_param = 'page_size'
        max_page_size = 100

    pagination_class = Pagination

    def get_queryset(self):
        queryset = super().get_queryset()
        return get_tenant_filter(self.request, queryset)

    @extend_schema(tags=['实例管理'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['实例管理'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)


def probe_port(host: str, port: int, timeout: float = 5.0) -> dict:
    """
    探测主机端口是否可达

    Args:
        host: 主机地址
        port: 端口号
        timeout: 超时时间（秒）

    Returns:
        探测结果字典
    """
    result = {
        "host": host,
        "port": port,
        "is_reachable": False,
        "response_time_ms": None,
        "error_message": "",
    }

    start_time = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            result["response_time_ms"] = (time.perf_counter() - start_time) * 1000
            result["is_reachable"] = True
    except socket.timeout:
        result["error_message"] = "连接超时"
    except socket.gaierror:
        result["error_message"] = "域名解析失败"
    except ConnectionRefusedError:
        result["error_message"] = "连接被拒绝"
    except OSError as e:
        result["error_message"] = f"网络错误: {str(e)}"
    except Exception as e:
        result["error_message"] = str(e)

    return result
