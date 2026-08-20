# -*- coding: utf-8 -*-
"""
操作日志装饰器
用于自动记录 CRUD 操作日志
"""
import functools
import time
from v1.models.system import OperationLog


def log_operation(module, operation_type='other'):
    """
    操作日志装饰器

    用法:
        @log_operation(module='demo', operation_type='create')
        def create_asset(request):
            ...

    参数:
        module: 模块名称
        operation_type: 操作类型（create/update/delete/query）
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            request = None
            # 从 args 中获取 request（通常是第一个参数）
            for arg in args:
                if hasattr(arg, 'user') and hasattr(arg, 'data'):
                    request = arg
                    break

            result = None
            error_msg = None
            start_time = time.time()

            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                error_msg = str(e)
                raise
            finally:
                duration_ms = int((time.time() - start_time) * 1000)
                _record_log(
                    request=request,
                    module=module,
                    operation=operation_type,
                    result='success' if error_msg is None else 'fail',
                    error_msg=error_msg,
                    duration_ms=duration_ms
                )

        return wrapper
    return decorator


def _record_log(request=None, module=None, operation=None, result='success',
                error_msg=None, duration_ms=None, **extra_data):
    """
    记录操作日志

    参数:
        request: HTTP 请求对象
        module: 模块名称
        operation: 操作类型
        result: 结果（success/fail）
        error_msg: 错误信息
        duration_ms: 耗时
        **extra_data: 额外数据
    """
    if request is None:
        return

    try:
        account_id = None
        account_name = None
        user_type = None
        request_ip = None
        request_method = None
        request_url = None
        user_agent = None

        if hasattr(request, 'account'):
            account = request.account
            if hasattr(account, 'id'):
                account_id = account.id
            if hasattr(account, 'account_name'):
                account_name = account.account_name
            elif hasattr(account, 'name'):
                account_name = account.name
            # 判断用户类型
            if hasattr(account, 'is_superuser') and account.is_superuser:
                user_type = 'admin'
            elif hasattr(account, 'is_staff') and account.is_staff:
                user_type = 'staff'
            else:
                user_type = 'user'

        if hasattr(request, 'META'):
            request_ip = request.META.get('REMOTE_ADDR')
            request_method = request.method
            request_url = request.get_full_path()
            user_agent = request.META.get('HTTP_USER_AGENT', '')[:512]

        OperationLog.objects.create(
            account_id=account_id,
            account_name=account_name,
            user_type=user_type,
            module=module,
            operation=operation or 'other',
            result=result,
            error_msg=error_msg,
            duration_ms=duration_ms,
            request_ip=request_ip,
            request_method=request_method,
            request_url=request_url,
            user_agent=user_agent,
            **extra_data
        )
    except Exception:
        # 日志记录失败不影响主流程
        pass


def record_api_call(request=None, response=None, api_key=None,
                    method=None, path=None, duration_ms=None, error=None):
    """
    记录 API 调用日志

    用于在中间件或视图层记录外部 API 调用
    """
    from v1.models.system import ApiCallLog

    try:
        client_ip = None
        user_agent = None
        response_code = None
        response_body = None
        error_message = None

        if request:
            client_ip = request.META.get('REMOTE_ADDR')
            user_agent = request.META.get('HTTP_USER_AGENT', '')[:512]
            method = method or request.method
            path = path or request.get_full_path()

        if response:
            response_code = getattr(response, 'status_code', None)
            if hasattr(response, 'content'):
                content = response.content
                if isinstance(content, bytes):
                    content = content.decode('utf-8', errors='replace')
                response_body = content[:2000] if content else None

        if error:
            error_message = str(error)[:1000]

        ApiCallLog.objects.create(
            api_key=api_key,
            api_key_name=api_key.name if api_key else None,
            method=method or 'UNKNOWN',
            path=path or '',
            request_body=_sanitize_body(request),
            response_code=response_code,
            response_body=response_body,
            error_message=error_message,
            duration_ms=duration_ms,
            client_ip=client_ip,
            user_agent=user_agent
        )
    except Exception:
        pass


def _sanitize_body(request=None):
    """
    脱敏请求体
    移除敏感字段如 password, token, secret 等
    """
    if request is None:
        return None

    sensitive_fields = ['password', 'token', 'secret', 'api_key', 'secret_key',
                       'authorization', 'access_token', 'refresh_token']

    try:
        if hasattr(request, 'data') and request.data:
            import copy
            data = copy.deepcopy(request.data)
            if isinstance(data, dict):
                for key in list(data.keys()):
                    if any(s in key.lower() for s in sensitive_fields):
                        data[key] = '***'
                return str(data)[:2000]
        elif hasattr(request, 'body') and request.body:
            body = request.body
            if isinstance(body, bytes):
                body = body.decode('utf-8', errors='replace')
            return body[:2000]
    except Exception:
        pass

    return None
