# -*- coding: utf-8 -*-
"""
系统管理模块 Serializer
包含：API Key、API调用日志、操作日志、系统配置
"""
from rest_framework import serializers
from v1.models.system import ApiKey, ApiCallLog, OperationLog, SystemConfig
from v1.core.permissions import TenantFieldsMixin


class ApiKeySerializer(TenantFieldsMixin, serializers.ModelSerializer):
    """API Key 序列化器"""

    status_text = serializers.CharField(source='get_status_display', read_only=True)
    call_count = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()

    class Meta:
        model = ApiKey
        fields = [
            'id', 'name', 'api_key', 'secret_key', 'description',
            'allowed_ips', 'quota_per_minute', 'status', 'status_text',
            'expire_at', 'last_used_at', 'is_expired',
            'call_count', 'created_by', 'created_at', 'updated_at',
            'tenant_id', 'tenant_name',
        ]
        read_only_fields = ['api_key', 'secret_key', 'created_at', 'updated_at']

    def get_call_count(self, obj):
        """获取调用次数"""
        return obj.call_logs.count()

    def get_is_expired(self, obj):
        """是否已过期"""
        if obj.expire_at:
            from django.utils import timezone
            return obj.expire_at < timezone.now()
        return False


class ApiKeyCreateSerializer(serializers.ModelSerializer):
    """API Key 创建序列化器"""

    auto_generate = serializers.BooleanField(write_only=True, default=True,
                                              help_text='是否自动生成Key和Secret')

    class Meta:
        model = ApiKey
        fields = [
            'name', 'description', 'allowed_ips', 'quota_per_minute',
            'expire_at', 'created_by', 'auto_generate', 'tenant'
        ]
        extra_kwargs = {
            'tenant': {'required': False, 'allow_null': True},
        }

    def create(self, validated_data):
        auto_generate = validated_data.pop('auto_generate', True)
        if auto_generate:
            validated_data['api_key'] = ApiKey.generate_key()
            validated_data['secret_key'] = ApiKey.generate_secret()
        return super().create(validated_data)


class ApiKeyUpdateSerializer(serializers.ModelSerializer):
    """API Key 更新序列化器"""

    class Meta:
        model = ApiKey
        fields = [
            'name', 'description', 'allowed_ips', 'quota_per_minute',
            'status', 'expire_at', 'tenant'
        ]
        extra_kwargs = {
            'tenant': {'required': False, 'allow_null': True},
        }


class ApiCallLogSerializer(serializers.ModelSerializer):
    """API 调用日志序列化器"""

    response_time = serializers.SerializerMethodField()

    class Meta:
        model = ApiCallLog
        fields = [
            'id', 'api_key', 'api_key_name', 'method', 'path',
            'query_params', 'request_body', 'response_code', 'response_body',
            'error_message', 'duration_ms', 'response_time',
            'client_ip', 'user_agent', 'created_at'
        ]
        read_only_fields = ['created_at']

    def get_response_time(self, obj):
        """响应时间描述"""
        if obj.duration_ms is not None:
            if obj.duration_ms < 1000:
                return f"{obj.duration_ms}ms"
            return f"{obj.duration_ms / 1000:.2f}s"
        return '-'


class OperationLogSerializer(serializers.ModelSerializer):
    """操作日志序列化器（列表用，不包含 detail 字段避免大数据量导致超时）"""

    operation_text = serializers.CharField(source='get_operation_display', read_only=True)
    result_text = serializers.CharField(source='get_result_display', read_only=True)
    duration = serializers.SerializerMethodField()
    real_name = serializers.SerializerMethodField()
    action = serializers.CharField(source='operation', read_only=True)
    resource_type = serializers.CharField(source='target_type', read_only=True)
    description = serializers.CharField(source='target_name', read_only=True)
    ip_address = serializers.CharField(source='request_ip', read_only=True)
    status = serializers.SerializerMethodField()
    is_read = serializers.SerializerMethodField()
    tenant_id = serializers.SerializerMethodField()
    tenant_name = serializers.SerializerMethodField()

    class Meta:
        model = OperationLog
        fields = [
            'id', 'account_id', 'account_name', 'real_name', 'user_type', 'module',
            'operation', 'operation_text', 'action',
            'target_type', 'target_id', 'target_name',
            'resource_type', 'description',
            'request_ip', 'ip_address',
            'request_method', 'request_url', 'request_params',
            'result', 'result_text', 'status', 'status_code', 'is_read',
            'error_msg', 'duration_ms', 'duration', 'user_agent', 'created_at',
            'tenant_id', 'tenant_name',
        ]
        read_only_fields = ['created_at']

    def get_duration(self, obj):
        """耗时描述"""
        if obj.duration_ms is not None:
            if obj.duration_ms < 1000:
                return f"{obj.duration_ms}ms"
            return f"{obj.duration_ms / 1000:.2f}s"
        return '-'

    def get_real_name(self, obj):
        """获取用户真实姓名（使用预加载数据避免 N+1 查询）"""
        account_map = self.context.get('account_map', {})
        if obj.account_id and account_map:
            return account_map.get(obj.account_id, '-')
        return '-' if not obj.account_id else '-'

    def get_status(self, obj):
        """状态转换：success->1, fail->0"""
        return 1 if obj.result == 'success' else 0

    def get_is_read(self, obj):
        """是否已读（默认已读）"""
        return True

    def get_tenant_id(self, obj):
        """通过 account_id JOIN 推断操作者所属组织"""
        tenant_map = self.context.get('tenant_map', {})
        if obj.account_id and tenant_map:
            return tenant_map.get(obj.account_id)
        return None

    def get_tenant_name(self, obj):
        """通过 account_id JOIN 推断操作者所属组织名称"""
        tenant_name_map = self.context.get('tenant_name_map', {})
        if obj.account_id and tenant_name_map:
            return tenant_name_map.get(obj.account_id, '')
        return ''


class OperationLogDetailSerializer(OperationLogSerializer):
    """操作日志详情序列化器（包含 detail 和 raw_response 字段）"""

    raw_response = serializers.CharField(read_only=True, allow_null=True)

    class Meta(OperationLogSerializer.Meta):
        fields = OperationLogSerializer.Meta.fields + ['detail', 'raw_response']


class OperationLogCreateSerializer(serializers.Serializer):
    """操作日志创建序列化器（用于内部记录）"""

    account_id = serializers.IntegerField(required=False, allow_null=True)
    account_name = serializers.CharField(required=False, allow_blank=True, max_length=64)
    user_type = serializers.CharField(required=False, allow_blank=True, max_length=32)
    module = serializers.CharField(required=False, allow_blank=True, max_length=64)
    operation = serializers.CharField(required=True, max_length=32)
    target_type = serializers.CharField(required=False, allow_blank=True, max_length=64)
    target_id = serializers.CharField(required=False, allow_blank=True, max_length=128)
    target_name = serializers.CharField(required=False, allow_blank=True, max_length=128)
    detail = serializers.JSONField(required=False)
    request_ip = serializers.IPAddressField(required=False, allow_null=True)
    request_method = serializers.CharField(required=False, allow_blank=True, max_length=16)
    request_url = serializers.CharField(required=False, allow_blank=True, max_length=512)
    request_params = serializers.JSONField(required=False)
    result = serializers.CharField(required=False, max_length=16, default='success')
    error_msg = serializers.CharField(required=False, allow_blank=True)
    duration_ms = serializers.IntegerField(required=False, allow_null=True)
    user_agent = serializers.CharField(required=False, allow_blank=True, max_length=512)


class SystemConfigSerializer(serializers.ModelSerializer):
    """系统配置序列化器"""

    type_text = serializers.CharField(source='get_type_display', read_only=True)
    group_text = serializers.CharField(source='get_group_display', read_only=True)
    tenant_id = serializers.IntegerField(source='tenant.id', read_only=True, allow_null=True)
    tenant_name = serializers.CharField(source='tenant.name', read_only=True, allow_null=True)

    class Meta:
        model = SystemConfig
        fields = [
            'id', 'key', 'value', 'type', 'type_text', 'group', 'group_text',
            'label', 'description', 'placeholder', 'options',
            'is_public', 'is_system', 'sort',
            'tenant_id', 'tenant_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['key', 'created_at', 'updated_at']

    def validate_key(self, value):
        """Key只能包含字母、数字、下划线"""
        import re
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', value):
            raise serializers.ValidationError('Key只能包含字母、数字、下划线，且以字母开头')
        return value


class SystemConfigCreateSerializer(serializers.ModelSerializer):
    """系统配置创建序列化器"""

    class Meta:
        model = SystemConfig
        fields = [
            'key', 'value', 'type', 'group', 'label',
            'description', 'placeholder', 'options',
            'is_public', 'is_system', 'sort', 'tenant'
        ]
        extra_kwargs = {
            'tenant': {'required': False, 'allow_null': True},
        }

    def validate_key(self, value):
        """Key只能包含字母、数字、下划线"""
        import re
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', value):
            raise serializers.ValidationError('Key只能包含字母、数字、下划线，且以字母开头')
        return value


class SystemConfigUpdateSerializer(serializers.ModelSerializer):
    """系统配置更新序列化器"""

    class Meta:
        model = SystemConfig
        fields = [
            'value', 'label', 'description', 'placeholder',
            'options', 'is_public', 'sort'
        ]
