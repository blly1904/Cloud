# -*- coding: utf-8 -*-
"""
序列化器模块
"""
# 认证序列化器
from v1.serializers.auth import (
    LoginSerializer,
    ChangePasswordSerializer,
)
# 账户管理序列化器（从 system 迁移）
from v1.serializers.account import (
    AccountSerializer,
    AccountDetailSerializer,
    AccountCreateUpdateSerializer,
    AccountRoleSerializer,
)
# 角色权限序列化器（从 system 迁移）
from v1.serializers.role import (
    PermissionSerializer,
    RoleSerializer,
    RoleDetailSerializer,
)
# 操作日志序列化器（从 system 迁移）
from v1.serializers.log import (
    OperationLogSerializer,
)
# 系统配置序列化器（从 system 迁移）
from v1.serializers.config import (
    ConfigSerializer,
)
# 系统管理序列化器（API Key、API调用日志等）
from v1.serializers.system import (
    ApiKeySerializer,
    ApiKeyCreateSerializer,
    ApiKeyUpdateSerializer,
    ApiCallLogSerializer,
    # OperationLogSerializer,
    OperationLogCreateSerializer,
    SystemConfigSerializer,
    SystemConfigCreateSerializer,
    SystemConfigUpdateSerializer,
)

__all__ = [
    # 认证
    'LoginSerializer',
    'ChangePasswordSerializer',
    # 账户管理
    'AccountSerializer',
    'AccountDetailSerializer',
    'AccountCreateUpdateSerializer',
    'AccountRoleSerializer',
    # 角色权限
    'PermissionSerializer',
    'RoleSerializer',
    'RoleDetailSerializer',
    # 日志和配置
    'OperationLogSerializer',
    'ConfigSerializer',
    # 系统管理模块
    'ApiKeySerializer',
    'ApiKeyCreateSerializer',
    'ApiKeyUpdateSerializer',
    'ApiCallLogSerializer',
    'OperationLogSerializer',
    'OperationLogCreateSerializer',
    'SystemConfigSerializer',
    'SystemConfigCreateSerializer',
    'SystemConfigUpdateSerializer',
]
