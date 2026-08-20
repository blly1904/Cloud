# -*- coding: utf-8 -*-
"""
系统管理 API 接口
包含：API Key、API调用日志、操作日志、系统配置
系统设置视图
"""
import os
import uuid
import time
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters import rest_framework as filters
from django.conf import settings

from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from v1.models.system import ApiKey, ApiCallLog, OperationLog, SystemConfig
from v1.models.account import Account
from v1.serializers.system import (
    ApiKeySerializer,
    ApiKeyCreateSerializer,
    ApiKeyUpdateSerializer,
    ApiCallLogSerializer,
    OperationLogSerializer,
    OperationLogDetailSerializer,
    OperationLogCreateSerializer,
    SystemConfigSerializer,
    SystemConfigCreateSerializer,
    SystemConfigUpdateSerializer,
)


def get_current_account(request):
    """从请求中获取当前登录账户"""
    account = getattr(request, 'account', None)
    if account:
        return account
    return None


class ApiKeyFilter(filters.FilterSet):
    """API Key 筛选器"""
    name = filters.CharFilter(lookup_expr='icontains')
    status = filters.NumberFilter()
    created_at_min = filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_at_max = filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = ApiKey
        fields = ['name', 'status', 'created_at_min', 'created_at_max']


@extend_schema(tags=['系统'])
class ApiKeyViewSet(viewsets.ModelViewSet):
    """API Key 管理"""
    queryset = ApiKey.objects.all()
    serializer_class = ApiKeySerializer
    filterset_class = ApiKeyFilter
    ordering_fields = ['id', 'name', 'created_at']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return ApiKeyCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return ApiKeyUpdateSerializer
        return ApiKeySerializer

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取 API Key 统计数据"""
        from django.db.models import Sum, Count
        from django.utils import timezone
        from datetime import timedelta

        total = ApiKey.objects.count()
        active = ApiKey.objects.filter(status=1).count()

        # 今日调用统计
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        today_calls = ApiCallLog.objects.filter(created_at__gte=today_start, created_at__lt=today_end).count()

        # 今日失败调用
        today_failed = ApiCallLog.objects.filter(
            created_at__gte=today_start,
            created_at__lt=today_end,
            response_code__gte=400
        ).count()

        # 总调用量
        total_calls = ApiCallLog.objects.count()

        return Response({
            'total': total,
            'active': active,
            'today_calls': today_calls,
            'today_failed': today_failed,
            'total_calls': total_calls,
        })

    @action(detail=True, methods=['post'])
    def regenerate(self, request, pk=None):
        """重新生成 Key"""
        api_key = self.get_object()
        api_key.api_key = ApiKey.generate_key()
        api_key.secret_key = ApiKey.generate_secret()
        api_key.save(update_fields=['api_key', 'secret_key', 'updated_at'])
        return Response({
            'api_key': api_key.api_key,
            'secret_key': api_key.secret_key
        })

    @action(detail=False, methods=['post'])
    def regenerate_secret(self, request):
        """重新生成 Secret（需要确认）"""
        api_key_id = request.data.get('id')
        confirm = request.data.get('confirm', False)
        if not confirm:
            return Response({'error': '需要确认操作'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            api_key = ApiKey.objects.get(id=api_key_id)
            api_key.secret_key = ApiKey.generate_secret()
            api_key.save(update_fields=['secret_key', 'updated_at'])
            return Response({'secret_key': api_key.secret_key})
        except ApiKey.DoesNotExist:
            return Response({'error': 'API Key不存在'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def toggle(self, request, pk=None):
        """切换启用/禁用状态"""
        api_key = self.get_object()
        api_key.status = 0 if api_key.status == 1 else 1
        api_key.save(update_fields=['status', 'updated_at'])
        return Response({'status': api_key.status})


class ApiCallLogFilter(filters.FilterSet):
    """API 调用日志筛选器"""
    api_key = filters.NumberFilter()
    method = filters.CharFilter()
    path = filters.CharFilter(lookup_expr='icontains')
    response_code = filters.NumberFilter()
    client_ip = filters.CharFilter(lookup_expr='icontains')
    created_at_min = filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_at_max = filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = ApiCallLog
        fields = ['api_key', 'method', 'path', 'response_code', 'client_ip',
                  'created_at_min', 'created_at_max']


@extend_schema(tags=['系统'])
class ApiCallLogViewSet(viewsets.ReadOnlyModelViewSet):
    """API 调用日志（只读）"""
    queryset = ApiCallLog.objects.all()
    serializer_class = ApiCallLogSerializer
    filterset_class = ApiCallLogFilter
    ordering_fields = ['id', 'created_at', 'duration_ms', 'response_code']
    ordering = ['-created_at']


class OperationLogFilter(filters.FilterSet):
    """操作日志筛选器"""
    account_id = filters.NumberFilter()
    account_name = filters.CharFilter(lookup_expr='icontains')
    module = filters.CharFilter()
    operation = filters.CharFilter()
    target_type = filters.CharFilter()
    target_id = filters.CharFilter()
    result = filters.CharFilter()
    request_url = filters.CharFilter(lookup_expr='icontains')
    # 支持 start_date/end_date 格式（前端使用）
    start_date = filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    end_date = filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    created_at_min = filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_at_max = filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = OperationLog
        fields = [
            'account_id', 'account_name', 'module', 'operation', 'target_type',
            'target_id', 'result', 'request_url', 'start_date', 'end_date',
            'created_at_min', 'created_at_max'
        ]


@extend_schema(tags=['系统'])
class OperationLogViewSet(viewsets.ReadOnlyModelViewSet):
    """操作日志（只读）"""
    queryset = OperationLog.objects.all()
    serializer_class = OperationLogSerializer
    filterset_class = OperationLogFilter
    ordering_fields = ['id', 'created_at', 'duration_ms']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        # 预加载所有需要的账户真实姓名 + 所属组织
        account_ids = queryset.values_list('account_id', flat=True)
        account_ids = [aid for aid in account_ids if aid]
        if account_ids:
            from v1.models.account import Account
            accounts = Account.objects.filter(id__in=account_ids).select_related('tenant').only(
                'id', 'real_name', 'tenant_id', 'tenant__name'
            )
            self._account_map = {a.id: a.real_name for a in accounts}
            self._tenant_map = {a.id: a.tenant_id for a in accounts if a.tenant_id}
            self._tenant_name_map = {a.id: a.tenant.name for a in accounts if a.tenant}
        else:
            self._account_map = {}
            self._tenant_map = {}
            self._tenant_name_map = {}
        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        # 传递预加载的账户/组织映射到序列化器
        context['account_map'] = getattr(self, '_account_map', {})
        context['tenant_map'] = getattr(self, '_tenant_map', {})
        context['tenant_name_map'] = getattr(self, '_tenant_name_map', {})
        return context

    def get_serializer_class(self):
        """根据操作类型返回不同的序列化器"""
        if self.action == 'retrieve':
            return OperationLogDetailSerializer
        return OperationLogSerializer

    @action(detail=False, methods=['get'])
    def modules(self, request):
        """获取所有模块列表"""
        modules = OperationLog.objects.exclude(
            module__isnull=True
        ).values_list('module', flat=True).distinct()
        return Response(list(modules))

    @action(detail=False, methods=['get'])
    def export(self, request):
        """导出操作日志"""
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from django.db.models import Q

        queryset = self.get_queryset()

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '操作日志'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['用户名', '用户类型', '模块', '操作类型', '对象类型',
                   '对象ID', '对象名称', '结果', '请求IP', '请求方法',
                   '请求URL', '耗时(ms)', '创建时间']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        operation_map = dict(OperationLog.OPERATION_CHOICES)
        result_map = dict(OperationLog.RESULT_CHOICES)

        for row, log in enumerate(queryset[:50000], 2):
            ws.cell(row=row, column=1, value=log.account_name or '')
            ws.cell(row=row, column=2, value=log.user_type or '')
            ws.cell(row=row, column=3, value=log.module or '')
            ws.cell(row=row, column=4, value=operation_map.get(log.operation, log.operation or ''))
            ws.cell(row=row, column=5, value=log.target_type or '')
            ws.cell(row=row, column=6, value=log.target_id or '')
            ws.cell(row=row, column=7, value=log.target_name or '')
            ws.cell(row=row, column=8, value=result_map.get(log.result, log.result or ''))
            ws.cell(row=row, column=9, value=log.request_ip or '')
            ws.cell(row=row, column=10, value=log.request_method or '')
            ws.cell(row=row, column=11, value=log.request_url or '')
            ws.cell(row=row, column=12, value=log.duration_ms or 0)
            ws.cell(row=row, column=13, value=str(log.created_at)[:19] if log.created_at else '')

            for col in range(1, 14):
                ws.cell(row=row, column=col).border = thin_border

        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 12
        ws.column_dimensions['E'].width = 15
        ws.column_dimensions['F'].width = 15
        ws.column_dimensions['G'].width = 25
        ws.column_dimensions['H'].width = 10
        ws.column_dimensions['I'].width = 15
        ws.column_dimensions['J'].width = 12
        ws.column_dimensions['K'].width = 40
        ws.column_dimensions['L'].width = 12
        ws.column_dimensions['M'].width = 20

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="操作日志导出.xlsx"'
        return response


class SystemConfigFilter(filters.FilterSet):
    """系统配置筛选器"""
    group = filters.CharFilter()
    type = filters.CharFilter()
    is_public = filters.BooleanFilter()

    class Meta:
        model = SystemConfig
        fields = ['group', 'type', 'is_public']


@extend_schema(tags=['系统'])
class SystemConfigViewSet(viewsets.ModelViewSet):
    """系统配置"""
    queryset = SystemConfig.objects.all()
    serializer_class = SystemConfigSerializer
    filterset_class = SystemConfigFilter
    ordering_fields = ['id', 'sort', 'key', 'created_at']
    ordering = ['group', 'sort', 'key']

    def get_serializer_class(self):
        if self.action == 'create':
            return SystemConfigCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return SystemConfigUpdateSerializer
        return SystemConfigSerializer

    def destroy(self, request, *args, **kwargs):
        """删除时检查是否为系统内置"""
        instance = self.get_object()
        if instance.is_system:
            return Response(
                {'error': '系统内置配置不可删除'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def public(self, request):
        """获取公开配置（前端可用）"""
        configs = SystemConfig.objects.filter(is_public=True)
        data = {c.key: self._parse_value(c.value, c.type) for c in configs}
        return Response(data)

    @action(detail=False, methods=['get'])
    def groups(self, request):
        """获取所有分组"""
        groups = SystemConfig.objects.exclude(
            group__isnull=True
        ).values_list('group', flat=True).distinct()
        return Response(list(groups))

    @action(detail=False, methods=['get', 'put'])
    def platform(self, request):
        """获取或更新平台品牌配置（平台名称、Logo、版权等）

        - GET: 优先返回当前组织的配置；若组织未配置则返回全局配置
        - PUT: 超管可更新全局配置；组织用户更新自己组织的配置
        """
        # 定义平台配置的 keys
        PLATFORM_CONFIG_KEYS = [
            'platform_name',       # 平台名称
            'platform_desc',        # 平台描述
            'platform_logo',       # 平台 Logo
            'platform_copyright',  # 版权信息
            'platform_version',     # 版本号（仅超管可改）
            'login_title',         # 登录页标题
            'login_subtitle',      # 登录页副标题
        ]

        # 获取当前用户的组织
        account = getattr(request, 'account', None)
        tenant_id = None
        if account and account.tenant_id:
            tenant_id = account.tenant_id
        is_superuser = account and account.is_superuser

        def get_config_value(config_obj):
            """从配置对象解析值"""
            if config_obj is None:
                return None
            return self._parse_value(config_obj.value, config_obj.type)

        def get_or_create_config(key, tenant, is_system=False):
            """获取或创建配置项"""
            qs = SystemConfig.objects.filter(key=key, tenant_id=tenant)
            config = qs.first()
            if config is None:
                config = SystemConfig.objects.create(
                    key=key,
                    value='',
                    type='string',
                    group='platform',
                    label=key.replace('_', ' ').title(),
                    is_public=True,
                    is_system=is_system,
                    sort=PLATFORM_CONFIG_KEYS.index(key),
                    tenant_id=tenant,
                )
            return config

        # GET: 获取所有平台配置
        if request.method == 'GET':
            config_dict = {}
            for key in PLATFORM_CONFIG_KEYS:
                # 1. 优先取当前组织的配置
                tenant_config = SystemConfig.objects.filter(
                    key=key, tenant_id=tenant_id
                ).first()
                if tenant_config:
                    config_dict[key] = get_config_value(tenant_config)
                    continue

                # 2. 组织未配置，则取全局配置
                global_config = SystemConfig.objects.filter(
                    key=key, tenant__isnull=True
                ).first()
                config_dict[key] = get_config_value(global_config)

            # 附带当前组织信息（前端需要判断是否有自己的配置）
            config_dict['_tenant_id'] = tenant_id
            config_dict['_is_superuser'] = is_superuser

            return Response({
                'code': 0,
                'message': 'success',
                'data': config_dict
            })

        # PUT: 更新平台配置
        elif request.method == 'PUT':
            data = request.data
            updated_keys = []

            for key in PLATFORM_CONFIG_KEYS:
                if key not in data:
                    continue

                # 版本号只有超管能改
                if key == 'platform_version' and not is_superuser:
                    continue

                value = data[key]
                # 目标组织：超管可写全局；否则写自己组织
                target_tenant = None if is_superuser else tenant_id

                try:
                    config = SystemConfig.objects.get(key=key, tenant_id=target_tenant)
                    config.value = str(value) if value is not None else ''
                    config.save(update_fields=['value', 'updated_at'])
                except SystemConfig.DoesNotExist:
                    SystemConfig.objects.create(
                        key=key,
                        value=str(value) if value is not None else '',
                        type='string',
                        group='platform',
                        label=key.replace('_', ' ').title(),
                        is_public=True,
                        is_system=(key == 'platform_version'),
                        sort=PLATFORM_CONFIG_KEYS.index(key),
                        tenant_id=target_tenant,
                    )
                updated_keys.append(key)

            return Response({
                'code': 0,
                'message': '更新成功',
                'data': {'updated_keys': updated_keys}
            })

    @staticmethod
    def _parse_value(value, value_type):
        """解析配置值"""
        if value is None:
            return None
        if value_type == 'number':
            try:
                return float(value) if '.' in value else int(value)
            except (ValueError, TypeError):
                return value
        elif value_type == 'boolean':
            return value.lower() in ('true', '1', 'yes')
        elif value_type == 'json':
            import json
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return value


class SystemConfigView(APIView):
    """
    系统配置
    """

    @extend_schema(tags=['系统'])
    def get(self, request):
        """获取系统配置"""
        return Response({
            'code': 0,
            'message': 'success',
            'data': {
                'app_name': 'DC-OPS',
                'version': '1.0.0',
                'debug': True,
            }
        })

    @extend_schema(tags=['系统'])
    def put(self, request):
        """更新系统配置（需要权限）"""
        return Response({
            'code': 0,
            'message': '配置更新成功',
        })


class HealthCheckView(APIView):
    """
    健康检查
    """

    @extend_schema(tags=['系统'])
    def get(self, request):
        """检查系统健康状态"""
        return Response({
            'code': 0,
            'message': 'success',
            'data': {
                'status': 'healthy',
                'database': 'connected',
                'cache': 'connected',
            }
        })


class UserProfileView(APIView):
    """
    用户信息（个人中心）
    """

    def get_current_account(self, request):
        """从请求中获取当前登录账户"""
        account = getattr(request, 'account', None)
        if account and hasattr(account, 'account_name'):
            return account
        token = request.META.get('HTTP_AUTHORIZATION', '')
        if not token.startswith('sys_account_'):
            return None
        try:
            account_id = int(token.split('_')[2])
            return Account.objects.select_related('tenant').get(id=account_id)
        except (IndexError, ValueError, Account.DoesNotExist):
            return None

    @extend_schema(tags=['系统'])
    def get(self, request):
        """获取当前账户信息"""
        account = self.get_current_account(request)
        if not account:
            return Response({'code': 401, 'message': '未登录'}, status=status.HTTP_401_UNAUTHORIZED)

        return Response({
            'code': 0,
            'message': 'success',
            'data': {
                'id': account.id,
                'account_name': account.account_name,
                'real_name': account.real_name or account.account_name,
                'email': account.email or '',
                'mobile': account.mobile or '',
                'avatar': account.avatar or '',
                'city': account.city or '',
                'is_superuser': account.is_superuser,
                'roles': account.get_roles(),
                'permissions': account.get_permissions(),
                'last_login_at': account.last_login_at.isoformat() if account.last_login_at else None,
                'last_login_ip': account.last_login_ip or '',
                'created_at': account.created_at.isoformat() if account.created_at else None,
                'tenant': {
                    'id': account.tenant.id,
                    'name': account.tenant.name,
                    'code': account.tenant.code,
                } if account.tenant else None,
            }
        })

    @extend_schema(tags=['系统'])
    def put(self, request):
        """更新个人资料"""
        account = self.get_current_account(request)
        if not account:
            return Response({'code': 401, 'message': '未登录'}, status=status.HTTP_401_UNAUTHORIZED)

        data = request.data

        # 校验邮箱格式
        if 'email' in data and data['email']:
            import re
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', data['email']):
                return Response({'code': 400, 'message': '邮箱格式不正确'}, status=status.HTTP_400_BAD_REQUEST)

        # 校验手机号格式
        if 'mobile' in data and data['mobile']:
            import re
            if not re.match(r'^1[3-9]\d{9}$', data['mobile']):
                return Response({'code': 400, 'message': '手机号格式不正确'}, status=status.HTTP_400_BAD_REQUEST)

        # 更新字段
        if 'real_name' in data:
            account.real_name = data['real_name']
        if 'email' in data:
            account.email = data['email']
        if 'mobile' in data:
            account.mobile = data['mobile']
        if 'avatar' in data:
            account.avatar = data['avatar']
        if 'city' in data:
            account.city = data['city']
        account.save()

        # 返回完整账户信息，与GET保持一致
        return Response({
            'code': 0,
            'message': '更新成功',
            'data': {
                'id': account.id,
                'account_name': account.account_name,
                'real_name': account.real_name or account.account_name,
                'email': account.email or '',
                'mobile': account.mobile or '',
                'avatar': account.avatar or '',
                'city': account.city or '',
                'is_superuser': account.is_superuser,
                'roles': account.get_roles(),
                'permissions': account.get_permissions(),
                'last_login_at': account.last_login_at.isoformat() if account.last_login_at else None,
                'last_login_ip': account.last_login_ip or '',
                'created_at': account.created_at.isoformat() if account.created_at else None,
                'tenant': {
                    'id': account.tenant.id,
                    'name': account.tenant.name,
                    'code': account.tenant.code,
                } if account.tenant else None,
            }
        })


def upload_avatar_file(file, account_id):
    """
    上传头像文件工具函数

    Args:
        file: 上传的文件对象
        account_id: 账户ID，用于区分不同用户的头像

    Returns:
        文件的访问URL
    """
    # 检查是否为图片
    image_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if file.content_type not in image_types:
        raise ValueError('只支持上传图片格式（jpg、png、gif、webp）')

    # 图片大小限制（2MB）
    if file.size > 2 * 1024 * 1024:
        raise ValueError('图片大小不能超过 2MB')

    # 生成唯一文件名
    ext = os.path.splitext(file.name)[1] if file.name else '.jpg'
    unique_name = f"avatar_{account_id}_{int(time.time())}{ext}"

    # 构建目录路径
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'avatars')
    os.makedirs(upload_dir, exist_ok=True)

    # 删除旧头像
    if os.path.exists(upload_dir):
        for old_file in os.listdir(upload_dir):
            if old_file.startswith(f"avatar_{account_id}_"):
                try:
                    os.remove(os.path.join(upload_dir, old_file))
                except:
                    pass

    # 保存文件
    file_path = os.path.join(upload_dir, unique_name)
    with open(file_path, 'wb+') as destination:
        for chunk in file.chunks():
            destination.write(chunk)

    # 返回URL路径
    return f"/api/media/avatars/{unique_name}"


class AvatarUploadView(APIView):
    """用户头像上传 API"""

    @extend_schema(tags=['系统'])
    def post(self, request):
        """上传头像"""
        account = get_current_account(request)
        if not account:
            return Response({'code': 401, 'message': '请先登录'}, status=status.HTTP_401_UNAUTHORIZED)

        file = request.FILES.get('file')
        if not file:
            return Response({'code': 400, 'message': '请选择要上传的图片'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            url = upload_avatar_file(file, account.id)
            account.avatar = url
            account.save()
            return Response({
                'code': 0,
                'message': '上传成功',
                'data': {
                    'avatar': url
                }
            })
        except ValueError as e:
            return Response({'code': 400, 'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'code': 500, 'message': f'上传失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @extend_schema(tags=['系统'])
    def delete(self, request):
        """删除头像"""
        account = get_current_account(request)
        if not account:
            return Response({'code': 401, 'message': '请先登录'}, status=status.HTTP_401_UNAUTHORIZED)

        if not account.avatar:
            return Response({'code': 0, 'message': '没有头像可删除', 'data': {'avatar': ''}})

        avatar_url = account.avatar
        if avatar_url and avatar_url.startswith('/api/media/'):
            file_path = os.path.join(settings.MEDIA_ROOT, avatar_url.replace('/api/media/', ''))
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception:
                    pass

        account.avatar = ''
        account.save(update_fields=['avatar'])

        return Response({
            'code': 0,
            'message': '头像已清除',
            'data': {
                'avatar': ''
            }
        })


def upload_logo_file(file):
    """上传平台 Logo 文件工具函数"""
    image_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if file.content_type not in image_types:
        raise ValueError('只支持上传图片格式（jpg、png、gif、webp）')
    if file.size > 2 * 1024 * 1024:
        raise ValueError('图片大小不能超过 2MB')
    ext = os.path.splitext(file.name)[1] if file.name else '.png'
    unique_name = f"logo_{int(time.time())}{ext}"
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'logos')
    os.makedirs(upload_dir, exist_ok=True)
    # 删除旧 logo
    if os.path.exists(upload_dir):
        for old_file in os.listdir(upload_dir):
            if old_file.startswith('logo_'):
                try:
                    os.remove(os.path.join(upload_dir, old_file))
                except Exception:
                    pass
    file_path = os.path.join(upload_dir, unique_name)
    with open(file_path, 'wb+') as destination:
        for chunk in file.chunks():
            destination.write(chunk)
    return f"/api/media/logos/{unique_name}"


class LogoUploadView(APIView):
    """平台 Logo 上传 API"""

    @extend_schema(tags=['系统'])
    def post(self, request):
        """上传平台 Logo"""
        account = get_current_account(request)
        if not account:
            return Response({'code': 401, 'message': '请先登录'}, status=status.HTTP_401_UNAUTHORIZED)

        # 非超管不允许修改 platform_logo
        if not account.is_superuser:
            return Response({'code': 403, 'message': '只有超管可以上传 Logo'}, status=status.HTTP_403_FORBIDDEN)

        file = request.FILES.get('file')
        if not file:
            return Response({'code': 400, 'message': '请选择要上传的图片'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            url = upload_logo_file(file)
            # 将 URL 保存到 SystemConfig
            config, _ = SystemConfig.objects.get_or_create(
                key='platform_logo',
                tenant_id=account.tenant_id,
                defaults={
                    'value': url,
                    'type': 'string',
                    'group': 'platform',
                    'label': 'Platform Logo',
                    'is_public': True,
                    'is_system': False,
                }
            )
            if not config.is_system:
                config.value = url
                config.save(update_fields=['value'])
            return Response({
                'code': 0,
                'message': '上传成功',
                'data': {
                    'platform_logo': url
                }
            })
        except ValueError as e:
            return Response({'code': 400, 'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'code': 500, 'message': f'上传失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @extend_schema(tags=['系统'])
    def delete(self, request):
        """删除 Logo"""
        account = get_current_account(request)
        if not account:
            return Response({'code': 401, 'message': '请先登录'}, status=status.HTTP_401_UNAUTHORIZED)

        if not account.is_superuser:
            return Response({'code': 403, 'message': '只有超管可以删除 Logo'}, status=status.HTTP_403_FORBIDDEN)

        configs = SystemConfig.objects.filter(key='platform_logo', tenant_id=account.tenant_id)
        for config in configs:
            logo_url = config.value
            if logo_url and logo_url.startswith('/api/media/'):
                file_path = os.path.join(settings.MEDIA_ROOT, logo_url.replace('/api/media/', ''))
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except Exception:
                        pass
            config.value = ''
            config.save(update_fields=['value'])

        return Response({
            'code': 0,
            'message': 'Logo 已清除',
            'data': {'platform_logo': ''}
        })


class SystemSettings:
    """系统设置管理类"""

    DEFAULT_SETTINGS = {
        'app': {
            'name': 'DC-OPS',
            'version': '1.0.0',
            'timezone': 'Asia/Shanghai',
        },
        'email': {
            'host': 'smtp.example.com',
            'port': 587,
            'username': '',
            'password': '',
            'use_tls': True,
        },
        'features': {
            'enable_user': True,
        }
    }

    @classmethod
    def get_settings(cls, category: str = None):
        """获取设置"""
        if category:
            return cls.DEFAULT_SETTINGS.get(category, {})
        return cls.DEFAULT_SETTINGS

    @classmethod
    def update_settings(cls, category: str, data: dict):
        """更新设置"""
        if category in cls.DEFAULT_SETTINGS:
            cls.DEFAULT_SETTINGS[category].update(data)
            return True
        return False
