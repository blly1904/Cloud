# -*- coding: utf-8 -*-
"""
权限装饰器和辅助函数
"""
from functools import wraps
from rest_framework.response import Response
from rest_framework import serializers
from rest_framework import status
from django.db.models import Q

def get_user_data_scope(request):
    """
    获取当前用户的数据可见范围。

    返回 dict:
        {
            'scope': 'all' | 'tenant' | 'none',
            'account': Account,
            'tenant_id': int or None,
            'reason': 'super_admin' | 'admin' | 'default' | 'unauthenticated',
        }
    """
    account = getattr(request, 'account', None)
    if not account:
        return {
            'scope': 'none',
            'account': None,
            'tenant_id': None,
            'reason': 'unauthenticated',
        }

    if getattr(account, 'is_superuser', False):
        return {
            'scope': 'all',
            'account': account,
            'tenant_id': getattr(account, 'tenant_id', None),
            'reason': 'super_admin',
        }

    role_codes = set(account.get_role_codes() if hasattr(account, 'get_role_codes') else [])
    tenant_id = getattr(account, 'tenant_id', None)

    # 1) 系统管理员 (admin role)
    if 'admin' in role_codes:
        if tenant_id is None:
            return {
                'scope': 'all',
                'account': account,
                'tenant_id': None,
                'reason': 'admin_no_tenant',
            }
        return {
            'scope': 'tenant',
            'account': account,
            'tenant_id': tenant_id,
            'reason': 'admin',
        }

    # 2) 默认: 本组织
    return {
        'scope': 'tenant',
        'account': account,
        'tenant_id': tenant_id,
        'reason': 'default',
    }


def apply_data_scope(queryset, request, tenant_field_path='tenant_id'):
    """
    给 QuerySet 应用当前用户的数据范围过滤。

    参数:
        queryset: Django QuerySet
        request: DRF request
        tenant_field_path: 组织字段的 ORM 路径
            - 直接字段: 'tenant_id'
            - 跨关联:  'creator__tenant_id' 等

    返回:
        过滤后的 QuerySet

    行为:
        scope == 'all'           → 不加任何过滤 (超管 / admin 无组织)
        scope == 'none'          → queryset.none()
        scope == 'tenant'        → 按 tenant_field_path 过滤
    """
    scope_info = get_user_data_scope(request)
    s = scope_info['scope']

    if s == 'all':
        return queryset

    if s == 'none':
        return queryset.none()

    if s == 'tenant':
        tid = scope_info.get('tenant_id')
        if tid is None:
            return queryset.none()
        return queryset.filter(**{tenant_field_path: tid})

    return queryset


def check_object_scope_permission(obj, request, tenant_attr='tenant_id'):
    """
    检查单个对象是否在当前用户的数据可见范围内 (用于 retrieve/update/delete)。

    参数:
        obj: 模型实例
        request: DRF request
        tenant_attr: 对象上组织字段的属性名 (或 ORM 路径, 但只支持单层)
                      如 'tenant_id' 或 'tenant'

    返回:
        bool
    """
    scope_info = get_user_data_scope(request)
    s = scope_info['scope']

    if s == 'all':
        return True
    if s == 'none':
        return False

    if s == 'tenant':
        tid = scope_info.get('tenant_id')
        if tid is None:
            return False
        obj_tid = getattr(obj, tenant_attr, None)
        return obj_tid == tid

    return False


def require_login(view_func):
    """要求登录"""
    @wraps(view_func)
    def wrapper(self, request, *args, **kwargs):
        if not hasattr(request, 'account') or not hasattr(request.account, 'account_name'):
            return Response({'code': 401, 'message': '请先登录'}, status=status.HTTP_401_UNAUTHORIZED)
        return view_func(self, request, *args, **kwargs)
    return wrapper


def require_permission(*codenames):
    """
    要求拥有指定权限（任一即可）
    用法：@require_permission('ticket:create', 'ticket:dispatch')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(self, request, *args, **kwargs):
            if not hasattr(request, 'account') or not hasattr(request.account, 'account_name'):
                return Response({'code': 401, 'message': '请先登录'}, status=status.HTTP_401_UNAUTHORIZED)
            if request.account.is_superuser:
                return view_func(self, request, *args, **kwargs)
            user_perms = request.account.get_permissions()
            for codename in codenames:
                if codename in user_perms:
                    return view_func(self, request, *args, **kwargs)
            return Response({'code': 403, 'message': '没有操作权限'}, status=status.HTTP_403_FORBIDDEN)
        return wrapper
    return decorator


def require_role(*role_codes):
    """
    要求拥有指定角色（任一即可）
    用法：@require_role('admin', 'dispatcher')
    注意：参数使用角色代码(code)，如 admin, dispatcher, engineer 等
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(self, request, *args, **kwargs):
            if not hasattr(request, 'account') or not hasattr(request.account, 'account_name'):
                return Response({'code': 401, 'message': '请先登录'}, status=status.HTTP_401_UNAUTHORIZED)
            if request.account.is_superuser:
                return view_func(self, request, *args, **kwargs)
            user_role_codes = request.account.get_role_codes()
            for code in role_codes:
                if code in user_role_codes:
                    return view_func(self, request, *args, **kwargs)
            return Response({'code': 403, 'message': '没有操作权限'}, status=status.HTTP_403_FORBIDDEN)
        return wrapper
    return decorator


def get_tenant_filter(request, queryset):
    """
    根据请求获取组织过滤后的 QuerySet。

    行为:
        - 超管 (is_superuser=True) -> 不过滤，返回全部
        - 有 X-Tenant-ID 请求头 -> 使用该组织 + 共享数据 (tenant__isnull=True)
        - 有 request.tenant -> 使用该组织 + 共享数据
        - 有 account.tenant -> 使用该组织 + 共享数据
        - 都没有 -> 不过滤（返回全部，向后兼容）
    """
    from v1.models.tenant import Tenant

    account = getattr(request, 'account', None)

    if account and getattr(account, 'is_superuser', False):
        return queryset

    tenant = None

    tenant_id_header = request.META.get('HTTP_X_TENANT_ID')
    if tenant_id_header:
        try:
            tenant_id = int(tenant_id_header)
            tenant = Tenant.objects.filter(id=tenant_id, status=1).first()
        except (ValueError, TypeError):
            pass

    if not tenant:
        tenant = getattr(request, 'tenant', None)

    if not tenant and account and hasattr(account, 'tenant'):
        tenant = account.tenant

    if tenant:
        return queryset.filter(Q(tenant=tenant) | Q(tenant__isnull=True))

    return queryset


# =====================================================================
# Serializer Mixin: 自动注入 tenant 字段
# =====================================================================
#
# 用法: list/detail serializer 里继承该 Mixin 并在 fields 中显式声明
#   'tenant_id', 'tenant_name'，序列化器会自动从 obj.tenant 读取。
#
# 注意: 这里必须定义在 permissions.py 模块内，因为 inspection 等 serializer
#       是从 v1.core.permissions 导入的；不能放到 serializers 包里（会形成循环）。
# =====================================================================


class TenantFieldsMixin(serializers.Serializer):
    """为 ModelSerializer 自动注入 tenant_id / tenant_name 字段。

    子类需要在 Meta.fields 中显式声明 'tenant_id' 和 'tenant_name' 才会输出。
    假设被序列化的 model 拥有 `tenant` 外键字段（如 ForeignKey('Tenant', null=True)）。

    必须继承 serializers.Serializer 而非单纯 object，否则 DRF 不会把
    SerializerMethodField 当作 declared_fields 收集，会被当作 model 字段校验。
    """

    tenant_id = serializers.SerializerMethodField()
    tenant_name = serializers.SerializerMethodField()

    def get_tenant_id(self, obj):
        return getattr(obj, 'tenant_id', None)

    def get_tenant_name(self, obj):
        tenant = getattr(obj, 'tenant', None)
        return tenant.name if tenant else ''
