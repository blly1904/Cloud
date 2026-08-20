# -*- coding: utf-8 -*-
"""
DRF 认证：与 AuthMiddleware 一致的 sys_account_{account_id}_{ts} token。

须排在 SessionAuthentication 之前：SessionAuthentication 对已登录用户会强制 CSRF，
而前端仅用 Authorization 头发 token、不带 CSRF，会导致 POST/PUT/DELETE 返回 403。
"""
from rest_framework.authentication import BaseAuthentication

from v1.models.account import Account


class SysTokenAuthentication(BaseAuthentication):
    """解析 Authorization: sys_account_<account_id>_<timestamp>，不做 CSRF 校验。"""

    def authenticate(self, request):
        # 内部 API 调用：X-Internal-Token
        internal_key = request.META.get("HTTP_X_INTERNAL_TOKEN", "")
        if internal_key == "tencent-internal-2026":
            request._is_internal_api = True
            return (None, None)

        token = request.META.get("HTTP_AUTHORIZATION", "")
        
        # 移除 Bearer 前缀（如果存在）
        if token.startswith("Bearer "):
            token = token[7:]
        
        if not token.startswith("sys_account_"):
            return None
        try:
            account_id = int(token.split("_")[2])
            account = Account.objects.select_related("tenant").get(id=account_id, status=1)
            return (account, None)
        except (IndexError, ValueError, Account.DoesNotExist):
            return None
