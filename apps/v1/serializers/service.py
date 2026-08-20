# -*- coding: utf-8 -*-
"""
服务健康模块 - 序列化器
"""
import re

from rest_framework import serializers
from v1.models.service import Service, ServiceTeam, ServiceHealthLog, ServiceHealthStats
from v1.core.permissions import TenantFieldsMixin


class ServiceTeamSerializer(serializers.ModelSerializer):
    """团队序列化器"""

    class Meta:
        model = ServiceTeam
        fields = [
            "id",
            "name",
            "code",
            "description",
            "contact_email",
            "contact_phone",
            "status",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "updated_by", "created_at", "updated_at"]


class ServiceTeamSimpleSerializer(serializers.ModelSerializer):
    """团队简化序列化器（用于下拉选择）"""

    class Meta:
        model = ServiceTeam
        fields = ["id", "name", "code"]


class ServiceListSerializer(TenantFieldsMixin, serializers.ModelSerializer):
    """服务列表序列化器"""

    team_name = serializers.CharField(source="team.name", read_only=True, default="")
    environment_display = serializers.CharField(source="get_environment_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    last_check_status_display = serializers.SerializerMethodField()
    recent_log_count = serializers.SerializerMethodField()
    health_rate_24h = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = [
            "id",
            "name",
            "code",
            "url",
            "environment",
            "environment_display",
            "team",
            "team_name",
            "status",
            "status_display",
            "last_check_time",
            "last_check_status",
            "last_check_status_display",
            "last_check_response_time",
            "description",
            "recent_log_count",
            "health_rate_24h",
            "created_at",
            "updated_at",
            "tenant_id",
            "tenant_name",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_last_check_status_display(self, obj):
        status_map = {"healthy": "健康", "unhealthy": "不健康", "unknown": "未知", None: "-"}
        return status_map.get(obj.last_check_status, "-")

    def get_recent_log_count(self, obj):
        from django.utils import timezone
        from datetime import timedelta
        cutoff = timezone.now() - timedelta(hours=24)
        return obj.health_logs.filter(checked_at__gte=cutoff).count()

    def get_health_rate_24h(self, obj):
        from django.utils import timezone
        from datetime import timedelta
        from django.db.models import Avg, Count
        cutoff = timezone.now() - timedelta(hours=24)
        logs = obj.health_logs.filter(checked_at__gte=cutoff)
        total = logs.count()
        if total == 0:
            return None
        healthy = logs.filter(is_healthy=True).count()
        return round((healthy / total) * 100, 2)


class ServiceDetailSerializer(TenantFieldsMixin, serializers.ModelSerializer):
    """服务详情序列化器"""

    team_name = serializers.CharField(source="team.name", read_only=True, default="")
    team_detail = ServiceTeamSerializer(source="team", read_only=True)
    environment_display = serializers.CharField(source="get_environment_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    last_check_status_display = serializers.SerializerMethodField()

    # Token 相关（仅在特定情况下返回）
    has_token = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = [
            "id",
            "name",
            "code",
            "url",
            "health_check_path",
            "environment",
            "environment_display",
            "team",
            "team_name",
            "team_detail",
            "status",
            "status_display",
            "last_check_time",
            "last_check_status",
            "last_check_status_display",
            "last_check_response_time",
            "description",
            "timeout_seconds",
            "expected_status_codes",
            "token_created_at",
            "token_last_reset_at",
            "has_token",
            "created_at",
            "updated_at",
            "tenant_id",
            "tenant_name",
        ]
        read_only_fields = [
            "id",
            "token_created_at",
            "token_last_reset_at",
            "last_check_time",
            "last_check_status",
            "last_check_response_time",
            "created_at",
            "updated_at",
        ]

    def get_last_check_status_display(self, obj):
        status_map = {"healthy": "健康", "unhealthy": "不健康", "unknown": "未知", None: "-"}
        return status_map.get(obj.last_check_status, "-")

    def get_has_token(self, obj):
        return bool(obj.encrypted_token)


class ServiceCreateSerializer(serializers.ModelSerializer):
    """服务创建/更新序列化器"""

    class Meta:
        model = Service
        fields = [
            "id",
            "name",
            "code",
            "url",
            "health_check_path",
            "environment",
            "team",
            "status",
            "description",
            "timeout_seconds",
            "expected_status_codes",
        ]

    def validate_code(self, value):
        tenant = self.context.get("tenant")
        if tenant:
            if Service.objects.filter(code=value, tenant=tenant).exists():
                raise serializers.ValidationError("该代码在当前租户下已存在")
        return value

    def validate_url(self, value):
        """强制 URL 必须带 http(s):// 协议头，否则自动补 https://"""
        value = (value or "").strip()
        if not value:
            raise serializers.ValidationError("请输入服务地址")
        if not re.match(r"^https?://", value, re.IGNORECASE):
            value = "https://" + value
        return value

    def validate_health_check_path(self, value):
        """强制健康检查路径以 / 开头"""
        value = (value or "").strip()
        if value and not value.startswith("/"):
            value = "/" + value
        return value


class ServiceTokenSerializer(serializers.Serializer):
    """Token 操作序列化器"""

    action = serializers.ChoiceField(choices=[("generate", "生成新Token"), ("reveal", "查看Token")])

    def validate_action(self, value):
        return value


class ServiceHealthLogSerializer(serializers.ModelSerializer):
    """健康检查日志序列化器"""

    service_name = serializers.CharField(source="service.name", read_only=True)
    status_display = serializers.SerializerMethodField()

    class Meta:
        model = ServiceHealthLog
        fields = [
            "id",
            "service",
            "service_name",
            "status_code",
            "is_healthy",
            "status_display",
            "response_time_ms",
            "error_message",
            "response_body_preview",
            "checked_at",
            "created_at",
        ]

    def get_status_display(self, obj):
        return "成功" if obj.is_healthy else "失败"


class ServiceHealthLogCreateSerializer(serializers.Serializer):
    """创建健康检查日志（内部使用）"""

    status_code = serializers.IntegerField(required=False, allow_null=True)
    is_healthy = serializers.BooleanField(default=False)
    response_time_ms = serializers.IntegerField(required=False, allow_null=True)
    error_message = serializers.CharField(required=False, allow_blank=True, default="")
    response_body_preview = serializers.CharField(required=False, allow_blank=True, default="")


class HealthCheckRequestSerializer(serializers.Serializer):
    """手动触发健康检查请求"""

    check_token = serializers.BooleanField(
        default=False,
        help_text="是否携带 Token 进行检查（用于需要认证的服务）"
    )


class HealthCheckResultSerializer(serializers.Serializer):
    """健康检查结果"""

    service_id = serializers.IntegerField()
    service_name = serializers.CharField()
    url = serializers.CharField()
    health_check_path = serializers.CharField()
    is_healthy = serializers.BooleanField()
    status_code = serializers.IntegerField(allow_null=True)
    response_time_ms = serializers.IntegerField(allow_null=True)
    error_message = serializers.CharField(allow_blank=True)
    checked_at = serializers.DateTimeField()


class ServiceHealthStatsSerializer(TenantFieldsMixin, serializers.ModelSerializer):
    """健康率统计序列化器"""

    service_name = serializers.CharField(source="service.name", read_only=True)
    team_name = serializers.CharField(source="team.name", read_only=True, default="")
    environment_display = serializers.CharField(source="get_environment_display", read_only=True)

    class Meta:
        model = ServiceHealthStats
        fields = [
            "id",
            "service",
            "service_name",
            "environment",
            "environment_display",
            "team",
            "team_name",
            "stats_date",
            "total_checks",
            "successful_checks",
            "failed_checks",
            "health_rate",
            "avg_response_time_ms",
            "created_at",
            "tenant_id",
            "tenant_name",
        ]
        read_only_fields = [
            "id",
            "total_checks",
            "successful_checks",
            "failed_checks",
            "health_rate",
            "avg_response_time_ms",
            "created_at",
        ]


class HealthStatsQuerySerializer(serializers.Serializer):
    """健康率统计查询参数"""

    environment = serializers.ChoiceField(choices=["dev", "test", "prod"], required=False)
    team_id = serializers.IntegerField(required=False)
    service_id = serializers.IntegerField(required=False)
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
