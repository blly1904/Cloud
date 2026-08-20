# -*- coding: utf-8 -*-
"""
组织感知的管理器
自动为查询添加组织过滤条件
"""
from django.db import models
from .context import get_current_tenant, get_current_account


class TenantManager(models.Manager):
    """
    组织感知的管理器
    用法：
        class Asset(models.Model):
            tenant = models.ForeignKey('Tenant', ...)
            objects = TenantManager()
    """

    def get_queryset(self):
        queryset = super().get_queryset()
        return TenantQuerySet(self.model, using=self._db)

    def for_tenant(self, tenant):
        """获取指定组织的数据"""
        return self.get_queryset().filter(tenant=tenant)

    def accessible(self, request=None):
        """
        根据请求获取可访问的数据

        Args:
            request: Django 请求对象

        Returns:
            QuerySet: 过滤后的查询集
        """
        queryset = self.get_queryset()
        tenant = None
        account = None

        if request:
            account = getattr(request, 'account', None)
            tenant = getattr(request, 'tenant', None)

        if tenant is None:
            tenant = get_current_tenant()
        if account is None:
            account = get_current_account()

        if account and getattr(account, 'is_superuser', False):
            return queryset

        if tenant:
            return queryset.filter(tenant=tenant)

        return queryset.none()


class TenantQuerySet(models.QuerySet):
    """
    组织感知的 QuerySet
    提供链式调用
    """

    def _clone(self):
        clone = super()._clone()
        return clone

    def for_tenant(self, tenant):
        """过滤指定组织"""
        return self.filter(tenant=tenant)

    def accessible(self, request=None):
        """
        根据请求过滤可访问的数据

        Args:
            request: Django 请求对象

        Returns:
            QuerySet: 过滤后的查询集
        """
        queryset = self
        tenant = None

        if request:
            account = getattr(request, 'account', None)
            tenant = getattr(request, 'tenant', None)

        if tenant is None:
            tenant = get_current_tenant()
        if account is None:
            account = get_current_account()

        if account and getattr(account, 'is_superuser', False):
            return queryset

        if tenant:
            return queryset.filter(tenant=tenant)

        return queryset.none()


class TenantFilterMixin:
    """
    ViewSet 的组织过滤 Mixin
    用法：
        class AssetViewSet(TenantFilterMixin, viewsets.ModelViewSet):
            pass
    """

    def get_queryset(self):
        """
        重写 get_queryset，自动添加组织过滤
        子类应该先调用 super() 或手动处理组织逻辑
        """
        queryset = super().get_queryset()
        account = getattr(self.request, 'account', None)

        if hasattr(self, '_tenant_filter_disabled') and self._tenant_filter_disabled:
            return queryset

        if account and getattr(account, 'is_superuser', False):
            return queryset

        tenant = getattr(self.request, 'tenant', None)
        if tenant is None:
            tenant = get_current_tenant()

        if tenant:
            if hasattr(queryset.model, '_meta') and 'tenant' in [f.name for f in queryset.model._meta.get_fields()]:
                return queryset.filter(tenant=tenant)

        return queryset
