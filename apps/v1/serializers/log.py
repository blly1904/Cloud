# -*- coding: utf-8 -*-
"""
操作日志序列化器
"""
from rest_framework import serializers
from v1.models.system import OperationLog


class OperationLogSerializer(serializers.ModelSerializer):
    """操作日志序列化器"""

    operation_text = serializers.CharField(source='get_operation_display', read_only=True)
    result_text = serializers.CharField(source='get_result_display', read_only=True)
    real_name = serializers.SerializerMethodField()
    action = serializers.CharField(source='operation', read_only=True)
    resource_type = serializers.CharField(source='target_type', read_only=True)
    description = serializers.CharField(source='target_name', read_only=True)
    ip_address = serializers.CharField(source='request_ip', read_only=True)
    status = serializers.SerializerMethodField()
    is_read = serializers.SerializerMethodField()

    class Meta:
        model = OperationLog
        fields = [
            'id', 'account_id', 'account_name', 'real_name', 'user_type', 'module',
            'operation', 'operation_text', 'action',
            'target_type', 'target_id', 'target_name',
            'resource_type', 'description',
            'detail', 'request_ip', 'ip_address',
            'request_method', 'request_url', 'request_params',
            'status_code',
            'result', 'result_text', 'status', 'is_read',
            'error_msg', 'duration_ms', 'user_agent', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_real_name(self, obj):
        """获取用户真实姓名"""
        if obj.account_id:
            from v1.models.account import Account
            try:
                account = Account.objects.get(pk=obj.account_id)
                return account.real_name or '-'
            except Account.DoesNotExist:
                pass
        return '-'

    def get_status(self, obj):
        """状态转换：success->1, fail->0"""
        return 1 if obj.result == 'success' else 0

    def get_is_read(self, obj):
        """是否已读（默认已读）"""
        return True
