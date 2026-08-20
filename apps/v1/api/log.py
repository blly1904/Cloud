# -*- coding: utf-8 -*-
"""
操作日志 API
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from drf_spectacular.utils import extend_schema
from v1.models.system import OperationLog
from v1.serializers.system import OperationLogSerializer, OperationLogDetailSerializer


class OperationLogListView(APIView):
    """操作日志列表"""

    @extend_schema(tags=['系统'])
    def get(self, request):
        from datetime import datetime

        queryset = OperationLog.objects.all()

        # 按当前组织过滤（非超管）
        account = getattr(request, 'account', None)
        if account and not account.is_superuser:
            # 普通账户只看自己所在组织的日志
            # OperationLog 通过 account_name → Account.tenant_id 关联
            # 使用子查询：只保留 account.tenant_id == 当前账户 tenant_id 的日志
            from v1.models.account import Account as AccountModel
            from django.db.models import Exists, OuterRef
            # 找出属于当前组织的账户名列表
            tenant_account_names = list(
                AccountModel.objects.filter(
                    tenant_id=account.tenant_id
                ).values_list('account_name', flat=True)
            )
            queryset = queryset.filter(account_name__in=tenant_account_names)

        search = request.query_params.get('search')
        module = request.query_params.get('module')
        operation = request.query_params.get('operation')
        result = request.query_params.get('result')
        # 支持多种日期参数格式
        date_from = (
            request.query_params.get('start_date')
            or request.query_params.get('date_from')
        )
        date_to = (
            request.query_params.get('end_date')
            or request.query_params.get('date_to')
        )
        account_name = request.query_params.get('account_name')

        if search:
            queryset = queryset.filter(
                Q(account_name__icontains=search) |
                Q(request_url__icontains=search) |
                Q(target_name__icontains=search)
            )
        if module:
            queryset = queryset.filter(module=module)
        if operation:
            queryset = queryset.filter(operation=operation)
        if result:
            queryset = queryset.filter(result=result)
        if account_name:
            queryset = queryset.filter(account_name=account_name)

        # 日期范围筛选
        if date_from:
            try:
                # 尝试解析 ISO 格式日期
                dt_from = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
                queryset = queryset.filter(created_at__gte=dt_from)
            except ValueError:
                # 如果解析失败，尝试作为字符串处理
                queryset = queryset.filter(created_at__gte=date_from)
        if date_to:
            try:
                dt_to = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
                # 包含当天结束时间
                from datetime import timedelta
                dt_to_end = dt_to.replace(hour=23, minute=59, second=59, microsecond=999999)
                queryset = queryset.filter(created_at__lte=dt_to_end)
            except ValueError:
                queryset = queryset.filter(created_at__lte=date_to)

        queryset = queryset.order_by('-created_at')

        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        logs = list(queryset[start:end])

        # 预加载 account_id -> (real_name, tenant_id, tenant_name) 映射
        # 这样 OperationLogSerializer 不需要逐条查 N+1
        from v1.models.account import Account
        account_ids = list({log.account_id for log in logs if log.account_id})
        accounts = Account.objects.filter(id__in=account_ids).select_related('tenant')
        account_map = {a.id: a.real_name for a in accounts}
        tenant_id_map = {a.id: a.tenant_id for a in accounts}
        tenant_name_map = {}
        for a in accounts:
            if a.tenant:
                tenant_name_map[a.id] = a.tenant.name

        serializer_context = {
            'account_map': account_map,
            'tenant_map': tenant_id_map,
            'tenant_name_map': tenant_name_map,
        }
        data = OperationLogSerializer(logs, many=True, context=serializer_context).data

        return Response({
            'code': 0,
            'message': 'success',
            'data': data,
            'count': total,
            'page': page,
            'page_size': page_size
        })


class OperationLogDetailView(APIView):
    """日志详情"""

    @extend_schema(tags=['系统'])
    def get(self, request, pk):
        try:
            log = OperationLog.objects.get(pk=pk)
        except OperationLog.DoesNotExist:
            return Response({'code': 404, 'message': '日志不存在'})

        data = OperationLogDetailSerializer(log).data

        # 支持 raw=1 参数，返回原始响应数据
        if request.query_params.get('raw') == '1':
            data['raw_response'] = log.raw_response

        # 获取用户权限信息
        user_permissions = []
        user_roles = []
        if log.account_name:
            try:
                from v1.models import Account, AccountRole, RolePermission
                account = Account.objects.filter(account_name=log.account_name).first()
                if account:
                    # 获取账户角色（通过 AccountRole 关联表）
                    account_roles_query = AccountRole.objects.filter(account=account).select_related('role')
                    user_roles = [
                        {'id': ur.role.id, 'name': ur.role.name}
                        for ur in account_roles_query if ur.role.status == 1
                    ]

                    # 获取所有权限（通过角色）
                    permissions_set = set()
                    role_ids = account_roles_query.filter(role__status=1).values_list('role_id', flat=True)
                    role_perms = RolePermission.objects.filter(
                        role_id__in=role_ids,
                        permission__status=1
                    ).select_related('permission')
                    for rp in role_perms:
                        permissions_set.add((rp.permission.id, rp.permission.name, rp.permission.codename))

                    # 按模块分组权限
                    grouped_permissions = {}
                    for rp in role_perms:
                        module_name = rp.permission.module or '其他'
                        if module_name not in grouped_permissions:
                            grouped_permissions[module_name] = []
                        grouped_permissions[module_name].append({
                            'id': rp.permission.id,
                            'name': rp.permission.name,
                            'codename': rp.permission.codename
                        })

                    user_permissions = {
                        module: perms
                        for module, perms in sorted(grouped_permissions.items(), key=lambda x: x[0])
                    }
            except Exception:
                pass

        data['user_roles'] = user_roles
        data['user_permissions'] = user_permissions

        return Response({
            'code': 0,
            'data': data
        })


class OperationLogDeleteView(APIView):
    """删除操作日志"""

    @extend_schema(tags=['系统'])
    def delete(self, request, pk):
        """批量删除"""
        ids = request.data.get('ids', [])
        if not ids:
            return Response({'code': 400, 'message': '请选择要删除的日志'})

        deleted_count, _ = OperationLog.objects.filter(id__in=ids).delete()
        return Response({
            'code': 0,
            'message': f'成功删除 {deleted_count} 条日志',
            'deleted_count': deleted_count
        })


class OperationLogRawView(APIView):
    """获取操作日志原始响应"""

    @extend_schema(tags=['系统'])
    def get(self, request, pk):
        try:
            log = OperationLog.objects.get(pk=pk)
        except OperationLog.DoesNotExist:
            return Response({'code': 404, 'message': '日志不存在'})

        return Response({
            'code': 0,
            'data': {
                'raw_response': log.raw_response,
            }
        })


class OperationLogClearView(APIView):
    """清空所有操作日志"""

    @extend_schema(tags=['系统'])
    def delete(self, request):
        deleted_count, _ = OperationLog.objects.all().delete()
        return Response({
            'code': 0,
            'message': f'成功删除 {deleted_count} 条日志',
            'deleted_count': deleted_count
        })
