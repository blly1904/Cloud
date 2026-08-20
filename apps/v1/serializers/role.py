# -*- coding: utf-8 -*-
"""
角色和权限序列化器
"""
from rest_framework import serializers
from v1.models.account import Account, Role, Permission, AccountRole, RolePermission, AccountOperationLog, Config


class PermissionSerializer(serializers.ModelSerializer):
    """权限序列化器"""

    class Meta:
        model = Permission
        fields = ['id', 'name', 'codename', 'module', 'description',
                  'parent', 'sort_order', 'status', 'created_at']
        read_only_fields = ['id', 'created_at']


class RoleSerializer(serializers.ModelSerializer):
    """角色序列化器"""

    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'description', 'status', 'sort_order', 'created_at']
        read_only_fields = ['id', 'created_at']


class RoleDetailSerializer(RoleSerializer):
    """角色详情（含权限）"""

    permissions = serializers.SerializerMethodField()

    class Meta(RoleSerializer.Meta):
        fields = RoleSerializer.Meta.fields + ['permissions']

    def get_permissions(self, obj):
        perms = obj.role_permissions.filter(permission__status=1).values_list('permission_id', flat=True)
        return list(perms)


class AccountSerializer(serializers.ModelSerializer):
    """账户序列化器"""

    class Meta:
        model = Account
        fields = ['id', 'account_name', 'real_name', 'email', 'mobile', 'avatar',
                  'status', 'is_superuser', 'last_login_at', 'created_at']
        read_only_fields = ['id', 'last_login_at', 'created_at']
        extra_kwargs = {
            'password': {'write_only': True}
        }


class AccountDetailSerializer(AccountSerializer):
    """账户详情（含角色、权限）"""

    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta(AccountSerializer.Meta):
        fields = AccountSerializer.Meta.fields + ['roles', 'permissions']

    def get_roles(self, obj):
        return list(obj.account_roles.filter(role__status=1).values_list('role_id', flat=True))

    def get_permissions(self, obj):
        return obj.get_permissions()


class AccountCreateUpdateSerializer(serializers.ModelSerializer):
    """账户创建/更新序列化器"""

    password = serializers.CharField(write_only=True, required=False, style={'input_type': 'password'})

    class Meta:
        model = Account
        fields = ['id', 'account_name', 'password', 'real_name', 'email', 'mobile', 'status']
        read_only_fields = ['id']

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        account = Account(**validated_data)
        if password:
            account.set_password(password)
        else:
            account.set_password('123456')
        account.save()
        return account

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class AccountRoleSerializer(serializers.ModelSerializer):
    """账户角色关联序列化器"""

    class Meta:
        model = AccountRole
        fields = ['id', 'account', 'role', 'created_at']
        read_only_fields = ['id', 'created_at']


class OperationLogSerializer(serializers.ModelSerializer):
    """操作日志序列化器"""

    action_text = serializers.CharField(source='get_action_display', read_only=True)
    result_text = serializers.CharField(source='get_result_display', read_only=True)

    class Meta:
        model = AccountOperationLog
        fields = ['id', 'account', 'account_name', 'module', 'action', 'action_text',
                  'target_type', 'target_id', 'target_name',
                  'method', 'url', 'ip', 'result', 'result_text',
                  'error_msg', 'duration_ms', 'created_at']
        read_only_fields = ['id', 'created_at']


class ConfigSerializer(serializers.ModelSerializer):
    """系统配置序列化器"""

    class Meta:
        model = Config
        fields = ['id', 'group', 'key', 'value', 'name', 'description',
                  'type', 'options', 'is_public', 'sort_order', 'created_at']
        read_only_fields = ['id', 'created_at']


class LoginSerializer(serializers.Serializer):
    """登录请求"""

    account_name = serializers.CharField(required=True, max_length=64)
    password = serializers.CharField(required=True, max_length=128, write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码请求"""

    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, min_length=6, max_length=32)
