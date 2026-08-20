# -*- coding: utf-8 -*-
"""
角色权限管理 API
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from drf_spectacular.utils import extend_schema
from v1.models.account import Role, Permission, RolePermission


class RoleListView(APIView):
    """角色列表"""

    @extend_schema(tags=['角色'])
    def get(self, request):
        queryset = Role.objects.all()
        search = request.query_params.get('search')
        status_value = request.query_params.get('status')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
        if status_value is not None:
            queryset = queryset.filter(status=int(status_value))

        queryset = queryset.order_by('sort_order', 'id')

        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 50))
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        roles = queryset[start:end]

        data = []
        for role in roles:
            role_data = {
                'id': role.id,
                'name': role.name,
                'code': role.code,
                'description': role.description,
                'status': role.status,
                'sort_order': role.sort_order,
                'created_at': role.created_at,
            }
            role_data['permission_count'] = role.role_permissions.filter(permission__status=1).count()
            role_data['account_count'] = role.role_accounts.count()
            data.append(role_data)

        return Response({
            'code': 0,
            'message': 'success',
            'data': data,
            'count': total
        })


class RoleCreateView(APIView):
    """创建角色"""

    @extend_schema(tags=['角色'])
    def post(self, request):
        name = request.data.get('name')
        code = request.data.get('code')

        if not name or not code:
            return Response({'code': 400, 'message': '名称和代码不能为空'}, status=status.HTTP_400_BAD_REQUEST)

        if Role.objects.filter(code=code).exists():
            return Response({'code': 400, 'message': '角色代码已存在'}, status=status.HTTP_400_BAD_REQUEST)

        role = Role.objects.create(
            name=name,
            code=code,
            description=request.data.get('description', ''),
            status=request.data.get('status', 1),
            sort_order=request.data.get('sort_order', 0)
        )

        return Response({
            'code': 0,
            'message': '创建成功',
            'data': {'id': role.id, 'name': role.name, 'code': role.code}
        }, status=status.HTTP_201_CREATED)


class RoleDetailView(APIView):
    """角色详情/编辑/删除"""

    @extend_schema(tags=['角色'])
    def get(self, request, pk):
        try:
            role = Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return Response({'code': 404, 'message': '角色不存在'}, status=status.HTTP_404_NOT_FOUND)

        data = {
            'id': role.id,
            'name': role.name,
            'code': role.code,
            'description': role.description,
            'status': role.status,
            'sort_order': role.sort_order,
            'created_at': role.created_at,
            'updated_at': role.updated_at,
        }
        data['permissions'] = list(
            role.role_permissions.filter(permission__status=1)
            .values_list('permission_id', flat=True)
        )
        data['account_count'] = role.role_accounts.count()

        return Response({'code': 0, 'data': data})

    @extend_schema(tags=['角色'])
    def put(self, request, pk):
        try:
            role = Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return Response({'code': 404, 'message': '角色不存在'}, status=status.HTTP_404_NOT_FOUND)

        name = request.data.get('name')
        code = request.data.get('code')

        if code and code != role.code and Role.objects.filter(code=code).exclude(pk=pk).exists():
            return Response({'code': 400, 'message': '角色代码已存在'}, status=status.HTTP_400_BAD_REQUEST)

        if name:
            role.name = name
        if code:
            role.code = code
        role.description = request.data.get('description', role.description)
        role.status = request.data.get('status', role.status)
        role.sort_order = request.data.get('sort_order', role.sort_order)
        role.save()

        return Response({
            'code': 0,
            'message': '更新成功',
            'data': {'id': role.id, 'name': role.name, 'code': role.code}
        })

    @extend_schema(tags=['角色'])
    def delete(self, request, pk):
        try:
            role = Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return Response({'code': 404, 'message': '角色不存在'}, status=status.HTTP_404_NOT_FOUND)

        if role.role_accounts.exists():
            return Response({'code': 400, 'message': '该角色已有用户关联，无法删除'}, status=status.HTTP_400_BAD_REQUEST)

        role.delete()
        return Response({'code': 0, 'message': '删除成功'})


class RolePermissionsView(APIView):
    """角色权限分配"""

    @extend_schema(tags=['角色'])
    def post(self, request, pk):
        try:
            role = Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return Response({'code': 404, 'message': '角色不存在'}, status=status.HTTP_404_NOT_FOUND)

        permission_ids = request.data.get('permission_ids', [])
        if not isinstance(permission_ids, list):
            return Response({'code': 400, 'message': 'permission_ids必须是数组'}, status=status.HTTP_400_BAD_REQUEST)

        # 清除旧权限
        RolePermission.objects.filter(role=role).delete()

        # 分配新权限
        for perm_id in permission_ids:
            try:
                perm = Permission.objects.get(pk=perm_id, status=1)
                RolePermission.objects.create(role=role, permission=perm)
            except Permission.DoesNotExist:
                continue

        return Response({
            'code': 0,
            'message': '权限分配成功',
            'data': {
                'id': role.id,
                'permissions': permission_ids
            }
        })


class PermissionTreeView(APIView):
    """权限树"""

    @extend_schema(tags=['角色'])
    def get(self, request):
        # 按模块分组构建树
        permissions = Permission.objects.filter(status=1).order_by('module', 'sort_order', 'id')

        module_map = {'系统管理': 'sys', '资产管理': 'asset', '数据分析': 'dashboard'}

        permissions_tree = []
        for perm in permissions:
            module_id = module_map.get(perm.module, perm.module)
            permissions_tree.append({
                'id': perm.id,
                'name': perm.name,
                'codename': perm.codename,
                'module': perm.module,
                'module_id': module_id,
                'description': perm.description,
                'parent_id': perm.parent_id,
            })

        return Response({
            'code': 0,
            'data': permissions_tree
        })


# ============ 权限管理 API ============

class PermissionListView(APIView):
    """权限列表/创建"""

    @extend_schema(tags=['角色'])
    def get(self, request):
        queryset = Permission.objects.all()
        search = request.query_params.get('search')
        module = request.query_params.get('module')
        status_value = request.query_params.get('status')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(codename__icontains=search)
            )
        if module:
            queryset = queryset.filter(module=module)
        if status_value is not None:
            queryset = queryset.filter(status=int(status_value))

        queryset = queryset.order_by('module', 'sort_order', 'id')

        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 100))
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        perms = queryset[start:end]

        data = [{
            'id': p.id,
            'name': p.name,
            'codename': p.codename,
            'module': p.module,
            'description': p.description,
            'parent_id': p.parent_id,
            'sort_order': p.sort_order,
            'status': p.status,
            'created_at': p.created_at,
            'used_by_roles': p.permission_roles.count(),
        } for p in perms]

        return Response({
            'code': 0,
            'message': 'success',
            'data': data,
            'count': total
        })

    @extend_schema(tags=['角色'])
    def post(self, request):
        name = request.data.get('name')
        codename = request.data.get('codename')

        if not name or not codename:
            return Response({'code': 400, 'message': '名称和标识不能为空'}, status=status.HTTP_400_BAD_REQUEST)

        if Permission.objects.filter(codename=codename).exists():
            return Response({'code': 400, 'message': '权限标识已存在'}, status=status.HTTP_400_BAD_REQUEST)

        perm = Permission.objects.create(
            name=name,
            codename=codename,
            module=request.data.get('module', '系统管理'),
            description=request.data.get('description', ''),
            sort_order=request.data.get('sort_order', 0),
            status=request.data.get('status', 1),
        )

        return Response({
            'code': 0,
            'message': '创建成功',
            'data': {
                'id': perm.id,
                'name': perm.name,
                'codename': perm.codename,
                'module': perm.module,
            }
        }, status=status.HTTP_201_CREATED)


class PermissionDetailView(APIView):
    """权限详情/编辑/删除"""

    @extend_schema(tags=['角色'])
    def get(self, request, pk):
        try:
            perm = Permission.objects.get(pk=pk)
        except Permission.DoesNotExist:
            return Response({'code': 404, 'message': '权限不存在'}, status=status.HTTP_404_NOT_FOUND)

        return Response({
            'code': 0,
            'data': {
                'id': perm.id,
                'name': perm.name,
                'codename': perm.codename,
                'module': perm.module,
                'description': perm.description,
                'parent_id': perm.parent_id,
                'sort_order': perm.sort_order,
                'status': perm.status,
                'created_at': perm.created_at,
                'used_by_roles': perm.permission_roles.count(),
            }
        })

    @extend_schema(tags=['角色'])
    def put(self, request, pk):
        try:
            perm = Permission.objects.get(pk=pk)
        except Permission.DoesNotExist:
            return Response({'code': 404, 'message': '权限不存在'}, status=status.HTTP_404_NOT_FOUND)

        codename = request.data.get('codename')
        if codename and codename != perm.codename:
            if Permission.objects.filter(codename=codename).exclude(pk=pk).exists():
                return Response({'code': 400, 'message': '权限标识已存在'}, status=status.HTTP_400_BAD_REQUEST)
            perm.codename = codename

        if request.data.get('name'):
            perm.name = request.data['name']
        if 'module' in request.data:
            perm.module = request.data['module']
        perm.description = request.data.get('description', perm.description)
        perm.sort_order = request.data.get('sort_order', perm.sort_order)
        perm.status = request.data.get('status', perm.status)
        perm.save()

        return Response({
            'code': 0,
            'message': '更新成功',
            'data': {
                'id': perm.id,
                'name': perm.name,
                'codename': perm.codename,
            }
        })

    @extend_schema(tags=['角色'])
    def delete(self, request, pk):
        try:
            perm = Permission.objects.get(pk=pk)
        except Permission.DoesNotExist:
            return Response({'code': 404, 'message': '权限不存在'}, status=status.HTTP_404_NOT_FOUND)

        # 检查是否被角色使用
        if perm.permission_roles.exists():
            return Response({
                'code': 400,
                'message': f'该权限已被 {perm.permission_roles.count()} 个角色使用，请先移除'
            }, status=status.HTTP_400_BAD_REQUEST)

        perm.delete()
        return Response({'code': 0, 'message': '删除成功'})


class PermissionModulesView(APIView):
    """获取权限模块列表"""

    @extend_schema(tags=['角色'])
    def get(self, request):
        modules = Permission.objects.filter(status=1, module__isnull=False).exclude(
            module=''
        ).values_list('module', flat=True).distinct().order_by('module')
        return Response({
            'code': 0,
            'data': [{'id': m, 'name': m} for m in modules]
        })


class RoleExportView(APIView):
    """角色导出"""

    @extend_schema(tags=['角色'])
    def get(self, request):
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        queryset = Role.objects.all()

        # 支持筛选
        search = request.query_params.get('search')
        status_value = request.query_params.get('status')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
        if status_value is not None:
            queryset = queryset.filter(status=int(status_value))

        queryset = queryset.order_by('sort_order', 'id')

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '角色列表'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['角色名称', '角色代码', '描述', '状态', '排序', '权限数量', '用户数量', '创建时间']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        status_map = {1: '启用', 0: '禁用'}

        for row, role in enumerate(queryset[:10000], 2):
            # 获取权限列表
            perms = role.role_permissions.filter(permission__status=1)
            perm_names = ', '.join([p.permission.name for p in perms])

            ws.cell(row=row, column=1, value=role.name)
            ws.cell(row=row, column=2, value=role.code)
            ws.cell(row=row, column=3, value=role.description or '')
            ws.cell(row=row, column=4, value=status_map.get(role.status, ''))
            ws.cell(row=row, column=5, value=role.sort_order or 0)
            ws.cell(row=row, column=6, value=perms.count())
            ws.cell(row=row, column=7, value=role.role_accounts.count())
            ws.cell(row=row, column=8, value=str(role.created_at)[:19] if role.created_at else '')
            ws.cell(row=row, column=9, value=perm_names)  # 额外列：权限列表

            for col in range(1, 10):
                ws.cell(row=row, column=col).border = thin_border

        # 调整列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 25
        ws.column_dimensions['D'].width = 10
        ws.column_dimensions['E'].width = 10
        ws.column_dimensions['F'].width = 12
        ws.column_dimensions['G'].width = 12
        ws.column_dimensions['H'].width = 20
        ws.column_dimensions['I'].width = 40

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="角色导出.xlsx"'
        return response


class RoleImportView(APIView):
    """角色导入"""

    @extend_schema(tags=['角色'])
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
        required_headers = ['角色名称', '角色代码']
        for rh in required_headers:
            if rh not in headers:
                return Response({'code': 400, 'message': f'缺少必填列：{rh}'}, status=status.HTTP_400_BAD_REQUEST)

        name_idx = headers.index('角色名称')
        code_idx = headers.index('角色代码')
        desc_idx = headers.index('描述') if '描述' in headers else -1
        status_idx = headers.index('状态') if '状态' in headers else -1
        sort_idx = headers.index('排序') if '排序' in headers else -1

        status_map = {'启用': 1, '禁用': 0, '1': 1, '0': 0}

        success_count = 0
        error_count = 0
        errors = []

        with transaction.atomic():
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not row[name_idx] or not row[code_idx]:
                    continue

                try:
                    name = str(row[name_idx]).strip()
                    code = str(row[code_idx]).strip()

                    if not name or not code:
                        error_count += 1
                        errors.append(f'第{row_num}行：角色名称和代码不能为空')
                        continue

                    # 检查代码是否已存在
                    if Role.objects.filter(code=code).exists():
                        error_count += 1
                        errors.append(f'第{row_num}行：角色代码「{code}」已存在')
                        continue

                    description = str(row[desc_idx]).strip() if desc_idx >= 0 and row[desc_idx] else ''
                    status_val = 1
                    if status_idx >= 0 and row[status_idx]:
                        status_str = str(row[status_idx]).strip()
                        status_val = status_map.get(status_str, 1)
                    sort_order = 0
                    if sort_idx >= 0 and row[sort_idx]:
                        try:
                            sort_order = int(row[sort_idx])
                        except (ValueError, TypeError):
                            pass

                    role = Role.objects.create(
                        name=name,
                        code=code,
                        description=description,
                        status=status_val,
                        sort_order=sort_order,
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


class PermissionExportView(APIView):
    """权限导出"""

    @extend_schema(tags=['角色'])
    def get(self, request):
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        queryset = Permission.objects.all().order_by('module', 'sort_order', 'id')

        # 支持筛选
        search = request.query_params.get('search')
        module = request.query_params.get('module')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(codename__icontains=search)
            )
        if module:
            queryset = queryset.filter(module=module)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '权限列表'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['权限名称', '权限标识', '所属模块', '描述', '排序', '被角色使用数', '状态', '创建时间']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        status_map = {1: '启用', 0: '禁用'}

        for row, perm in enumerate(queryset[:10000], 2):
            ws.cell(row=row, column=1, value=perm.name)
            ws.cell(row=row, column=2, value=perm.codename)
            ws.cell(row=row, column=3, value=perm.module or '')
            ws.cell(row=row, column=4, value=perm.description or '')
            ws.cell(row=row, column=5, value=perm.sort_order or 0)
            ws.cell(row=row, column=6, value=perm.permission_roles.count())
            ws.cell(row=row, column=7, value=status_map.get(perm.status, ''))
            ws.cell(row=row, column=8, value=str(perm.created_at)[:19] if perm.created_at else '')

            for col in range(1, 9):
                ws.cell(row=row, column=col).border = thin_border

        # 调整列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 25
        ws.column_dimensions['E'].width = 10
        ws.column_dimensions['F'].width = 15
        ws.column_dimensions['G'].width = 10
        ws.column_dimensions['H'].width = 20

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="权限导出.xlsx"'
        return response


class PermissionImportView(APIView):
    """权限导入"""

    @extend_schema(tags=['角色'])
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
        required_headers = ['权限名称', '权限标识']
        for rh in required_headers:
            if rh not in headers:
                return Response({'code': 400, 'message': f'缺少必填列：{rh}'}, status=status.HTTP_400_BAD_REQUEST)

        name_idx = headers.index('权限名称')
        codename_idx = headers.index('权限标识')
        module_idx = headers.index('所属模块') if '所属模块' in headers else -1
        desc_idx = headers.index('描述') if '描述' in headers else -1
        sort_idx = headers.index('排序') if '排序' in headers else -1
        status_idx = headers.index('状态') if '状态' in headers else -1

        status_map = {'启用': 1, '禁用': 0, '1': 1, '0': 0}

        success_count = 0
        error_count = 0
        errors = []

        with transaction.atomic():
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not row[name_idx] or not row[codename_idx]:
                    continue

                try:
                    name = str(row[name_idx]).strip() if row[name_idx] else ''
                    codename = str(row[codename_idx]).strip() if row[codename_idx] else ''

                    if not name or not codename:
                        error_count += 1
                        errors.append(f'第{row_num}行：权限名称和标识不能为空')
                        continue

                    # 检查标识是否已存在
                    if Permission.objects.filter(codename=codename).exists():
                        error_count += 1
                        errors.append(f'第{row_num}行：权限标识「{codename}」已存在')
                        continue

                    module = str(row[module_idx]).strip() if module_idx >= 0 and row[module_idx] else '系统管理'
                    description = str(row[desc_idx]).strip() if desc_idx >= 0 and row[desc_idx] else ''
                    sort_order = 0
                    if sort_idx >= 0 and row[sort_idx]:
                        try:
                            sort_order = int(row[sort_idx])
                        except (ValueError, TypeError):
                            pass
                    status_val = 1
                    if status_idx >= 0 and row[status_idx]:
                        status_str = str(row[status_idx]).strip()
                        status_val = status_map.get(status_str, 1)

                    Permission.objects.create(
                        name=name,
                        codename=codename,
                        module=module,
                        description=description,
                        sort_order=sort_order,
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


class PermissionImportTemplateView(APIView):
    """权限导入模板下载"""

    @extend_schema(tags=['角色'])
    def get(self, request):
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '权限导入模板'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['权限名称', '权限标识', '所属模块', '描述', '排序', '状态']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        examples = [
            ['查看资产', 'asset:view', '资产管理', '查看资产列表', 10, '启用'],
            ['创建资产', 'asset:create', '资产管理', '创建新资产', 20, '启用'],
            ['编辑资产', 'asset:edit', '资产管理', '编辑资产信息', 30, '启用'],
        ]

        for row_num, example in enumerate(examples, 2):
            for col, value in enumerate(example, 1):
                ws.cell(row=row_num, column=col, value=value)
                ws.cell(row=row_num, column=col).border = thin_border

        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 25
        ws.column_dimensions['E'].width = 10
        ws.column_dimensions['F'].width = 10

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="权限导入模板.xlsx"'
        return response


class RoleImportTemplateView(APIView):
    """角色导入模板下载"""

    @extend_schema(tags=['角色'])
    def get(self, request):
        import io
        import openpyxl
        from django.http import HttpResponse
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '角色导入模板'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='0052D9', end_color='0052D9', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        headers = ['角色名称', '角色代码', '描述', '状态', '排序']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        examples = [
            ['普通账户', 'account', '普通账户角色', '启用', 10],
            ['管理员', 'admin', '管理员角色', '启用', 20],
            ['调度员', 'dispatcher', '工单调度员', '启用', 30],
        ]

        for row_num, example in enumerate(examples, 2):
            for col, value in enumerate(example, 1):
                ws.cell(row=row_num, column=col, value=value)
                ws.cell(row=row_num, column=col).border = thin_border

        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 25
        ws.column_dimensions['D'].width = 10
        ws.column_dimensions['E'].width = 10

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="角色导入模板.xlsx"'
        return response


class RoleImportView(APIView):
    """角色导入"""

    @extend_schema(tags=['角色'])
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
        required_headers = ['角色名称', '角色代码']
        for rh in required_headers:
            if rh not in headers:
                return Response({'code': 400, 'message': f'缺少必填列：{rh}'}, status=status.HTTP_400_BAD_REQUEST)

        name_idx = headers.index('角色名称')
        code_idx = headers.index('角色代码')
        desc_idx = headers.index('描述') if '描述' in headers else -1
        status_idx = headers.index('状态') if '状态' in headers else -1
        sort_idx = headers.index('排序') if '排序' in headers else -1

        status_map = {'启用': 1, '禁用': 0, 'active': 1, 'inactive': 0}
        success_count = 0
        error_count = 0
        errors = []

        with transaction.atomic():
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                try:
                    name = str(row[name_idx]).strip() if row[name_idx] else ''
                    code = str(row[code_idx]).strip() if row[code_idx] else ''

                    if not name or not code:
                        continue

                    if Role.objects.filter(code=code).exists():
                        error_count += 1
                        errors.append(f'第{row_num}行：角色代码「{code}」已存在')
                        continue

                    description = ''
                    if desc_idx >= 0 and row[desc_idx]:
                        description = str(row[desc_idx]).strip()

                    status_val = 1
                    if status_idx >= 0 and row[status_idx]:
                        status_str = str(row[status_idx]).strip()
                        status_val = status_map.get(status_str, 1)

                    sort_order = 0
                    if sort_idx >= 0 and row[sort_idx]:
                        try:
                            sort_order = int(row[sort_idx])
                        except (ValueError, TypeError):
                            pass

                    Role.objects.create(
                        name=name,
                        code=code,
                        description=description,
                        status=status_val,
                        sort_order=sort_order
                    )
                    success_count += 1

                except Exception as e:
                    error_count += 1
                    errors.append(f'第{row_num}行：{str(e)}')

        return Response({
            'code': 0,
            'message': f'导入完成：成功 {success_count} 条，失败 {error_count} 条',
            'success_count': success_count,
            'error_count': error_count,
            'errors': errors[:20]
        })


class PermissionImportView(APIView):
    """权限导入"""

    @extend_schema(tags=['角色'])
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
        required_headers = ['权限名称', '权限标识']
        for rh in required_headers:
            if rh not in headers:
                return Response({'code': 400, 'message': f'缺少必填列：{rh}'}, status=status.HTTP_400_BAD_REQUEST)

        name_idx = headers.index('权限名称')
        code_idx = headers.index('权限标识')
        module_idx = headers.index('所属模块') if '所属模块' in headers else -1
        desc_idx = headers.index('描述') if '描述' in headers else -1
        sort_idx = headers.index('排序') if '排序' in headers else -1
        status_idx = headers.index('状态') if '状态' in headers else -1

        status_map = {'启用': 1, '禁用': 0, 'active': 1, 'inactive': 0}
        success_count = 0
        error_count = 0
        errors = []

        with transaction.atomic():
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                try:
                    name = str(row[name_idx]).strip() if row[name_idx] else ''
                    code = str(row[code_idx]).strip() if row[code_idx] else ''

                    if not name or not code:
                        continue

                    if Permission.objects.filter(code=code).exists():
                        error_count += 1
                        errors.append(f'第{row_num}行：权限标识「{code}」已存在')
                        continue

                    description = ''
                    if desc_idx >= 0 and row[desc_idx]:
                        description = str(row[desc_idx]).strip()

                    module = ''
                    if module_idx >= 0 and row[module_idx]:
                        module = str(row[module_idx]).strip()

                    status_val = 1
                    if status_idx >= 0 and row[status_idx]:
                        status_str = str(row[status_idx]).strip()
                        status_val = status_map.get(status_str, 1)

                    sort_order = 0
                    if sort_idx >= 0 and row[sort_idx]:
                        try:
                            sort_order = int(row[sort_idx])
                        except (ValueError, TypeError):
                            pass

                    Permission.objects.create(
                        name=name,
                        code=code,
                        module=module,
                        description=description,
                        status=status_val,
                        sort_order=sort_order
                    )
                    success_count += 1

                except Exception as e:
                    error_count += 1
                    errors.append(f'第{row_num}行：{str(e)}')

        return Response({
            'code': 0,
            'message': f'导入完成：成功 {success_count} 条，失败 {error_count} 条',
            'success_count': success_count,
            'error_count': error_count,
            'errors': errors[:20]
        })
