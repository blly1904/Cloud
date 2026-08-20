# -*- coding: utf-8 -*-
"""
内部API认证权限类
用于验证来自腾讯云函数等内部服务的请求
"""
from rest_framework.permissions import BasePermission
from django.conf import settings


class InternalApiKeyPermission(BasePermission):
    """内部API密钥验证权限类"""

    def has_permission(self, request, view):
        key = request.headers.get('X-Internal-Token', '')
        expected_key = getattr(settings, 'INTERNAL_API_KEY', '')
        return bool(key and key == expected_key)
