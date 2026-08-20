# -*- coding: utf-8 -*-
"""
认证序列化器
"""
from rest_framework import serializers
from v1.models.account import Account


class LoginSerializer(serializers.Serializer):
    """登录请求"""
    account_name = serializers.CharField(required=True, max_length=64)
    password = serializers.CharField(required=True, max_length=128, write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码请求"""
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, min_length=6, max_length=32)
