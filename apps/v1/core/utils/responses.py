# -*- coding: utf-8 -*-
"""
通用响应格式
统一 API 响应格式
"""
from typing import Any, Optional
from rest_framework.response import Response
from rest_framework import status


class ApiResponse:
    """统一 API 响应格式"""

    @staticmethod
    def success(data: Any = None, message: str = '操作成功', code: int = 0) -> Response:
        """成功响应"""
        return Response({
            'code': code,
            'message': message,
            'data': data,
        }, status=status.HTTP_200_OK)

    @staticmethod
    def created(data: Any = None, message: str = '创建成功') -> Response:
        """创建成功响应"""
        return Response({
            'code': 0,
            'message': message,
            'data': data,
        }, status=status.HTTP_201_CREATED)

    @staticmethod
    def error(message: str = '操作失败', code: int = -1, status_code: int = 400) -> Response:
        """错误响应"""
        return Response({
            'code': code,
            'message': message,
            'data': None,
        }, status=status_code)

    @staticmethod
    def not_found(message: str = '资源不存在') -> Response:
        """404 响应"""
        return ApiResponse.error(message, code=404, status_code=status.HTTP_404_NOT_FOUND)

    @staticmethod
    def unauthorized(message: str = '未授权') -> Response:
        """401 响应"""
        return ApiResponse.error(message, code=401, status_code=status.HTTP_401_UNAUTHORIZED)

    @staticmethod
    def forbidden(message: str = '禁止访问') -> Response:
        """403 响应"""
        return ApiResponse.error(message, code=403, status_code=status.HTTP_403_FORBIDDEN)

    @staticmethod
    def paginated(data: Any, total: int, page: int, page_size: int, message: str = '查询成功') -> Response:
        """分页响应"""
        return Response({
            'code': 0,
            'message': message,
            'data': {
                'list': data,
                'pagination': {
                    'total': total,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': (total + page_size - 1) // page_size,
                }
            }
        }, status=status.HTTP_200_OK)
