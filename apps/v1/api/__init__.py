# -*- coding: utf-8 -*-
"""
API视图模块
"""
# 认证API
from v1.api.auth import LoginView, LogoutView, ChangePasswordView, MeView, SSOLoginView, SwitchTenantView
# 账户管理API
from v1.api.account import (
    AccountListView,
    AccountCreateView,
    AccountBatchCreateView,
    AccountDetailView,
    AccountRolesView,
    AccountResetPasswordView,
    AccountPermanentDeleteView,
    AccountExportView,
    AccountImportView,
    AccountImportTemplateView,
)
# 角色权限API
from v1.api.role import (
    RoleListView,
    RoleCreateView,
    RoleDetailView,
    RolePermissionsView,
    PermissionTreeView,
    PermissionListView,
    PermissionDetailView,
    PermissionModulesView,
    PermissionExportView,
    RoleExportView,
    RoleImportView,
    RoleImportTemplateView,
    PermissionImportView,
    PermissionImportTemplateView,
)
# 操作日志API
from v1.api.log import OperationLogListView, OperationLogDetailView, OperationLogDeleteView, OperationLogClearView, OperationLogRawView
# 系统配置API
from v1.api.config import ConfigListView, ConfigUpdateView, ConfigDetailView
# 服务健康 API
from v1.api.service import (
    ServiceTeamViewSet,
    ServiceViewSet,
    ServiceHealthLogViewSet,
    ServiceHealthStatsViewSet,
    BatchHealthCheckView,
)
# 定时任务 API
from v1.api.task import (
    ScheduledTaskListView,
    ScheduledTaskDetailView,
    ScheduledTaskToggleView,
    ScheduledTaskRunNowView,
    ScheduledTaskRestoreView,
    ScheduledTaskLogListView,
    ScheduledTaskLogEntryListView,
    ScheduledTaskLogBatchDeleteView,
)
# 组织 API
from v1.api.tenant import TenantViewSet, TenantOptionsView, TenantExportView, TenantImportView, TenantImportTemplateView
# 系统 API
from v1.api.system import (
    ApiKeyViewSet,
    ApiCallLogViewSet,
    OperationLogViewSet,
    SystemConfigViewSet,
    SystemConfigView,
    HealthCheckView,
    UserProfileView,
    AvatarUploadView,
    LogoUploadView,
)
# 域名证书 API
from v1.api.certificate import (
    BusinessLineViewSet,
    DomainViewSet,
    CertificateViewSet,
    CertificateStatsViewSet,
    CertificateCheckView,
)
# 数据库实例 API
from v1.api.instance import (
    InstanceDepartmentViewSet,
    DatabaseClusterViewSet,
    DatabaseInstanceViewSet,
    InstanceAccountViewSet,
    InstanceStatsViewSet,
    InstanceProbeLogViewSet,
)

__all__ = [
    # 认证
    'LoginView',
    'LogoutView',
    'ChangePasswordView',
    'MeView',
    'SSOLoginView',
    'SwitchTenantView',
    # 账户管理
    'AccountListView',
    'AccountCreateView',
    'AccountBatchCreateView',
    'AccountDetailView',
    'AccountRolesView',
    'AccountResetPasswordView',
    'AccountPermanentDeleteView',
    'AccountExportView',
    'AccountImportView',
    'AccountImportTemplateView',
    # 角色权限
    'RoleListView',
    'RoleCreateView',
    'RoleDetailView',
    'RolePermissionsView',
    'PermissionTreeView',
    'PermissionListView',
    'PermissionDetailView',
    'PermissionModulesView',
    'PermissionExportView',
    'RoleExportView',
    'RoleImportView',
    'RoleImportTemplateView',
    'PermissionImportView',
    'PermissionImportTemplateView',
    # 日志和配置
    'OperationLogListView',
    'OperationLogDetailView',
    'OperationLogDeleteView',
    'OperationLogClearView',
    'OperationLogRawView',
    'ConfigListView',
    'ConfigUpdateView',
    'ConfigDetailView',
    # 服务健康
    'ServiceTeamViewSet',
    'ServiceViewSet',
    'ServiceHealthLogViewSet',
    'ServiceHealthStatsViewSet',
    'BatchHealthCheckView',
    # 定时任务
    'ScheduledTaskListView',
    'ScheduledTaskDetailView',
    'ScheduledTaskToggleView',
    'ScheduledTaskRunNowView',
    'ScheduledTaskRestoreView',
    'ScheduledTaskLogListView',
    'ScheduledTaskLogEntryListView',
    'ScheduledTaskLogBatchDeleteView',
    # 组织
    'TenantViewSet',
    'TenantOptionsView',
    'TenantExportView',
    'TenantImportView',
    'TenantImportTemplateView',
    # 系统管理模块
    'ApiKeyViewSet',
    'ApiCallLogViewSet',
    'OperationLogViewSet',
    'SystemConfigViewSet',
    'SystemConfigView',
    'HealthCheckView',
    'UserProfileView',
    'AvatarUploadView',
    'LogoUploadView',
    # 域名证书
    'BusinessLineViewSet',
    'DomainViewSet',
    'CertificateViewSet',
    'CertificateStatsViewSet',
    'CertificateCheckView',
    # 数据库实例
    'InstanceDepartmentViewSet',
    'DatabaseClusterViewSet',
    'DatabaseInstanceViewSet',
    'InstanceAccountViewSet',
    'InstanceStatsViewSet',
    'InstanceProbeLogViewSet',
]
