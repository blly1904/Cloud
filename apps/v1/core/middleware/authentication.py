# -*- coding: utf-8 -*-
"""
认证中间件：从 Authorization Header 解析账户
"""
from django.utils.deprecation import MiddlewareMixin
from v1.models.account import Account


class AuthMiddleware(MiddlewareMixin):
    """请求认证中间件：将登录账户挂到 request.account 和 request.tenant"""

    def process_view(self, request, view_func, view_args, view_kwargs):
        path = request.path
        if path.endswith('/auth/login') or path.endswith('/auth/logout'):
            return None

        token = request.META.get('HTTP_AUTHORIZATION', '')
        # 兼容 Bearer 前缀（前端 request.js:136 会加）
        if token.startswith('Bearer '):
            token = token[7:]
        if not token.startswith('sys_account_'):
            return None

        try:
            account_id = int(token.split('_')[2])
            account = Account.objects.select_related('tenant').get(id=account_id, status=1)
            request.account = account
            request.tenant = account.tenant
        except (IndexError, ValueError, Account.DoesNotExist):
            request.account = None
            request.tenant = None

        return None


class TenantMiddleware(MiddlewareMixin):
    """组织上下文中间件：确保每个请求都有组织上下文"""

    def process_view(self, request, view_func, view_args, view_kwargs):
        path = request.path
        if any(path.endswith(suffix) for suffix in ['/auth/login', '/auth/logout', '/health/', '/config/']):
            return None

        if not hasattr(request, 'tenant') or request.tenant is None:
            account = getattr(request, 'account', None)
            if account and hasattr(account, 'tenant'):
                request.tenant = account.tenant
            else:
                request.tenant = None

        return None
