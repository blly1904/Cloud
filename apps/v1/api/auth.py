# -*- coding: utf-8 -*-
"""
认证 API：登录、登出、获取当前用户、修改密码
"""
import requests
from datetime import datetime
from django.utils import timezone
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema
from v1.models.account import Account
from v1.models.system import OperationLog
from v1.serializers.auth import LoginSerializer, ChangePasswordSerializer
from v1.serializers.account import AccountSerializer


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def verify_auth_token_with_dcops(auth_token, user_id):
    """通过调用 dcops /relay/currentColl 接口验证 authToken 是否有效

    Returns:
        tuple: (success: bool, name: str or None, error: str or None)

    dcops 接口响应规则（始终返回 HTTP 200）：
    - 成功（errcode=0）：返回用户信息（name, department, isleader, position, exTime）
    - Return=401：authToken 无效或过期
    - Return=500：authToken 有效但 userId 不存在
    """
    if not auth_token or not user_id:
        return False, None, 'authToken 或 userId 不能为空'

    dcops_verify_url = 'https://dcops.fre.tencent-cloud.com/relay/currentColl'

    try:
        resp = requests.get(
            dcops_verify_url,
            headers={'authToken': auth_token},
            params={'userId': user_id},
            timeout=5,
        )
        data = resp.json()

        # 成功响应：errcode=0 且有 name 字段
        if data.get('errcode') == 0 and data.get('name'):
            return True, data.get('name'), None

        # 失败响应：有 Return 字段
        ret = data.get('Return')
        if ret == 401:
            return False, None, 'authToken 无效或已过期'
        else:
            return False, None, f"dcops 验证失败: Return={ret}, Details={data.get('Details', data.get('errmsg', ''))}"
    except requests.exceptions.RequestException as e:
        return False, None, f'无法连接 dcops 验证服务: {e}'
    except Exception as e:
        return False, None, f'dcops 验证异常: {e}'


class LoginView(APIView):
    """用户登录"""
    permission_classes = [AllowAny]

    @extend_schema(tags=['认证'])
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'code': 400, 'message': '参数错误', 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        account_name = serializer.validated_data['account_name']
        account = (
            Account.objects.filter(account_name=account_name).first()
            or Account.objects.filter(email=account_name).first()
            or Account.objects.filter(mobile=account_name).first()
            or Account.objects.filter(wx_work_id=account_name).first()
        )
        if not account:
            return Response({'code': 401, 'message': '用户名或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)

        password = serializer.validated_data['password']
        if account.status != 1:
            return Response({'code': 403, 'message': '账号已被禁用'}, status=status.HTTP_403_FORBIDDEN)

        if not account.check_password(password):
            return Response({'code': 401, 'message': '用户名或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)

        account.last_login_at = timezone.now()
        account.last_login_ip = get_client_ip(request)
        account.save(update_fields=['last_login_at', 'last_login_ip'])

        token = f"sys_account_{account.id}_{int(datetime.now().timestamp())}"

        OperationLog.objects.create(
            account_id=account.id,
            account_name=account.account_name,
            user_type='admin',
            module='认证',
            operation='login',
            request_ip=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            result='success'
        )

        # 构建可访问的组织列表
        accessible_tenants = []
        if account.is_superuser:
            # 超级管理员：默认可访问所有组织，从 Tenant 表取全量
            from v1.models.tenant import Tenant
            for t in Tenant.objects.all():
                is_admin = t.id in [m.tenant_id for m in account.get_tenant_memberships()]
                accessible_tenants.append({
                    'id': t.id,
                    'name': t.name,
                    'code': t.code,
                    'is_tenant_admin': is_admin,
                })
        else:
            # 普通账户：从 membership 取
            for m in account.get_tenant_memberships():
                accessible_tenants.append({
                    'id': m.tenant.id,
                    'name': m.tenant.name,
                    'code': m.tenant.code,
                    'is_tenant_admin': m.is_tenant_admin,
                })

        # 当前组织：优先用 Account.tenant，回退到列表第一个
        current_tenant_data = None
        if account.tenant:
            current_tenant_data = {
                'id': account.tenant.id,
                'name': account.tenant.name,
                'code': account.tenant.code,
            }
        elif accessible_tenants:
            current_tenant_data = {
                'id': accessible_tenants[0]['id'],
                'name': accessible_tenants[0]['name'],
                'code': accessible_tenants[0]['code'],
            }

        return Response({
            'code': 0,
            'message': '登录成功',
            'data': {
                'token': token,
                'account': {
                    'id': account.id,
                    'account_name': account.account_name,
                    'real_name': account.real_name,
                    'email': account.email,
                    'mobile': account.mobile,
                    'is_superuser': account.is_superuser,
                    'roles': account.get_roles(),
                    'role_codes': account.get_role_codes(),
                    'permissions': account.get_permissions(),
                    'password_changed': account.password_changed_at is not None,
                    'current_tenant': current_tenant_data,
                    'tenants': accessible_tenants,
                }
            }
        })


class LogoutView(APIView):
    """账户登出"""
    permission_classes = [AllowAny]

    @extend_schema(tags=['认证'])
    def post(self, request):
        account = getattr(request, 'account', None)
        if account and hasattr(account, 'account_name'):
            OperationLog.objects.create(
                account_id=account.id,
                account_name=account.account_name,
                user_type='admin',
                module='认证',
                operation='logout',
                request_ip=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                result='success'
            )
        return Response({'code': 0, 'message': '登出成功'})


class MeView(APIView):
    """获取当前账户信息"""

    @extend_schema(tags=['认证'])
    def get(self, request):
        account = getattr(request, 'account', None)
        if not account or not hasattr(account, 'account_name'):
            return Response({'code': 401, 'message': '未登录'}, status=status.HTTP_401_UNAUTHORIZED)

        # 构建可访问的组织列表
        accessible_tenants = []
        if account.is_superuser:
            from v1.models.tenant import Tenant
            for t in Tenant.objects.all():
                is_admin = t.id in [m.tenant_id for m in account.get_tenant_memberships()]
                accessible_tenants.append({
                    'id': t.id,
                    'name': t.name,
                    'code': t.code,
                    'is_tenant_admin': is_admin,
                })
        else:
            for m in account.get_tenant_memberships():
                accessible_tenants.append({
                    'id': m.tenant.id,
                    'name': m.tenant.name,
                    'code': m.tenant.code,
                    'is_tenant_admin': m.is_tenant_admin,
                })

        current_tenant_data = None
        if account.tenant:
            current_tenant_data = {
                'id': account.tenant.id,
                'name': account.tenant.name,
                'code': account.tenant.code,
            }
        elif accessible_tenants:
            current_tenant_data = {
                'id': accessible_tenants[0]['id'],
                'name': accessible_tenants[0]['name'],
                'code': accessible_tenants[0]['code'],
            }

        data = {
            'id': account.id,
            'account_name': account.account_name,
            'real_name': account.real_name,
            'email': account.email,
            'mobile': account.mobile,
            'avatar': account.avatar,
            'is_superuser': account.is_superuser,
            'roles': account.get_roles(),
            'role_codes': account.get_role_codes(),
            'permissions': account.get_permissions(),
            'password_changed': account.password_changed_at is not None,
            'current_tenant': current_tenant_data,
            'tenants': accessible_tenants,
        }
        return Response({'code': 0, 'data': data})


class ChangePasswordView(APIView):
    """修改密码"""

    @extend_schema(tags=['认证'])
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'code': 400, 'message': '参数错误', 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        account = getattr(request, 'account', None)
        if not account or not hasattr(account, 'account_name'):
            return Response({'code': 401, 'message': '未登录'}, status=status.HTTP_401_UNAUTHORIZED)

        old_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']

        if not account.check_password(old_password):
            return Response({'code': 400, 'message': '原密码错误'}, status=status.HTTP_400_BAD_REQUEST)

        account.set_password(new_password)
        account.password_changed_at = timezone.now()
        account.save()

        return Response({'code': 0, 'message': '密码修改成功'})


class SSOLoginView(APIView):
    """腾讯 SSO 登录 - 通过 dcops AuthToken 自动登录

    安全机制：
    1. 客户端从 dcops 拿到 AuthToken（JWT）和 userId（企微 userid 或手机号）
    2. Cloud 后端调用 dcops /relay/currentColl 验证 AuthToken
    3. 验证通过后用 dcops 返回的 name 查找 Cloud 账号
    4. 找到 → 自动登录，找不到 → 401

    URL: GET /api/v1/auth/sso/{identifier}
        - identifier: mobile 或 userId
    Header: AuthToken (从 dcops localStorage 拿到的 JWT)
    Query: userId (企微 userid，可选)
    """
    permission_classes = [AllowAny]

    @extend_schema(tags=['认证'])
    def get(self, request, identifier):
        if not identifier:
            return Response({'code': 400, 'message': '登录标识不能为空'}, status=status.HTTP_400_BAD_REQUEST)

        # 1. 从 Header 取 AuthToken
        auth_token = (
            request.META.get('HTTP_AUTHTOKEN')
            or request.META.get('HTTP_AUTH_TOKEN')
            or request.query_params.get('authToken', '')
        )

        # 2. 从 query 取 userId（如果 URL 里是 mobile，这里需要 userId 去 dcops 验证）
        dcops_user_id = request.query_params.get('userId', '')

        # 3. 如果没有 AuthToken，拒绝登录
        #    安全机制：必须通过 dcops 验证才能登录
        if not auth_token:
            return Response({
                'code': 401,
                'message': '本系统仅支持 SSO 单点登录访问，请联系系统管理员获取登录地址后重新登录'
            }, status=status.HTTP_401_UNAUTHORIZED)

        # 4. 用 AuthToken 调 dcops 验证
        if not dcops_user_id:
            # 没有 userId 无法验证 dcops
            return Response({
                'code': 400,
                'message': 'SSO 登录需要 userId 参数（用于 dcops 验证）'
            }, status=status.HTTP_400_BAD_REQUEST)

        success, dcops_name, error = verify_auth_token_with_dcops(auth_token, dcops_user_id)
        if not success:
            return Response({
                'code': 401,
                'message': f'dcops 验证失败: {error}'
            }, status=status.HTTP_401_UNAUTHORIZED)

        # 5. authToken 有效，找 Cloud 账号
        #    匹配优先级：identifier（手机号/userid）> dcops_name（姓名）
        account = (
            Account.objects.filter(mobile=identifier).first()
            or Account.objects.filter(wx_work_id=identifier).first()
            or Account.objects.filter(account_name=identifier).first()
        )

        # 如果用 identifier 没找到，尝试用 dcops 返回的姓名匹配
        if not account and dcops_name:
            account = Account.objects.filter(real_name=dcops_name).first()

        if not account:
            return Response({
                'code': 401,
                'message': f'Cloud 中未找到 dcops 用户 {dcops_name}（{identifier}）对应的账号，请联系管理员开通'
            }, status=status.HTTP_401_UNAUTHORIZED)

        if account.status != 1:
            return Response({'code': 403, 'message': '账号已被禁用'}, status=status.HTTP_403_FORBIDDEN)

        # 6. 自动登录成功
        account.last_login_at = timezone.now()
        account.last_login_ip = get_client_ip(request)
        account.save(update_fields=['last_login_at', 'last_login_ip'])

        token = f"sys_account_{account.id}_{int(datetime.now().timestamp())}"

        OperationLog.objects.create(
            account_id=account.id,
            account_name=account.account_name,
            user_type='admin',
            module='认证',
            operation='sso_login',
            request_ip=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            result='success'
        )

        return Response({
            'code': 0,
            'message': 'SSO 登录成功',
            'data': {
                'token': token,
                'account': {
                    'id': account.id,
                    'account_name': account.account_name,
                    'real_name': account.real_name,
                    'email': account.email,
                    'mobile': account.mobile,
                    'is_superuser': account.is_superuser,
                    'roles': account.get_roles(),
                    'role_codes': account.get_role_codes(),
                    'permissions': account.get_permissions(),
                    'password_changed': account.password_changed_at is not None,
                    'current_tenant': {
                        'id': account.tenant.id,
                        'name': account.tenant.name,
                        'code': account.tenant.code,
                    } if account.tenant else None,
                    'tenants': [
                        {'id': m.tenant.id, 'name': m.tenant.name, 'code': m.tenant.code, 'is_tenant_admin': m.is_tenant_admin}
                        for m in account.get_tenant_memberships()
                    ] if not account.is_superuser else [
                        {'id': m.tenant.id, 'name': m.tenant.name, 'code': m.tenant.code, 'is_tenant_admin': m.is_tenant_admin}
                        for m in account.get_tenant_memberships()
                    ],
                },
                'sso_info': {
                    'dcops_name': dcops_name,
                    'dcops_user_id': dcops_user_id,
                }
            }
        })

    def _legacy_login(self, identifier, request):
        """保留旧实现以便代码审查（已禁用，禁止调用）

        ⚠️ 安全警告：旧的 mobile-only 模式存在严重安全隐患，任何人知道
        手机号即可登录，已禁用。请通过 dcops SSO 登录。
        """
        return Response({
            'code': 401,
            'message': '旧的 mobile-only 登录方式已禁用，请通过 dcops 单点登录'
        }, status=status.HTTP_401_UNAUTHORIZED)


class SwitchTenantView(APIView):
    """切换当前活跃租户（仅超管可用）

    超管可以在多个可访问租户之间切换，切换后所有数据查询以新租户为上下文。
    """

    @extend_schema(tags=['认证'])
    def post(self, request):
        account = getattr(request, 'account', None)
        if not account or not hasattr(account, 'account_name'):
            return Response({'code': 401, 'message': '未登录'}, status=status.HTTP_401_UNAUTHORIZED)

        if not account.is_superuser:
            return Response({'code': 403, 'message': '只有超级管理员可以切换租户'}, status=status.HTTP_403_FORBIDDEN)

        tenant_id = request.data.get('tenant_id')
        if not tenant_id:
            return Response({'code': 400, 'message': '缺少 tenant_id'}, status=status.HTTP_400_BAD_REQUEST)

        if not account.can_access_tenant(tenant_id):
            return Response({'code': 403, 'message': '无权访问该租户'}, status=status.HTTP_403_FORBIDDEN)

        return Response({
            'code': 0,
            'message': '切换成功',
            'data': {
                'tenant_id': tenant_id,
                'tenant_name': next(
                    (m.tenant.name for m in account.get_tenant_memberships() if m.tenant_id == tenant_id),
                    None
                ),
            }
        })
