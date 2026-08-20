# -*- coding: utf-8 -*-
"""
组织管理模块 Serializer
包含：组织 CRUD、用户关联
"""
from rest_framework import serializers
from v1.models.tenant import Tenant
from v1.models.account import Account


class TenantSerializer(serializers.ModelSerializer):
    """组织序列化器"""
    
    status_text = serializers.CharField(source='get_status_display', read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    user_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'code', 'contact', 'mobile', 'email', 'logo',
            'domain', 'status', 'status_text', 'expire_time', 'is_expired', 'is_active',
            'max_users', 'user_count', 'settings', 'description',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_user_count(self, obj):
        """获取用户数量"""
        return obj.accounts.count()


class TenantCreateSerializer(serializers.ModelSerializer):
    """组织创建序列化器"""
    
    class Meta:
        model = Tenant
        fields = [
            'name', 'code', 'contact', 'mobile', 'email', 'logo',
            'domain', 'status', 'expire_time', 'max_users', 'settings', 'description'
        ]
    
    def validate_code(self, value):
        """验证编码唯一性，如果为空则跳过"""
        if not value:
            return value
        if Tenant.objects.filter(code=value.lower().strip()).exists():
            raise serializers.ValidationError(f"组织编码 '{value}' 已存在")
        return value.lower().strip()
    
    def validate_max_users(self, value):
        """验证最大用户数"""
        if value < 0:
            raise serializers.ValidationError("最大用户数不能为负数")
        return value
    
    def create(self, validated_data):
        """创建组织，code为空时自动生成"""
        if not validated_data.get('code'):
            import re
            base_code = re.sub(r'[^a-z0-9]', '', validated_data.get('name', 'org').lower())
            if not base_code:
                base_code = 'org'
            code = base_code[:20]
            counter = 1
            while Tenant.objects.filter(code=code).exists():
                code = f'{base_code[:17]}_{counter}'
                counter += 1
            validated_data['code'] = code
        return super().create(validated_data)


class TenantUpdateSerializer(serializers.ModelSerializer):
    """组织更新序列化器"""
    
    class Meta:
        model = Tenant
        fields = [
            'name', 'code', 'contact', 'mobile', 'email', 'logo',
            'domain', 'status', 'expire_time', 'max_users', 'settings', 'description'
        ]
    
    def validate_code(self, value: str) -> str:
        """验证编码唯一性（排除自身）"""
        code = value.lower().strip()
        if not code:
            raise serializers.ValidationError("组织编码不能为空")

        instance = self.instance
        if Tenant.objects.filter(code__iexact=code).exclude(pk=instance.pk).exists():
            raise serializers.ValidationError(f"组织编码 '{code}' 已存在")
        return code
    
    def validate_max_users(self, value):
        """验证最大用户数"""
        if value < 0:
            raise serializers.ValidationError("最大用户数不能为负数")
        return value


class TenantSimpleSerializer(serializers.ModelSerializer):
    """组织简单序列化器（用于下拉选择等）"""
    
    class Meta:
        model = Tenant
        fields = ['id', 'name', 'code', 'status']


class TenantUserSerializer(serializers.ModelSerializer):
    """组织下的用户序列化器"""
    
    status_text = serializers.CharField(source='get_status_display', read_only=True)
    roles = serializers.SerializerMethodField()
    
    class Meta:
        model = Account
        fields = [
            'id', 'account_name', 'real_name', 'email', 'mobile', 'avatar',
            'status', 'status_text', 'is_superuser', 'roles',
            'last_login_at', 'last_login_ip', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_roles(self, obj):
        """获取用户角色"""
        return obj.get_roles()


class TenantStatsSerializer(serializers.ModelSerializer):
    """组织统计序列化器"""
    
    user_count = serializers.IntegerField(read_only=True)
    active_user_count = serializers.SerializerMethodField()
    asset_count = serializers.SerializerMethodField()
    ticket_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'code', 'status', 'expire_time', 'is_expired',
            'max_users', 'user_count', 'active_user_count',
            'asset_count', 'ticket_count', 'created_at'
        ]
    
    def get_active_user_count(self, obj):
        """获取活跃用户数（状态为启用的）"""
        return obj.accounts.filter(status=1).count()
    
    def get_asset_count(self, obj):
        """获取资产数量（资产模型可能未启用，不存在时返回 0）"""
        try:
            from v1.models.asset import Asset
            return Asset.objects.filter(tenant=obj).count()
        except ImportError:
            return 0
    
    def get_ticket_count(self, obj):
        """获取工单数量（如果工单模型存在 tenant 关联）"""
        from v1.models.ticket import Ticket
        return Ticket.objects.filter(tenant=obj).count()
