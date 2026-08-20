# -*- coding: utf-8 -*-
"""
自定义异常和异常处理器
"""


class DCopsException(Exception):
    """基础异常类"""

    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ValidationError(DCopsException):
    """数据校验异常"""

    def __init__(self, message: str = "数据校验失败"):
        super().__init__(message, code=400)


class NotFoundError(DCopsException):
    """资源不存在异常"""

    def __init__(self, message: str = "资源不存在"):
        super().__init__(message, code=404)


class UnauthorizedError(DCopsException):
    """未授权异常"""

    def __init__(self, message: str = "未授权访问"):
        super().__init__(message, code=401)


class ForbiddenError(DCopsException):
    """禁止访问异常"""

    def __init__(self, message: str = "禁止访问"):
        super().__init__(message, code=403)


class ServiceError(DCopsException):
    """服务异常"""

    def __init__(self, message: str = "服务内部错误"):
        super().__init__(message, code=500)
