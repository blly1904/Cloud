# -*- coding: utf-8 -*-
"""
系统配置序列化器
"""
from rest_framework import serializers
from v1.models.account import Config


class ConfigSerializer(serializers.ModelSerializer):
    """系统配置序列化器"""

    class Meta:
        model = Config
        fields = ['id', 'group', 'key', 'value', 'name', 'description',
                  'type', 'options', 'is_public', 'sort_order', 'created_at']
        read_only_fields = ['id', 'created_at']
