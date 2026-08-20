# -*- coding: utf-8 -*-
"""
全局异常处理器：统一 API 错误响应格式
"""
from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError, AuthenticationFailed, NotAuthenticated, PermissionDenied
from rest_framework import status
from django.http import Http404


def custom_exception_handler(exc, context):
    """
    自定义异常处理器，将所有错误统一为以下格式：
    {
        "code": <status_code>,
        "message": <错误信息>,
        "errors": <详细错误信息（可选）>
    }
    """
    response = exception_handler(exc, context)

    if response is not None:
        code = response.status_code
        errors = None
        message = ""

        if isinstance(exc, ValidationError):
            code = status.HTTP_400_BAD_REQUEST
            # 处理 DRF ValidationError 的详细错误信息
            if isinstance(response.data, dict):
                # 收集所有字段错误
                error_messages = []
                for field, messages in response.data.items():
                    if isinstance(messages, list):
                        for msg in messages:
                            if hasattr(msg, 'string'):
                                error_messages.append(f"{field}: {msg.string}")
                            else:
                                error_messages.append(f"{field}: {msg}")
                    elif hasattr(messages, 'string'):
                        error_messages.append(f"{field}: {messages.string}")
                    else:
                        error_messages.append(f"{field}: {messages}")

                if error_messages:
                    message = error_messages[0]
                    errors = response.data
                else:
                    message = "数据验证失败"
            elif isinstance(response.data, list):
                message = response.data[0] if response.data else "数据验证失败"
                errors = response.data
            else:
                message = str(response.data) if response.data else "数据验证失败"

        elif isinstance(exc, AuthenticationFailed):
            code = status.HTTP_401_UNAUTHORIZED
            message = str(exc.detail) if hasattr(exc, 'detail') else "认证失败"

        elif isinstance(exc, NotAuthenticated):
            code = status.HTTP_401_UNAUTHORIZED
            message = str(exc.detail) if hasattr(exc, 'detail') else "请先登录"

        elif isinstance(exc, PermissionDenied):
            code = status.HTTP_403_FORBIDDEN
            message = str(exc.detail) if hasattr(exc, 'detail') else "权限不足"

        elif isinstance(exc, Http404):
            code = status.HTTP_404_NOT_FOUND
            message = "资源不存在"

        else:
            # 其他异常
            if hasattr(exc, 'detail'):
                message = str(exc.detail)
            elif hasattr(exc, 'message'):
                message = exc.message
            else:
                message = str(exc)

        # 构建统一响应格式
        error_response = {
            'code': code,
            'message': message,
        }
        if errors:
            error_response['errors'] = errors

        response.data = error_response

    return response
