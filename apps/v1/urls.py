# -*- coding: utf-8 -*-
"""
URL configuration for v1 project.
"""
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from rest_framework.routers import DefaultRouter
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

# 从 system 迁移的 API
from v1.api.auth import LoginView, LogoutView, MeView, ChangePasswordView, SSOLoginView, SwitchTenantView
from v1.api.account import AccountListView, AccountCreateView, AccountBatchCreateView, AccountDetailView, AccountRolesView, AccountResetPasswordView, \
    AccountPermanentDeleteView, AccountExportView, AccountImportView, AccountImportTemplateView
from v1.api.role import RoleListView, RoleCreateView, RoleDetailView, RolePermissionsView, PermissionTreeView, \
    PermissionListView, PermissionDetailView, PermissionModulesView, PermissionExportView, RoleExportView, RoleImportView, \
    RoleImportTemplateView, PermissionImportView, PermissionImportTemplateView
from v1.api.config import ConfigListView, ConfigUpdateView, ConfigDetailView
from v1.api.log import OperationLogListView, OperationLogDetailView, OperationLogDeleteView, OperationLogClearView, OperationLogRawView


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
from v1.api.system import ApiKeyViewSet, ApiCallLogViewSet, OperationLogViewSet, SystemConfigViewSet, SystemConfigView, \
    HealthCheckView, UserProfileView, AvatarUploadView, LogoUploadView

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

router = DefaultRouter()
router.register(r'system/tenants', TenantViewSet, basename='tenant')
router.register(r'system/api-keys', ApiKeyViewSet, basename='api-key')
router.register(r'system/api-call-logs', ApiCallLogViewSet, basename='api-call-log')
router.register(r'system/operation-logs', OperationLogViewSet, basename='operation-log')
router.register(r'system/configs', SystemConfigViewSet, basename='system-config')

# 服务健康路由
router.register(r'health/teams', ServiceTeamViewSet, basename='health-team')
router.register(r'health/services', ServiceViewSet, basename='health-service')
router.register(r'health/logs', ServiceHealthLogViewSet, basename='health-log')
router.register(r'health/stats', ServiceHealthStatsViewSet, basename='health-stats')

# 域名证书路由
router.register(r'certificate/business-lines', BusinessLineViewSet, basename='business-line')
router.register(r'certificate/domains', DomainViewSet, basename='domain')
router.register(r'certificate/certificates', CertificateViewSet, basename='certificate')
router.register(r'certificate/stats', CertificateStatsViewSet, basename='certificate-stats')

# 数据库实例路由
router.register(r'instance/departments', InstanceDepartmentViewSet, basename='instance-department')
router.register(r'instance/clusters', DatabaseClusterViewSet, basename='database-cluster')
router.register(r'instance/instances', DatabaseInstanceViewSet, basename='database-instance')
router.register(r'instance/accounts', InstanceAccountViewSet, basename='instance-account')
router.register(r'instance/stats', InstanceStatsViewSet, basename='instance-stats')
router.register(r'instance/probe-logs', InstanceProbeLogViewSet, basename='instance-probe-log')

urlpatterns = [
    # API 文档
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # 认证 API
    path('api/v1/auth/login', LoginView.as_view(), name='auth-login'),
    path('api/v1/auth/logout', LogoutView.as_view(), name='auth-logout'),
    path('api/v1/auth/me', MeView.as_view(), name='auth-me'),
    path('api/v1/auth/change-password', ChangePasswordView.as_view(), name='auth-change-password'),
    path('api/v1/auth/sso/<str:identifier>', SSOLoginView.as_view(), name='auth-sso-login'),
    path('api/v1/auth/switch-tenant', SwitchTenantView.as_view(), name='auth-switch-tenant'),

    # 账户管理 API
    path('api/v1/system/accounts', AccountListView.as_view(), name='account-list'),
    path('api/v1/system/accounts/create', AccountCreateView.as_view(), name='account-create'),
    path('api/v1/system/accounts/create-batch', AccountBatchCreateView.as_view(), name='account-batch-create'),
    path('api/v1/system/accounts/<int:pk>', AccountDetailView.as_view(), name='account-detail'),
    path('api/v1/system/accounts/<int:pk>/enable', AccountDetailView.as_view(), name='account-enable'),
    path('api/v1/system/accounts/<int:pk>/roles', AccountRolesView.as_view(), name='account-roles'),
    path('api/v1/system/accounts/<int:pk>/reset-password', AccountResetPasswordView.as_view(), name='account-reset-password'),
    path('api/v1/system/accounts/<int:pk>/permanent-delete', AccountPermanentDeleteView.as_view(), name='account-permanent-delete'),
    path('api/v1/system/accounts/export/', AccountExportView.as_view(), name='account-export'),
    path('api/v1/system/accounts/import/', AccountImportView.as_view(), name='account-import'),
    path('api/v1/system/accounts/import/template/', AccountImportTemplateView.as_view(), name='account-import-template'),

    # 角色管理 API
    path('api/v1/system/roles', RoleListView.as_view(), name='role-list'),
    path('api/v1/system/roles/create', RoleCreateView.as_view(), name='role-create'),
    path('api/v1/system/roles/<int:pk>', RoleDetailView.as_view(), name='role-detail'),
    path('api/v1/system/roles/<int:pk>/permissions', RolePermissionsView.as_view(), name='role-permissions'),
    path('api/v1/system/permissions/tree', PermissionTreeView.as_view(), name='permission-tree'),
    path('api/v1/system/roles/export/', RoleExportView.as_view(), name='role-export'),
    path('api/v1/system/roles/import/', RoleImportView.as_view(), name='role-import'),
    path('api/v1/system/roles/import/template/', RoleImportTemplateView.as_view(), name='role-import-template'),

    # 权限管理 API
    path('api/v1/system/permissions', PermissionListView.as_view(), name='permission-list'),
    path('api/v1/system/permissions/<int:pk>', PermissionDetailView.as_view(), name='permission-detail'),
    path('api/v1/system/permissions/modules', PermissionModulesView.as_view(), name='permission-modules'),
    path('api/v1/system/permissions/export/', PermissionExportView.as_view(), name='permission-export'),
    path('api/v1/system/permissions/import/', PermissionImportView.as_view(), name='permission-import'),
    path('api/v1/system/permissions/import/template/', PermissionImportTemplateView.as_view(), name='permission-import-template'),

    # 操作日志 API
    path('api/v1/system/logs', OperationLogListView.as_view(), name='log-list'),
    path('api/v1/system/logs/batch-delete', OperationLogDeleteView.as_view(), name='log-batch-delete'),
    path('api/v1/system/logs/<int:pk>', OperationLogDetailView.as_view(), name='log-detail'),
    path('api/v1/system/logs/<int:pk>/raw', OperationLogRawView.as_view(), name='log-raw'),
    path('api/v1/system/logs/clear', OperationLogClearView.as_view(), name='log-clear'),
    path('api/v1/system/logs/<int:pk>/delete', OperationLogDeleteView.as_view(), name='log-delete'),

    # 系统配置 API
    path('api/v1/system/configs', ConfigListView.as_view(), name='config-list'),
    path('api/v1/system/configs/update', ConfigUpdateView.as_view(), name='config-update'),
    path('api/v1/system/configs/<str:group>/<str:key>', ConfigDetailView.as_view(), name='config-detail'),

    # 系统 API 路由
    path('api/v1/system/config/', SystemConfigView.as_view(), name='system-config'),
    path('api/v1/system/health/', HealthCheckView.as_view(), name='system-health'),
    path('api/v1/system/profile/', UserProfileView.as_view(), name='system-profile'),
    path('api/v1/system/avatar/upload/', AvatarUploadView.as_view(), name='avatar-upload'),
    path('api/v1/system/logo/upload/', LogoUploadView.as_view(), name='logo-upload'),
    path('api/v1/system/tenant-options/', TenantOptionsView.as_view(), name='tenant-options'),
    path('api/v1/system/tenants/export/', TenantExportView.as_view(), name='tenant-export'),
    path('api/v1/system/tenants/import/', TenantImportView.as_view(), name='tenant-import'),
    path('api/v1/system/tenants/import/template/', TenantImportTemplateView.as_view(), name='tenant-import-template'),

    # 定时任务管理 API
    path('api/v1/scheduled-task/', ScheduledTaskListView.as_view(), name='scheduled-task-list'),
    path('api/v1/scheduled-task/<int:pk>/', ScheduledTaskDetailView.as_view(), name='scheduled-task-detail'),
    path('api/v1/scheduled-task/<int:pk>/toggle/', ScheduledTaskToggleView.as_view(), name='scheduled-task-toggle'),
    path('api/v1/scheduled-task/<int:pk>/restore/', ScheduledTaskRestoreView.as_view(), name='scheduled-task-restore'),
    path('api/v1/scheduled-task/<int:pk>/run/', ScheduledTaskRunNowView.as_view(), name='scheduled-task-run'),
    path('api/v1/scheduled-task/logs/', ScheduledTaskLogListView.as_view(), name='scheduled-task-logs'),
    path('api/v1/scheduled-task/logs/entries/', ScheduledTaskLogEntryListView.as_view(), name='scheduled-task-log-entries'),
    path('api/v1/scheduled-task/logs/delete/', ScheduledTaskLogBatchDeleteView.as_view(), name='scheduled-task-logs-delete'),

    # 服务健康 API
    path('api/v1/health/batch-check/', BatchHealthCheckView.as_view(), name='health-batch-check'),

    # 证书检测 API
    path('api/v1/certificates/check/', CertificateCheckView.as_view(), name='cert-check'),

    path('api/v1/', include(router.urls)),

]

# SPA fallback - 处理前端路由
# 将所有未匹配的路径重定向到前端页面
# 注意：开发环境通过 Vite 开发服务器访问时不需要此配置
# 仅在直接访问 Django 或生产环境部署时生效
if not settings.DEBUG:
    urlpatterns += [
        # SPA fallback - 所有前端路由都返回 index.html
        # 需要配置 Web 服务器将所有请求转发到 Django
        # 例如 Nginx: try_files $uri $uri/ /index.html;
    ]

# 开发环境提供 media 文件访问
if settings.DEBUG:
    from django.views.static import serve
    from django.http import HttpResponse

    def protected_media(request, path):
        response = serve(request, path, document_root=settings.MEDIA_ROOT)
        response['X-Frame-Options'] = 'ALLOWALL'
        response['Content-Security-Policy'] = "frame-ancestors *"
        return response

    urlpatterns += [
        re_path(r'^api/media/(?P<path>.*)$', protected_media, name='protected_media'),
    ]
