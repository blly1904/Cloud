# -*- coding: utf-8 -*-
"""
System management module models.
包括：用户认证、角色权限、系统配置、操作日志
"""
from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class AccountTenantMembership(models.Model):
    """账户组织关联表（多对多）
    由超级管理员配置，控制一个账户可以访问哪些组织。
    """

    account = models.ForeignKey(
        'Account',
        on_delete=models.CASCADE,
        related_name='tenant_memberships',
        verbose_name='账户'
    )
    tenant = models.ForeignKey(
        'Tenant',
        on_delete=models.CASCADE,
        related_name='account_memberships',
        verbose_name='组织'
    )
    is_tenant_admin = models.BooleanField(
        '是否为该组织的系统管理员',
        default=False
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'account_tenant_membership'
        verbose_name = '账户组织关联'
        verbose_name_plural = verbose_name
        unique_together = [['account', 'tenant']]
        ordering = ['id']

    def __str__(self):
        admin_tag = '(系统管理员)' if self.is_tenant_admin else ''
        return f'{self.account.account_name} - {self.tenant.name}{admin_tag}'


class Account(models.Model):
    """系统账户表（登录账号）"""

    REQUIRED_FIELDS = []
    USERNAME_FIELD = 'account_name'

    STATUS_CHOICES = [
        (1, '启用'),
        (0, '禁用'),
    ]

    tenant = models.ForeignKey(
        'Tenant',
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='accounts',
        verbose_name='所属组织（保留，向后兼容）'
    )

    account_name = models.CharField('用户名', max_length=64, unique=True)
    password = models.CharField('密码', max_length=128, default='')
    real_name = models.CharField('真实姓名', max_length=64, null=True, blank=True)
    email = models.CharField('邮箱', max_length=128, null=True, blank=True)
    mobile = models.CharField('手机号', max_length=32, null=True, blank=True)
    wx_work_id = models.CharField('企微', max_length=128, null=True, blank=True)
    city = models.CharField('城市', max_length=64, null=True, blank=True)
    avatar = models.CharField('头像', max_length=256, null=True, blank=True)

    status = models.SmallIntegerField('状态', choices=STATUS_CHOICES, default=1)
    is_superuser = models.BooleanField('超级管理员', default=False)

    last_login_at = models.DateTimeField('最后登录时间', null=True, blank=True)
    last_login_ip = models.GenericIPAddressField('最后登录IP', null=True, blank=True)
    password_changed_at = models.DateTimeField('密码修改时间', null=True, blank=True)

    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'account'
        verbose_name = '系统账户'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    @property
    def is_authenticated(self):
        """Django 认证系统需要的属性"""
        return True

    @property
    def is_anonymous(self):
        """Django 认证系统需要的属性"""
        return False

    @property
    def is_active(self):
        """兼容 Django 的 is_active 属性"""
        return self.status == 1

    def __str__(self):
        return self.account_name

    def save(self, *args, **kwargs):
        # 超级管理员：如果设置了 tenant，保留（用于兼容旧数据）
        # 新逻辑：超管的组织访问通过 AccountTenantMembership 管理
        super().save(*args, **kwargs)

    def get_tenant_memberships(self):
        """获取该账户所有可访问的组织列表"""
        return self.tenant_memberships.select_related('tenant').all()

    def is_tenant_admin_of(self, tenant_id):
        """检查该账户是否是指定组织的系统管理员"""
        return self.tenant_memberships.filter(
            tenant_id=tenant_id,
            is_tenant_admin=True
        ).exists()

    def can_access_tenant(self, tenant_id):
        """检查该账户是否可以访问指定组织"""
        if self.is_superuser:
            return True
        return self.tenant_memberships.filter(tenant_id=tenant_id).exists()

    def get_all_accessible_tenant_ids(self):
        """获取该账户所有可访问的组织 ID 列表"""
        if self.is_superuser:
            from v1.models.tenant import Tenant
            return list(Tenant.objects.values_list('id', flat=True))
        return list(
            self.tenant_memberships.values_list('tenant_id', flat=True)
        )

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def has_perm(self, codename):
        """检查是否拥有指定权限码"""
        if self.is_superuser:
            return True
        return RolePermission.objects.filter(
            role__in=self.account_roles.filter(role__status=1),
            permission__codename=codename,
            permission__status=1
        ).exists()

    def get_permissions(self):
        """获取当前账户的所有权限码列表"""
        if self.is_superuser:
            return list(Permission.objects.values_list('codename', flat=True))
        role_ids = self.account_roles.filter(role__status=1).values_list('role_id', flat=True)
        return list(
            RolePermission.objects.filter(
                role_id__in=role_ids,
                permission__status=1
            ).values_list('permission__codename', flat=True).distinct()
        )

    def get_roles(self):
        """获取当前账户的角色列表（名称）"""
        return list(self.account_roles.filter(role__status=1).values_list('role__name', flat=True))

    def get_role_codes(self):
        """获取当前账户的角色代码列表"""
        return list(self.account_roles.filter(role__status=1).values_list('role__code', flat=True))


class Role(models.Model):
    """角色表"""

    STATUS_CHOICES = [
        (1, '启用'),
        (0, '禁用'),
    ]

    name = models.CharField('角色名称', max_length=64, unique=True)
    code = models.CharField('角色代码', max_length=64, unique=True)
    description = models.CharField('角色描述', max_length=256, null=True, blank=True)
    status = models.SmallIntegerField('状态', choices=STATUS_CHOICES, default=1)
    sort_order = models.IntegerField('排序', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'role'
        verbose_name = '角色'
        verbose_name_plural = verbose_name
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name


class Permission(models.Model):
    """权限表"""

    STATUS_CHOICES = [
        (1, '启用'),
        (0, '禁用'),
    ]

    name = models.CharField('权限名称', max_length=64)
    codename = models.CharField('权限标识', max_length=128, unique=True)
    module = models.CharField('所属模块', max_length=64, null=True, blank=True)
    description = models.CharField('权限描述', max_length=256, null=True, blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='children',
        verbose_name='父权限'
    )
    sort_order = models.IntegerField('排序', default=0)
    status = models.SmallIntegerField('状态', choices=STATUS_CHOICES, default=1)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'permission'
        verbose_name = '权限'
        verbose_name_plural = verbose_name
        ordering = ['module', 'sort_order', 'id']

    def __str__(self):
        return f"{self.module}-{self.name}" if self.module else self.name


class AccountRole(models.Model):
    """账户角色关联表"""

    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name='account_roles',
        verbose_name='账户'
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='role_accounts',
        verbose_name='角色'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'account_role'
        verbose_name = '账户角色'
        verbose_name_plural = verbose_name
        unique_together = [['account', 'role']]

    def __str__(self):
        return f"{self.account.account_name} - {self.role.name}"


class RolePermission(models.Model):
    """角色权限关联表"""

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='role_permissions',
        verbose_name='角色'
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name='permission_roles',
        verbose_name='权限'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'role_permission'
        verbose_name = '角色权限'
        verbose_name_plural = verbose_name
        unique_together = [['role', 'permission']]

    def __str__(self):
        return f"{self.role.name} - {self.permission.codename}"


class AccountOperationLog(models.Model):
    """操作日志表"""

    ACTION_CHOICES = [
        ('create', '新增'),
        ('update', '更新'),
        ('delete', '删除'),
        ('read', '查询'),
        ('login', '登录'),
        ('logout', '登出'),
    ]

    RESULT_CHOICES = [
        ('success', '成功'),
        ('fail', '失败'),
    ]

    account = models.ForeignKey(
        Account,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='operation_logs',
        verbose_name='操作账户'
    )
    account_name = models.CharField('账户名', max_length=64, null=True, blank=True)
    module = models.CharField('模块', max_length=64, null=True, blank=True)
    action = models.CharField('操作', max_length=64, choices=ACTION_CHOICES, null=True, blank=True)
    target_type = models.CharField('对象类型', max_length=64, null=True, blank=True)
    target_id = models.CharField('对象ID', max_length=128, null=True, blank=True)
    target_name = models.CharField('对象名称', max_length=256, null=True, blank=True)
    method = models.CharField('请求方法', max_length=16, null=True, blank=True)
    url = models.CharField('请求URL', max_length=512, null=True, blank=True)
    params = models.JSONField('请求参数', null=True, blank=True)
    ip = models.GenericIPAddressField('IP地址', null=True, blank=True)
    user_agent = models.CharField('User-Agent', max_length=512, null=True, blank=True)
    result = models.CharField('结果', max_length=16, choices=RESULT_CHOICES, null=True, blank=True)
    error_msg = models.TextField('错误信息', null=True, blank=True)
    duration_ms = models.IntegerField('耗时ms', null=True, blank=True)
    created_at = models.DateTimeField('操作时间', auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'account_operation_log'
        verbose_name = '操作日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['module', 'action']),
            models.Index(fields=['target_type', 'target_id']),
        ]

    def __str__(self):
        return f"{self.account_name} {self.action} {self.target_type} at {self.created_at}"


class Config(models.Model):
    """系统配置表"""

    TYPE_CHOICES = [
        ('string', '字符串'),
        ('number', '数字'),
        ('boolean', '布尔值'),
        ('json', 'JSON'),
    ]

    group = models.CharField('配置分组', max_length=64, db_index=True)
    key = models.CharField('配置键', max_length=128)
    value = models.TextField('配置值', null=True, blank=True)
    name = models.CharField('配置名称', max_length=256, null=True, blank=True)
    description = models.CharField('描述', max_length=512, null=True, blank=True)
    type = models.CharField('类型', max_length=32, choices=TYPE_CHOICES, default='string')
    options = models.JSONField('可选值', null=True, blank=True)
    is_public = models.BooleanField('公开配置', default=False)
    sort_order = models.IntegerField('排序', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'account_config'
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name
        unique_together = [['group', 'key']]
        ordering = ['group', 'sort_order', 'id']

    def __str__(self):
        return f"{self.group}.{self.key}"

    @classmethod
    def get_value(cls, group, key, default=None):
        """获取配置值"""
        try:
            config = cls.objects.get(group=group, key=key)
            if config.type == 'boolean':
                return config.value.lower() in ('true', '1', 'yes')
            elif config.type == 'number':
                return float(config.value) if config.value else default
            elif config.type == 'json':
                import json
                return json.loads(config.value) if config.value else default
            return config.value or default
        except cls.DoesNotExist:
            return default

    @classmethod
    def set_value(cls, group, key, value):
        """设置配置值"""
        from django.db import transaction
        with transaction.atomic():
            config, _ = cls.objects.select_for_update().get_or_create(
                group=group,
                key=key,
                defaults={'value': str(value) if value is not None else ''}
            )
            config.value = str(value) if value is not None else ''
            config.save()
