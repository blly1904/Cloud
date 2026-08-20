# -*- coding: utf-8 -*-
"""
账户管理 API
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from drf_spectacular.utils import extend_schema
from v1.models.account import Account, AccountRole, Role
from v1.serializers.account import AccountSerializer, AccountDetailSerializer, AccountCreateUpdateSerializer
from v1.core.permissions import require_role, require_permission, apply_data_scope, get_user_data_scope


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def get_current_account(request):
    """从请求中获取当前登录账户"""
    token = request.META.get('HTTP_AUTHORIZATION', '')
    if not token.startswith('sys_account_'):
        return None
    try:
        account_id = int(token.split('_')[2])
        return Account.objects.get(id=account_id)
    except (IndexError, ValueError, Account.DoesNotExist):
        return None


def get_manageable_account(request, pk: int):
    """
    获取当前登录账户有权管理的目标账户。

    - 超级管理员可以管理所有账户。
    - 非超级管理员只能管理同一组织的账户；跨组织视为不存在。
    """
    current_account = getattr(request, 'account', None)
    if current_account is None:
        return None

    queryset = Account.objects.all()
    if not getattr(current_account, 'is_superuser', False):
        queryset = queryset.filter(tenant_id=current_account.tenant_id)

    try:
        return queryset.get(pk=pk)
    except Account.DoesNotExist:
        return None


class AccountListView(APIView):
    """账户列表"""

    @extend_schema(tags=['账户'])
    @require_role('admin', 'dispatcher', 'engineer')
    def get(self, request):
        current_account = getattr(request, 'account', None)
        queryset = Account.objects.all()
        if current_account and not getattr(current_account, 'is_superuser', False):
            queryset = queryset.filter(tenant_id=current_account.tenant_id)

        search = request.query_params.get('search')
        status_value = request.query_params.get('status')
        role = request.query_params.get('role')

        if search:
            queryset = queryset.filter(
                Q(account_name__icontains=search) |
                Q(real_name__icontains=search) |
                Q(mobile__icontains=search) |
                Q(email__icontains=search)
            )
        if status_value is not None:
            queryset = queryset.filter(status=int(status_value))

        if role:
            queryset = queryset.filter(account_roles__role__code=role, account_roles__role__status=1)

        queryset = queryset.distinct().order_by('-created_at')

        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        accounts = queryset[start:end]

        data = []
        for account in accounts:
            account_data = AccountSerializer(account).data
            data.append(account_data)

        return Response({
            'code': 0,
            'message': 'success',
            'data': data,
            'count': total,
            'page': page,
            'page_size': page_size
        })


class AccountCreateView(APIView):
    """创建账户"""

    @extend_schema(tags=['账户'])
    @require_role('admin')
    def post(self, request):
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        creator = getattr(request, 'account', None)
        if (
            creator
            and getattr(creator, 'is_superuser', False) is False
            and getattr(creator, 'tenant_id', None)
        ):
            tid = data.get('tenant_id')
            if tid is None or tid == '':
                data['tenant_id'] = creator.tenant_id

        serializer = AccountCreateUpdateSerializer(data=data)
        if not serializer.is_valid():
            return Response({'code': 400, 'message': '参数错误', 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        account_name = serializer.validated_data.get('account_name')
        if Account.objects.filter(account_name=account_name).exists():
            return Response({'code': 400, 'message': '用户名已存在'}, status=status.HTTP_400_BAD_REQUEST)

        account = serializer.save()

        data = AccountSerializer(account).data
        data['roles'] = account.get_roles()

        return Response({
            'code': 0,
            'message': '创建成功',
            'data': data
        }, status=status.HTTP_201_CREATED)


class AccountBatchCreateView(APIView):
    """批量创建账户"""

    @extend_schema(tags=['账户'])
    @require_role('admin')
    def post(self, request):
        accounts_data = request.data.get('accounts', [])
        if not accounts_data:
            return Response({'code': 400, 'message': '缺少 accounts 参数'}, status=status.HTTP_400_BAD_REQUEST)

        if not isinstance(accounts_data, list):
            return Response({'code': 400, 'message': 'accounts 必须是数组'}, status=status.HTTP_400_BAD_REQUEST)

        if len(accounts_data) > 100:
            return Response({'code': 400, 'message': '单次批量创建最多支持 100 个账户'}, status=status.HTTP_400_BAD_REQUEST)

        creator = getattr(request, 'account', None)
        created_accounts = []
        errors = []

        for idx, account_data in enumerate(accounts_data):
            try:
                data = account_data.copy() if hasattr(account_data, 'copy') else dict(account_data)
                if (
                    creator
                    and getattr(creator, 'is_superuser', False) is False
                    and getattr(creator, 'tenant_id', None)
                ):
                    tid = data.get('tenant_id')
                    if tid is None or tid == '':
                        data['tenant_id'] = creator.tenant_id

                account_name = data.get('account_name')
                if not account_name:
                    errors.append({'index': idx, 'message': '账户名不能为空'})
                    continue

                if Account.objects.filter(account_name=account_name).exists():
                    errors.append({'index': idx, 'message': f'账户名 {account_name} 已存在'})
                    continue

                serializer = AccountCreateUpdateSerializer(data=data)
                if not serializer.is_valid():
                    errors.append({'index': idx, 'message': f'参数错误: {serializer.errors}'})
                    continue

                account = serializer.save()
                created_accounts.append({
                    'id': account.id,
                    'account_name': account.account_name,
                    'real_name': account.real_name,
                })
            except Exception as e:
                errors.append({'index': idx, 'message': str(e)})

        return Response({
            'code': 0 if created_accounts else 400,
            'message': f'成功创建 {len(created_accounts)} 个账户' + (f'，{len(errors)} 个失败' if errors else ''),
            'data': {
                'created': created_accounts,
                'errors': errors,
            }
        }, status=status.HTTP_201_CREATED if created_accounts else status.HTTP_400_BAD_REQUEST)


class AccountDetailView(APIView):
    """账户详情/编辑/启用/禁用"""

    @extend_schema(tags=['账户'])
    @require_permission('account:view')
    def get(self, request, pk):
        account = get_manageable_account(request, pk)
        if account is None:
            return Response({'code': 404, 'message': '账户不存在'}, status=status.HTTP_404_NOT_FOUND)

        data = AccountDetailSerializer(account).data
        return Response({'code': 0, 'data': data})

    @extend_schema(tags=['账户'])
    @require_permission('account:edit')
    def put(self, request, pk):
        """编辑账户"""
        account = get_manageable_account(request, pk)
        if account is None:
            return Response({'code': 404, 'message': '账户不存在'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AccountCreateUpdateSerializer(account, data=request.data, partial=True)
        if not serializer.is_valid():
            import logging
            logger = logging.getLogger('django')
            logger.error(f"Account update validation errors: {serializer.errors}")
            return Response({'code': 400, 'message': '参数错误', 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        account = serializer.save()

        data = AccountSerializer(account).data
        return Response({
            'code': 0,
            'message': '更新成功',
            'data': data
        })

    @extend_schema(tags=['账户'])
    @require_permission('account:delete')
    def delete(self, request, pk):
        """禁用账户（不进行物理删除）。"""
        current_account = getattr(request, 'account', None)
        account = get_manageable_account(request, pk)
        if account is None:
            return Response({'code': 404, 'message': '账户不存在'}, status=status.HTTP_404_NOT_FOUND)

        if current_account and current_account.id == account.id:
            return Response({'code': 400, 'message': '不能禁用当前登录账户'}, status=status.HTTP_400_BAD_REQUEST)

        if account.is_superuser:
            return Response({'code': 400, 'message': '不能禁用超级管理员'}, status=status.HTTP_400_BAD_REQUEST)

        if account.status == 0:
            return Response({'code': 400, 'message': '账户已经是禁用状态'}, status=status.HTTP_400_BAD_REQUEST)

        account.status = 0
        account.save(update_fields=['status', 'updated_at'])
        return Response({'code': 0, 'message': '禁用成功'})

    @extend_schema(tags=['账户'])
    @require_permission('account:edit')
    def post(self, request, pk):
        """启用账户。"""
        account = get_manageable_account(request, pk)
        if account is None:
            return Response({'code': 404, 'message': '账户不存在'}, status=status.HTTP_404_NOT_FOUND)

        if account.is_superuser:
            return Response({'code': 400, 'message': '不能修改超级管理员状态'}, status=status.HTTP_400_BAD_REQUEST)

        if account.status == 1:
            return Response({'code': 400, 'message': '账户已经是启用状态'}, status=status.HTTP_400_BAD_REQUEST)

        account.status = 1
        account.save(update_fields=['status', 'updated_at'])
        return Response({'code': 0, 'message': '启用成功'})


class AccountRolesView(APIView):
    """账户角色分配"""

    @extend_schema(tags=['账户'])
    @require_permission('account:edit')
    def post(self, request, pk):
        account = get_manageable_account(request, pk)
        if account is None:
            return Response({'code': 404, 'message': '账户不存在'}, status=status.HTTP_404_NOT_FOUND)

        role_ids = request.data.get('role_ids', [])
        if not isinstance(role_ids, list):
            return Response({'code': 400, 'message': 'role_ids必须是数组'}, status=status.HTTP_400_BAD_REQUEST)

        AccountRole.objects.filter(account=account).delete()

        for role_id in role_ids:
            try:
                role = Role.objects.get(pk=role_id, status=1)
                AccountRole.objects.create(account=account, role=role)
            except Role.DoesNotExist:
                continue

        return Response({
            'code': 0,
            'message': '角色分配成功',
            'data': AccountDetailSerializer(account).data
        })


class AccountResetPasswordView(APIView):
    """重置密码"""

    @extend_schema(tags=['账户'])
    @require_permission('account:edit')
    def post(self, request, pk):
        account = get_manageable_account(request, pk)
        if account is None:
            return Response({'code': 404, 'message': '账户不存在'}, status=status.HTTP_404_NOT_FOUND)

        new_password = request.data.get('password', '123456')
        account.set_password(new_password)
        account.save()

        return Response({
            'code': 0,
            'message': f'密码已重置为: {new_password}'
        })


class AccountPermanentDeleteView(APIView):
    """物理删除账户（仅超管可用）。"""

    @extend_schema(tags=['账户'])
    def delete(self, request, pk):
        current_account = getattr(request, 'account', None)
        if current_account is None or not getattr(current_account, 'is_superuser', False):
            return Response(
                {'code': 403, 'message': '仅超级管理员可执行物理删除'},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            account = Account.objects.get(pk=pk)
        except Account.DoesNotExist:
            return Response({'code': 404, 'message': '账户不存在'}, status=status.HTTP_404_NOT_FOUND)

        if current_account.id == account.id:
            return Response(
                {'code': 400, 'message': '不能删除当前登录账户'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if account.is_superuser:
            return Response(
                {'code': 400, 'message': '不能删除超级管理员'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        snapshot = {
            'id': account.id,
            'account_name': account.account_name,
            'real_name': account.real_name,
        }

        try:
            account.delete()
        except Exception as exc:
            return Response(
                {'code': 500, 'message': f'删除失败: {exc}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response({'code': 0, 'message': '账户已物理删除', 'data': snapshot})


class AccountExportView(APIView):
    """账户导出"""

    @extend_schema(tags=['账户'])
    def get(self, request):
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        queryset = Account.objects.all()
        # 应用数据可见范围 (超管全部 / 系统管理员本组织 / 特色角色按组织)
        queryset = apply_data_scope(queryset, request, tenant_field_path='tenant_id')

        search = request.query_params.get('search')
        status_value = request.query_params.get('status')
        role = request.query_params.get('role')

        if search:
            queryset = queryset.filter(
                Q(account_name__icontains=search) |
                Q(real_name__icontains=search) |
                Q(mobile__icontains=search) |
                Q(email__icontains=search)
            )
        if status_value is not None:
            queryset = queryset.filter(status=int(status_value))
        if role:
            queryset = queryset.filter(account_roles__role__code=role, account_roles__role__status=1)

        queryset = queryset.distinct().order_by('-created_at')

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '账户列表'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['用户名', '真实姓名', '手机号', '邮箱', '状态', '所属组织', '角色', '创建时间']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        status_map = {1: '启用', 0: '禁用'}

        for row, account in enumerate(queryset[:10000], 2):
            roles = account.get_roles()
            roles_str = ', '.join(roles) if roles else ''

            tenant_name = account.tenant.name if account.tenant else ''

            ws.cell(row=row, column=1, value=account.account_name)
            ws.cell(row=row, column=2, value=account.real_name or '')
            ws.cell(row=row, column=3, value=account.mobile or '')
            ws.cell(row=row, column=4, value=account.email or '')
            ws.cell(row=row, column=5, value=status_map.get(account.status, ''))
            ws.cell(row=row, column=6, value=tenant_name)
            ws.cell(row=row, column=7, value=roles_str)
            ws.cell(row=row, column=8, value=str(account.created_at)[:19] if account.created_at else '')

            for col in range(1, 9):
                ws.cell(row=row, column=col).border = thin_border

        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 25
        ws.column_dimensions['E'].width = 10
        ws.column_dimensions['F'].width = 20
        ws.column_dimensions['G'].width = 25
        ws.column_dimensions['H'].width = 20

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="账户导出.xlsx"'
        return response


class AccountImportView(APIView):
    """账户导入"""

    @extend_schema(tags=['账户'])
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

        account = getattr(request, 'account', None)
        tenant = getattr(request, 'tenant', None)
        if account and hasattr(account, 'tenant') and account.tenant:
            tenant = account.tenant

        # 权限范围 (供 Excel 中"所属组织"列校验)
        scope = get_user_data_scope(request)

        headers = [cell.value for cell in ws[1]]
        required_headers = ['用户名']
        for rh in required_headers:
            if rh not in headers:
                return Response({'code': 400, 'message': f'缺少必填列：{rh}'}, status=status.HTTP_400_BAD_REQUEST)

        account_name_idx = headers.index('用户名')
        real_name_idx = headers.index('真实姓名') if '真实姓名' in headers else -1
        mobile_idx = headers.index('手机号') if '手机号' in headers else -1
        email_idx = headers.index('邮箱') if '邮箱' in headers else -1
        password_idx = headers.index('密码') if '密码' in headers else -1
        status_idx = headers.index('状态') if '状态' in headers else -1
        tenant_name_idx = headers.index('所属组织') if '所属组织' in headers else -1
        roles_idx = headers.index('角色') if '角色' in headers else -1

        status_map = {'启用': 1, '禁用': 0, '1': 1, '0': 0}

        success_count = 0
        error_count = 0
        errors = []

        with transaction.atomic():
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not row[account_name_idx]:
                    continue

                try:
                    account_name = str(row[account_name_idx]).strip()

                    if not account_name:
                        error_count += 1
                        errors.append(f'第{row_num}行：用户名不能为空')
                        continue

                    if Account.objects.filter(account_name=account_name).exists():
                        error_count += 1
                        errors.append(f'第{row_num}行：用户名「{account_name}」已存在')
                        continue

                    real_name = str(row[real_name_idx]).strip() if real_name_idx >= 0 and row[real_name_idx] else ''
                    mobile = str(row[mobile_idx]).strip() if mobile_idx >= 0 and row[mobile_idx] else ''
                    email = str(row[email_idx]).strip() if email_idx >= 0 and row[email_idx] else ''
                    password = str(row[password_idx]).strip() if password_idx >= 0 and row[password_idx] else '123456'
                    status_val = 1
                    if status_idx >= 0 and row[status_idx]:
                        status_str = str(row[status_idx]).strip()
                        status_val = status_map.get(status_str, 1)

                    account_tenant = tenant
                    if tenant_name_idx >= 0 and row[tenant_name_idx]:
                        tenant_name = str(row[tenant_name_idx]).strip()
                        if tenant_name:
                            from v1.models.tenant import Tenant
                            try:
                                account_tenant = Tenant.objects.get(name=tenant_name)
                            except Tenant.DoesNotExist:
                                account_tenant = None

                    # 校验: 非超管只能导入到本组织
                    if scope['scope'] == 'tenant':
                        if account_tenant is None or account_tenant.id != scope.get('tenant_id'):
                            error_count += 1
                            errors.append(
                                f'第{row_num}行：非超管账号只能将账户导入到「{tenant.name if tenant else "本组织"}」'
                            )
                            continue
                    elif scope['scope'] == 'none':
                        error_count += 1
                        errors.append(f'第{row_num}行：无操作权限')
                        continue

                    new_account = Account.objects.create(
                        account_name=account_name,
                        real_name=real_name,
                        mobile=mobile,
                        email=email,
                        status=status_val,
                        tenant=account_tenant,
                    )
                    new_account.set_password(password)

                    if roles_idx >= 0 and row[roles_idx]:
                        role_names = str(row[roles_idx]).strip()
                        if role_names:
                            role_list = [r.strip() for r in role_names.split(',') if r.strip()]
                            for role_name in role_list:
                                try:
                                    role = Role.objects.get(name=role_name, status=1)
                                    AccountRole.objects.create(account=new_account, role=role)
                                except Role.DoesNotExist:
                                    continue

                    new_account.save()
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


class AccountImportTemplateView(APIView):
    """账户导入模板下载"""

    @extend_schema(tags=['账户'])
    def get(self, request):
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '账户导入模板'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['用户名', '真实姓名', '手机号', '邮箱', '密码', '状态', '所属组织', '角色']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        examples = [
            ['zhangsan', '张三', '13800138001', 'zhangsan@example.com', '123456', '启用', '', '普通用户'],
            ['lisi', '李四', '13800138002', 'lisi@example.com', '123456', '启用', '', '管理员'],
            ['wangwu', '王五', '13800138003', 'wangwu@example.com', '123456', '启用', '', '调度员'],
        ]

        for row_num, example in enumerate(examples, 2):
            for col, value in enumerate(example, 1):
                ws.cell(row=row_num, column=col, value=value)
                ws.cell(row=row_num, column=col).border = thin_border

        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 25
        ws.column_dimensions['E'].width = 12
        ws.column_dimensions['F'].width = 10
        ws.column_dimensions['G'].width = 20
        ws.column_dimensions['H'].width = 25

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="账户导入模板.xlsx"'
        return response
