# -*- coding: utf-8 -*-
"""
系统配置 API
系统设置配置
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema
from v1.models.account import Config
from v1.serializers.config import ConfigSerializer


class ConfigListView(APIView):
    """配置列表"""

    @extend_schema(tags=['系统'])
    def get(self, request):
        group = request.query_params.get('group')

        queryset = Config.objects.all()
        if group:
            queryset = queryset.filter(group=group)

        queryset = queryset.order_by('group', 'sort_order', 'id')

        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 100))
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        configs = queryset[start:end]

        return Response({
            'code': 0,
            'message': 'success',
            'data': ConfigSerializer(configs, many=True).data,
            'count': total
        })


class ConfigUpdateView(APIView):
    """批量更新配置"""

    @extend_schema(tags=['系统'])
    def put(self, request):
        items = request.data.get('items', [])
        if not isinstance(items, list):
            return Response({'code': 400, 'message': 'items必须是数组'})

        updated = 0
        for item in items:
            group = item.get('group')
            key = item.get('key')
            value = item.get('value')

            if not group or not key:
                continue

            try:
                config = Config.objects.get(group=group, key=key)
                config.value = str(value) if value is not None else ''
                config.save()
                updated += 1
            except Config.DoesNotExist:
                continue

        return Response({
            'code': 0,
            'message': f'更新了 {updated} 项配置'
        })


class ConfigDetailView(APIView):
    """单个配置"""

    @extend_schema(tags=['系统'])
    def get(self, request, group, key):
        try:
            config = Config.objects.get(group=group, key=key)
        except Config.DoesNotExist:
            return Response({'code': 404, 'message': '配置不存在'})

        return Response({
            'code': 0,
            'data': ConfigSerializer(config).data
        })

class AppConfig(BaseModel):
    """应用配置"""
    app_name: str = Field(default='DC-OPS', description='应用名称')
    version: str = Field(default='1.0.0', description='版本号')
    debug: bool = Field(default=False, description='调试模式')
    timezone: str = Field(default='Asia/Shanghai', description='时区')


class EmailConfig(BaseModel):
    """邮件配置"""
    host: str = Field(description='SMTP 主机')
    port: int = Field(default=587, description='SMTP 端口')
    username: str = Field(description='用户名')
    password: str = Field(description='密码')
    use_tls: bool = Field(default=True, description='是否使用 TLS')

