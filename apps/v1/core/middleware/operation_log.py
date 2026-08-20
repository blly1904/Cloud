# -*- coding: utf-8 -*-
"""
操作日志中间件
自动记录所有 API 请求的操作日志
"""
import time
import re
from urllib.parse import urlparse
from v1.models.system import OperationLog


# 需要跳过记录的路径（正则匹配）
SKIP_PATHS = [
    r'^/static/',
    r'^/media/',
    r'^/api/media/',
    r'^/admin/',
    r'^/health/',
    r'^/api/v1/system/health',
    r'^/favicon',
    r'^/__debug__',
    r'^/api/v1/system/logs',  # 避免记录日志查询本身
    r'^/api/v1/operation-logs',
]

SKIP_PATHS_COMPILED = [re.compile(p) for p in SKIP_PATHS]

# 模块映射：URL 前缀 -> 模块名称
MODULE_MAP = {
    '/api/v1/business-accounts': '业务用户',
    '/api/v1/business-account': '业务用户',
    '/api/v1/system/accounts': '系统用户',
    '/api/v1/system/roles': '角色管理',
    '/api/v1/system/permissions': '权限管理',
    '/api/v1/system/configs': '系统配置',
    '/api/v1/tenants': '组织管理',
    '/api/v1/api-keys': 'API密钥',
    '/api/v1/messages': '消息管理',
    '/api/v1/business': '商务用户',
}

# 操作类型映射
METHOD_OPERATION_MAP = {
    'get': 'query',
    'post': 'create',
    'put': 'update',
    'patch': 'update',
    'delete': 'delete',
}

# 敏感参数
SENSITIVE_PARAMS = [
    'password', 'password_confirm', 'old_password', 'new_password',
    'token', 'secret', 'api_key', 'secret_key',
    'authorization', 'access_token', 'refresh_token',
    'csrfmiddlewaretoken', 'csrfmiddleware',
]


def get_client_ip(request):
    """获取客户端真实IP"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def should_skip_path(path):
    """判断是否需要跳过记录"""
    for pattern in SKIP_PATHS_COMPILED:
        if pattern.match(path):
            return True
    return False


def get_module(path):
    """从请求路径获取模块名称"""
    for prefix, module_name in MODULE_MAP.items():
        if path.startswith(prefix):
            return module_name
    # 默认从 URL 提取模块
    parts = path.split('/')
    for part in parts:
        if part and not part.startswith('v1') and not part[0].isdecimal():
            return part.capitalize()
    return '其他'


def get_target_type(path):
    """从请求路径获取资源类型"""
    # 例如: /v1/assets/ -> asset, /v1/system/accounts/ -> account
    parts = [p for p in path.split('/') if p]
    if len(parts) >= 2:
        resource = parts[1]
        # 复数转单数
        if resource.endswith('s') and resource not in ['assets', 'logs', 'tenants']:
            return resource[:-1]
        return resource
    return ''


def get_target_id(path):
    """从请求路径提取资源ID"""
    parts = [p for p in path.split('/') if p]
    # 检查最后一部分是否为数字ID
    if parts:
        last = parts[-1]
        if last.isdecimal():
            return last
        # 检查倒数第二部分
        if len(parts) >= 2 and parts[-2].isdecimal():
            return parts[-2]
    return ''


def sanitize_params(params):
    """脱敏请求参数"""
    if not params:
        return None
    if isinstance(params, dict):
        sanitized = {}
        for key, value in params.items():
            if any(s in key.lower() for s in SENSITIVE_PARAMS):
                sanitized[key] = '***'
            else:
                sanitized[key] = value
        return sanitized if sanitized else None
    elif isinstance(params, str):
        # 如果是字符串，尝试解析为 dict
        try:
            import json
            data = json.loads(params)
            return sanitize_params(data)
        except Exception:
            return params
    return params


def get_request_params(request):
    """获取请求参数（GET获取query string，POST等优先取解析数据）"""
    params = None
    method = request.method.upper()

    if method == 'GET':
        # GET 请求只获取 query string
        params = dict(request.GET) if hasattr(request, 'GET') else None
    else:
        # 优先使用中间件缓存的原始 body（在视图前已安全缓存）
        if hasattr(request, '_op_log_body') and request._op_log_body:
            try:
                body = request._op_log_body
                if isinstance(body, bytes):
                    body = body.decode('utf-8', errors='replace')
                import json
                try:
                    params = json.loads(body)
                except (ValueError, TypeError):
                    # 不是 JSON，直接保存原始字符串
                    params = body
            except Exception:
                pass
        # 然后尝试 _body（避免触发 RawPostDataException）
        elif hasattr(request, '_body') and request._body:
            try:
                body = request._body
                if isinstance(body, bytes):
                    body = body.decode('utf-8', errors='replace')
                import json
                try:
                    params = json.loads(body)
                except (ValueError, TypeError):
                    params = body
            except Exception:
                pass

    return sanitize_params(params)


def record_operation_log(request, response):
    """记录操作日志"""
    try:
        # 内部 API 调用：从 header 读取 token 并从 settings 验证
        from django.conf import settings
        internal_key = request.META.get("HTTP_X_INTERNAL_TOKEN", "")
        expected_key = getattr(settings, 'INTERNAL_API_KEY', '')
        is_internal = bool(internal_key and internal_key == expected_key)

        if is_internal:
            account_id = None
            account_name = "system/internal"
            account_type = "api"
        else:
            account = getattr(request, "account", None)
            account_id = None
            account_name = None
            account_type = None

            if account and hasattr(account, "is_authenticated") and account.is_authenticated:
                account_id = getattr(account, "id", None)
                account_name = getattr(account, "account_name", None)
                if getattr(account, "is_superuser", False):
                    account_type = "admin"
                elif getattr(account, "is_staff", False):
                    account_type = "staff"
                else:
                    account_type = "account"

        # 获取操作类型
        operation = METHOD_OPERATION_MAP.get(request.method.lower(), 'other')

        # 如果是 POST 请求且 URL 包含 ID，可能是更新操作
        if request.method == 'POST' and get_target_id(request.path):
            operation = 'update'

        # 计算耗时
        duration_ms = None
        if hasattr(request, '_start_time'):
            duration_ms = int((time.time() - request._start_time) * 1000)

        # 获取请求参数
        request_params = get_request_params(request)

        # 获取响应状态
        result = 'success' if response.status_code < 400 else 'fail'

        # 错误信息
        error_msg = None
        response_data = None
        raw_response = None
        if hasattr(response, 'content') and response.content:
            try:
                content = response.content.decode('utf-8', errors='replace')
                raw_response = content
                if result == 'fail':
                    error_msg = content[:500]
                else:
                    # 尝试解析响应内容
                    try:
                        import json
                        resp_json = json.loads(content)
                        # 只记录响应的关键数据，避免过大
                        if isinstance(resp_json, dict):
                            results = resp_json.get('results') or resp_json.get('data')
                            # 简化响应数据：只保留 count 和 results 的简要信息
                            response_data = {
                                'code': resp_json.get('code'),
                                'count': resp_json.get('count'),
                                'page': resp_json.get('page'),
                                'results_count': len(results) if isinstance(results, list) else None,
                            }
                        else:
                            response_data = {'type': 'array', 'raw': content[:200] if len(content) > 200 else content}
                    except Exception:
                        response_data = {'raw': content[:200] if len(content) > 200 else content}
            except Exception:
                pass

        # 如果没有响应数据但请求成功，设为 None
        if result == 'success' and not response_data:
            response_data = None

        OperationLog.objects.create(
            account_id=account_id,
            account_name=account_name,
            account_type=account_type,
            module=get_module(request.path),
            operation=operation,
            target_type=get_target_type(request.path),
            target_id=get_target_id(request.path),
            request_ip=get_client_ip(request),
            request_method=request.method,
            request_url=request.path,
            request_params=request_params,
            status_code=response.status_code,
            result=result,
            error_msg=error_msg,
            duration_ms=duration_ms,
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:512],
            detail={'response': response_data} if response_data else None,
            raw_response=raw_response,
        )
    except Exception:
        # 日志记录失败不影响主流程
        import traceback
        import sys
        exc_info = sys.exc_info()
        error_msg = ''.join(traceback.format_exception(*exc_info))
        # 记录到 Django logger
        import logging
        logger = logging.getLogger('django')
        logger.error(f'OperationLog 记录失败: {error_msg}')


class OperationLogMiddleware:
    """操作日志中间件"""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 跳过不需要记录的路径
        if should_skip_path(request.path):
            return self.get_response(request)

        # 记录请求开始时间
        request._start_time = time.time()

        # 在调用视图前安全缓存原始 body，避免后续 DRF 解析后无法访问
        # 注意：只缓存一次，使用 _op_log_body_cached 标志避免重复读取导致流被耗尽
        if not getattr(request, '_op_log_body_cached', False) and request.method != 'GET':
            try:
                # 优先读取 _body（已缓存）或读取 body（触发缓存）
                body = request.body  # type: ignore
                if body:
                    # 保存到独立字段，供后续 record_operation_log 使用
                    request._op_log_body = body
                    request._op_log_body_cached = True
            except Exception:
                # body 不可访问（已读或无 body），跳过
                pass

        # 获取响应
        response = self.get_response(request)

        # 只记录 API 请求
        if request.path.startswith('/api/'):
            record_operation_log(request, response)

        return response
