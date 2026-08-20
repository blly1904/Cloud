# -*- coding: utf-8 -*-
"""
请求 ID 中间件
为每个请求生成唯一 ID，便于日志追踪
"""
import uuid

REQUEST_ID_HEADER = 'X-Request-ID'


class RequestIdMiddleware:
    """请求 ID 中间件"""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = request.headers.get(REQUEST_ID_HEADER) or str(uuid.uuid4())
        request.request_id = request_id

        response = self.get_response(request)
        response[REQUEST_ID_HEADER] = request_id

        return response
