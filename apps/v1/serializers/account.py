# -*- coding: utf-8 -*-
"""
账户序列化器
"""
from rest_framework import serializers
from v1.models.account import Account, AccountRole, Role
from v1.core.permissions import TenantFieldsMixin


class AccountSerializer(TenantFieldsMixin, serializers.ModelSerializer):
    """账户序列化器"""

    role_ids = serializers.SerializerMethodField(help_text='角色ID列表')
    roles = serializers.SerializerMethodField(help_text='角色名称列表')
    tenant_code = serializers.SerializerMethodField()

    class Meta:
        model = Account
        fields = ['id', 'account_name', 'real_name', 'email', 'mobile', 'wx_work_id', 'avatar', 'tenant_id', 'tenant_name', 'tenant_code',
                  'status', 'is_superuser', 'last_login_at', 'created_at', 'role_ids', 'roles']
        read_only_fields = ['id', 'last_login_at', 'created_at']

    def get_tenant_code(self, obj):
        return obj.tenant.code if obj.tenant else ''

    def get_role_ids(self, obj):
        return list(obj.account_roles.filter(role__status=1).values_list('role_id', flat=True))

    def get_roles(self, obj):
        return list(obj.account_roles.filter(role__status=1).values_list('role__name', flat=True))


class AccountDetailSerializer(AccountSerializer):
    """账户详情（含角色、权限）"""

    permissions = serializers.SerializerMethodField()

    class Meta(AccountSerializer.Meta):
        fields = AccountSerializer.Meta.fields + ['permissions']

    def get_permissions(self, obj):
        return obj.get_permissions()


class AccountCreateUpdateSerializer(serializers.Serializer):
    """账户创建/更新序列化器"""
    id = serializers.IntegerField(required=False)
    account_name = serializers.CharField(max_length=64)
    password = serializers.CharField(write_only=True, required=False, allow_blank=True, style={'input_type': 'password'})
    real_name = serializers.CharField(max_length=64, required=False, allow_null=True, allow_blank=True)
    email = serializers.CharField(max_length=128, required=False, allow_null=True, allow_blank=True)
    mobile = serializers.CharField(max_length=32, required=False, allow_null=True, allow_blank=True)
    wx_work_id = serializers.CharField(max_length=128, required=False, allow_null=True, allow_blank=True)
    tenant_id = serializers.IntegerField(required=False, allow_null=True)
    role_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list,
        help_text='创建时分配的角色ID列表'
    )
    status = serializers.IntegerField(required=False, default=1)

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        tenant_id = validated_data.pop('tenant_id', None)
        role_ids = validated_data.pop('role_ids', [])

        tenant = None
        if tenant_id is not None and tenant_id != '':
            from v1.models.tenant import Tenant
            try:
                tenant = Tenant.objects.get(pk=int(tenant_id))
            except Tenant.DoesNotExist:
                tenant = None

        account = Account(
            account_name=validated_data.get('account_name'),
            real_name=validated_data.get('real_name'),
            email=validated_data.get('email'),
            mobile=validated_data.get('mobile'),
            wx_work_id=validated_data.get('wx_work_id'),
            tenant=tenant,
            status=validated_data.get('status', 1),
        )
        if password:
            account.set_password(password)
        else:
            account.set_password('123456')
        account.save()

        for role_id in role_ids:
            try:
                role = Role.objects.get(pk=role_id, status=1)
                AccountRole.objects.get_or_create(account=account, role=role)
            except Role.DoesNotExist:
                continue

        return account

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        tenant_id = validated_data.pop('tenant_id', None)
        role_ids = validated_data.pop('role_ids', None)

        instance.account_name = validated_data.get('account_name', instance.account_name)
        instance.real_name = validated_data.get('real_name', instance.real_name)
        instance.email = validated_data.get('email', instance.email)
        instance.mobile = validated_data.get('mobile', instance.mobile)
        instance.wx_work_id = validated_data.get('wx_work_id', instance.wx_work_id)
        instance.status = validated_data.get('status', instance.status)

        if tenant_id is not None and tenant_id != '':
            from v1.models.tenant import Tenant
            try:
                instance.tenant = Tenant.objects.get(pk=int(tenant_id))
            except Tenant.DoesNotExist:
                pass

        if password:
            instance.set_password(password)

        instance.save()

        if role_ids is not None:
            AccountRole.objects.filter(account=instance).delete()
            for role_id in role_ids:
                try:
                    role = Role.objects.get(pk=role_id, status=1)
                    AccountRole.objects.get_or_create(account=instance, role=role)
                except Role.DoesNotExist:
                    continue

        return instance


class AccountRoleSerializer(serializers.ModelSerializer):
    """账户角色关联序列化器"""

    class Meta:
        model = AccountRole
        fields = ['id', 'account', 'role', 'created_at']
        read_only_fields = ['id', 'created_at']
