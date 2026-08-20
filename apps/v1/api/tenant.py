# -*- coding: utf-8 -*-
"""
组织管理 API
包含：组织 CRUD、组织统计、组织用户管理
"""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema

from v1.models.tenant import Tenant
from v1.models.account import Account
from v1.serializers.tenant import (
    TenantSerializer,
    TenantCreateSerializer,
    TenantUpdateSerializer,
    TenantSimpleSerializer,
    TenantUserSerializer,
    TenantStatsSerializer,
)


class TenantFilter(filters.FilterSet):
    """组织筛选器"""
    search = filters.CharFilter(method='search_filter')
    created_at_min = filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_at_max = filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Tenant
        fields = ['status', 'created_at_min', 'created_at_max']

    def search_filter(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value) |
            Q(code__icontains=value) |
            Q(contact__icontains=value) |
            Q(mobile__icontains=value) |
            Q(email__icontains=value)
        )


@extend_schema(tags=['组织'])
class TenantViewSet(viewsets.ModelViewSet):
    """组织管理 ViewSet"""
    
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    filterset_class = TenantFilter
    ordering_fields = ['id', 'name', 'code', 'created_at', 'status']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """根据操作返回不同的序列化器"""
        if self.action == 'create':
            return TenantCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TenantUpdateSerializer
        elif self.action == 'stats':
            return TenantStatsSerializer
        elif self.action == 'accounts':
            return TenantUserSerializer
        return TenantSerializer
    
    def get_queryset(self):
        """超级管理员可访问所有组织，普通用户只能访问自己的"""
        account = getattr(self.request, 'account', None)
        if account and getattr(account, 'is_superuser', False):
            return Tenant.objects.all()
        if account and hasattr(account, 'tenant') and account.tenant:
            return Tenant.objects.filter(id=account.tenant.id)
        return Tenant.objects.none()
    
    def create(self, request, *args, **kwargs):
        """创建组织"""
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'code': 400,
                'message': '参数错误',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        tenant = serializer.save()
        return Response({
            'code': 0,
            'message': '创建成功',
            'data': TenantSerializer(tenant).data
        }, status=status.HTTP_201_CREATED)
    
    def update(self, request, *args, **kwargs):
        """更新组织"""
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data)
        if not serializer.is_valid():
            return Response({
                'code': 400,
                'message': '参数错误',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        tenant = serializer.save()
        return Response({
            'code': 0,
            'message': '更新成功',
            'data': TenantSerializer(tenant).data
        })
    
    def destroy(self, request, *args, **kwargs):
        """删除组织"""
        instance = self.get_object()

        account_count = instance.accounts.count()
        if account_count > 0:
            return Response({
                'code': 400,
                'message': f'该组织下还有 {account_count} 个用户，无法删除'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        instance.delete()
        return Response({
            'code': 0,
            'message': '删除成功'
        })
    
    @action(detail=True, methods=['get'], url_path='stats')
    def stats(self, request, pk=None):
        """获取组织统计信息"""
        tenant = self.get_object()
        serializer = TenantStatsSerializer(tenant)
        return Response({
            'code': 0,
            'message': 'success',
            'data': serializer.data
        })
    
    @action(detail=True, methods=['get', 'post'], url_path='accounts')
    def accounts(self, request, pk=None):
        """获取/添加组织用户"""
        tenant = self.get_object()
        
        if request.method == 'GET':
            queryset = Account.objects.filter(tenant=tenant)
            
            search = request.query_params.get('search')
            status_value = request.query_params.get('status')
            
            if search:
                queryset = queryset.filter(
                    Q(account_name__icontains=search) |
                    Q(real_name__icontains=search) |
                    Q(mobile__icontains=search) |
                    Q(email__icontains=search)
                )
            if status_value is not None:
                queryset = queryset.filter(status=int(status_value))
            
            queryset = queryset.distinct().order_by('-created_at')
            
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 20))
            total = queryset.count()
            start = (page - 1) * page_size
            end = start + page_size
            accounts = queryset[start:end]
            
            data = [TenantUserSerializer(u).data for u in accounts]
            
            return Response({
                'code': 0,
                'message': 'success',
                'data': data,
                'count': total,
                'page': page,
                'page_size': page_size
            })
        
        elif request.method == 'POST':
            from v1.serializers.account import AccountCreateUpdateSerializer

            data = request.data.copy()
            data['tenant_id'] = tenant.id
            
            serializer = AccountCreateUpdateSerializer(data=data)
            if not serializer.is_valid():
                return Response({
                    'code': 400,
                    'message': '参数错误',
                    'errors': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
            
            account_name = serializer.validated_data.get('account_name')
            if Account.objects.filter(account_name=account_name).exists():
                return Response({
                    'code': 400,
                    'message': '用户名已存在'
                }, status=status.HTTP_400_BAD_REQUEST)

            account = serializer.save()
            return Response({
                'code': 0,
                'message': '创建成功',
                'data': TenantUserSerializer(account).data
            }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'], url_path='simple')
    def simple_list(self, request):
        """获取简单组织列表（用于下拉选择）"""
        account = getattr(request, 'account', None)
        queryset = self.get_queryset()
        # 超管返回所有组织（包括禁用的），让前端决定显示
        if not (account and getattr(account, 'is_superuser', False)):
            queryset = queryset.filter(status=1)
        serializer = TenantSimpleSerializer(queryset, many=True)
        return Response({
            'code': 0,
            'message': 'success',
            'data': serializer.data
        })


class TenantOptionsView(APIView):
    """组织选项 API"""

    @extend_schema(tags=['组织'])
    def get(self, request):
        """获取所有启用的组织列表"""
        account = getattr(request, 'account', None)
        
        if account and getattr(account, 'is_superuser', False):
            tenants = Tenant.objects.filter(status=1).order_by('name')
        elif account and hasattr(account, 'tenant') and account.tenant:
            tenants = Tenant.objects.filter(id=account.tenant.id, status=1)
        else:
            tenants = Tenant.objects.none()
        
        data = [{
            'value': t.id,
            'label': t.name,
            'code': t.code,
            'max_accounts': t.max_accounts,
            'account_count': t.accounts.count()
        } for t in tenants]
        
        return Response({
            'code': 0,
            'message': 'success',
            'data': data
        })


class TenantExportView(APIView):
    """组织导出"""

    @extend_schema(tags=['组织'])
    def get(self, request):
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        account = getattr(request, 'account', None)
        if account and getattr(account, 'is_superuser', False):
            queryset = Tenant.objects.all()
        elif account and hasattr(account, 'tenant') and account.tenant:
            queryset = Tenant.objects.filter(id=account.tenant.id)
        else:
            queryset = Tenant.objects.none()

        # 支持筛选
        search = request.query_params.get('search')
        status_value = request.query_params.get('status')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(code__icontains=search) |
                Q(contact__icontains=search) |
                Q(mobile__icontains=search) |
                Q(email__icontains=search)
            )
        if status_value is not None:
            queryset = queryset.filter(status=int(status_value))

        queryset = queryset.order_by('-created_at')

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '组织列表'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['组织名称', '组织代码', '联系人', '手机号', '邮箱', '状态', '用户数', '创建时间']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        status_map = {1: '启用', 0: '禁用'}

        for row, tenant in enumerate(queryset[:10000], 2):
            ws.cell(row=row, column=1, value=tenant.name)
            ws.cell(row=row, column=2, value=tenant.code or '')
            ws.cell(row=row, column=3, value=tenant.contact or '')
            ws.cell(row=row, column=4, value=tenant.mobile or '')
            ws.cell(row=row, column=5, value=tenant.email or '')
            ws.cell(row=row, column=6, value=status_map.get(tenant.status, ''))
            ws.cell(row=row, column=7, value=tenant.accounts.count())
            ws.cell(row=row, column=8, value=str(tenant.created_at)[:19] if tenant.created_at else '')

            for col in range(1, 9):
                ws.cell(row=row, column=col).border = thin_border

        # 调整列宽
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 25
        ws.column_dimensions['F'].width = 10
        ws.column_dimensions['G'].width = 10
        ws.column_dimensions['H'].width = 20

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="组织导出.xlsx"'
        return response


class TenantImportView(APIView):
    """组织导入"""

    @extend_schema(tags=['组织'])
    def post(self, request):
        import openpyxl
        from django.db import transaction

        file = request.FILES.get('file')
        if not file:
            return Response({'code': 400, 'message': '请上传文件'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            wb = openpyxl.load_workbook(file)
            ws = wb.active
        except Exception:
            return Response({'code': 400, 'message': '文件格式错误，请上传 Excel 文件'}, status=status.HTTP_400_BAD_REQUEST)

        headers = [cell.value for cell in ws[1]]
        required_headers = ['组织名称']
        for rh in required_headers:
            if rh not in headers:
                return Response({'code': 400, 'message': f'缺少必填列：{rh}'}, status=status.HTTP_400_BAD_REQUEST)

        name_idx = headers.index('组织名称')
        code_idx = headers.index('组织代码') if '组织代码' in headers else -1
        contact_idx = headers.index('联系人') if '联系人' in headers else -1
        mobile_idx = headers.index('手机号') if '手机号' in headers else -1
        email_idx = headers.index('邮箱') if '邮箱' in headers else -1
        status_idx = headers.index('状态') if '状态' in headers else -1

        status_map = {'启用': 1, '禁用': 0, '1': 1, '0': 0}

        success_count = 0
        error_count = 0
        errors = []

        with transaction.atomic():
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not row[name_idx]:
                    continue

                try:
                    name = str(row[name_idx]).strip()

                    if not name:
                        error_count += 1
                        errors.append(f'第{row_num}行：组织名称不能为空')
                        continue

                    code = str(row[code_idx]).strip() if code_idx >= 0 and row[code_idx] else ''

                    # 检查名称或代码是否已存在
                    if Tenant.objects.filter(name=name).exists():
                        error_count += 1
                        errors.append(f'第{row_num}行：组织名称「{name}」已存在')
                        continue
                    if code and Tenant.objects.filter(code=code).exists():
                        error_count += 1
                        errors.append(f'第{row_num}行：组织代码「{code}」已存在')
                        continue

                    contact = str(row[contact_idx]).strip() if contact_idx >= 0 and row[contact_idx] else ''
                    mobile = str(row[mobile_idx]).strip() if mobile_idx >= 0 and row[mobile_idx] else ''
                    email = str(row[email_idx]).strip() if email_idx >= 0 and row[email_idx] else ''
                    status_val = 1
                    if status_idx >= 0 and row[status_idx]:
                        status_str = str(row[status_idx]).strip()
                        status_val = status_map.get(status_str, 1)

                    tenant = Tenant.objects.create(
                        name=name,
                        code=code,
                        contact=contact,
                        mobile=mobile,
                        email=email,
                        status=status_val,
                    )
                    success_count += 1

                except Exception as e:
                    error_count += 1
                    errors.append(f'第{row_num}行：{str(e)}')

        message = f'导入完成：成功 {success_count} 条'
        if errors:
            message += f'，失败 {error_count} 条'

        return Response({
            'code': 0 if error_count == 0 else 1,
            'message': message,
            'data': {
                'success_count': success_count,
                'error_count': error_count,
                'errors': errors[:20]
            }
        })


class TenantImportTemplateView(APIView):
    """组织导入模板下载"""

    @extend_schema(tags=['组织'])
    def get(self, request):
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '组织导入模板'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['组织名称', '组织代码', '联系人', '手机号', '邮箱', '状态']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        examples = [
            ['北京分公司', 'bj', '张三', '13800138001', 'bj@example.com', '启用'],
            ['上海分公司', 'sh', '李四', '13800138002', 'sh@example.com', '启用'],
            ['广州分公司', 'gz', '王五', '13800138003', 'gz@example.com', '启用'],
        ]

        for row_num, example in enumerate(examples, 2):
            for col, value in enumerate(example, 1):
                ws.cell(row=row_num, column=col, value=value)
                ws.cell(row=row_num, column=col).border = thin_border

        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 25
        ws.column_dimensions['F'].width = 10

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="组织导入模板.xlsx"'
        return response

