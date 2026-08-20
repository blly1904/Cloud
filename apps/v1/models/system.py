# -*- coding: utf-8 -*-
"""
系统管理模块 Model
包含：API Key、API调用日志、操作日志、请求指标、系统配置
"""
from django.db import models

from v1.models.base import TimestampModel


class ApiKey(models.Model):
    """API Key 管理表"""

    STATUS_CHOICES = [
        (1, '启用'),
        (0, '禁用'),
    ]

    # 所属组织
    tenant = models.ForeignKey(
        'Tenant', on_delete=models.CASCADE, null=True, blank=True,
        related_name='api_keys', verbose_name='所属组织',
        help_text='为空表示平台全局共享；否则该 Key 仅属于指定组织'
    )

    # 基本信息
    name = models.CharField('名称', max_length=64, help_text='标识调用方')
    api_key = models.CharField('API Key', max_length=64, unique=True, db_index=True)
    secret_key = models.CharField('签名密钥', max_length=128, null=True, blank=True)
    description = models.CharField('描述', max_length=256, null=True, blank=True)

    # 权限配置
    allowed_ips = models.JSONField(
        '允许IP列表', null=True, blank=True,
        help_text='为空则不限制，如 ["192.168.1.1", "10.0.0.0/8"]'
    )
    quota_per_minute = models.IntegerField('每分钟限额', default=100)

    # 状态与时间
    status = models.SmallIntegerField('状态', choices=STATUS_CHOICES, default=1)
    expire_at = models.DateTimeField('过期时间', null=True, blank=True, help_text='为空则永不过期')
    last_used_at = models.DateTimeField('最后使用时间', null=True, blank=True)

    # 审计
    created_by = models.CharField('创建人', max_length=64, null=True, blank=True)

    # 时间戳
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'api_key'
        verbose_name = 'API Key'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.api_key[:8]}...)"

    @classmethod
    def generate_key(cls):
        """生成32位随机Key"""
        import secrets
        return secrets.token_hex(16)

    @classmethod
    def generate_secret(cls):
        """生成32位随机Secret"""
        import secrets
        return secrets.token_hex(16)


class ApiCallLog(models.Model):
    """API 调用日志表"""

    # 关联关系
    api_key = models.ForeignKey(
        ApiKey, on_delete=models.SET_NULL, null=True,
        related_name='call_logs', verbose_name='API Key'
    )
    api_key_name = models.CharField('Key名称', max_length=64, null=True, blank=True)

    # 请求信息
    method = models.CharField('请求方法', max_length=16)
    path = models.CharField('请求路径', max_length=256)
    query_params = models.JSONField('查询参数', null=True, blank=True)
    request_body = models.TextField('请求体', null=True, blank=True, help_text='脱敏处理')
    client_ip = models.GenericIPAddressField('客户端IP', null=True, blank=True)
    user_agent = models.CharField('User-Agent', max_length=512, null=True, blank=True)

    # 响应信息
    response_code = models.IntegerField('响应码', null=True, blank=True)
    response_body = models.TextField('响应体', null=True, blank=True, help_text='截断存储')
    error_message = models.TextField('错误信息', null=True, blank=True)
    duration_ms = models.IntegerField('耗时(ms)', null=True, blank=True)

    # 时间戳
    created_at = models.DateTimeField('调用时间', auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'api_call_log'
        verbose_name = 'API调用日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['api_key', 'created_at']),
            models.Index(fields=['path', 'created_at']),
            models.Index(fields=['response_code', 'created_at']),
        ]

    def __str__(self):
        return f"{self.method} {self.path} - {self.response_code}"


class OperationLog(models.Model):
    """操作日志表"""

    OPERATION_CHOICES = [
        ('create', '创建'),
        ('update', '更新'),
        ('delete', '删除'),
        ('query', '查询'),
        ('export', '导出'),
        ('import', '导入'),
        ('login', '登录'),
        ('logout', '登出'),
        ('other', '其他'),
    ]

    RESULT_CHOICES = [
        ('success', '成功'),
        ('fail', '失败'),
    ]

    # 操作人信息
    account_id = models.BigIntegerField('账户ID', null=True, blank=True, db_index=True)
    account_name = models.CharField('账户名', max_length=64, null=True, blank=True)
    user_type = models.CharField(
        '用户类型', max_length=32, null=True, blank=True,
        help_text='admin=管理员, user=普通用户, api=API调用'
    )
    account_type = models.CharField('账户类型', max_length=32, null=True, blank=True)

    # 操作信息
    module = models.CharField(
        '模块', max_length=64, null=True, blank=True,
        help_text='资产、工单、用户等'
    )
    operation = models.CharField('操作类型', max_length=32, choices=OPERATION_CHOICES, default='other')

    # 操作对象
    target_type = models.CharField(
        '对象类型', max_length=64, null=True, blank=True,
        help_text='如 Asset、Ticket、User'
    )
    target_id = models.CharField(
        '对象ID', max_length=128, null=True, blank=True,
        help_text='操作对象的主键或编号'
    )
    target_name = models.CharField(
        '对象名称', max_length=128, null=True, blank=True,
        help_text='操作对象的名称'
    )
    detail = models.JSONField(
        '详情', null=True, blank=True,
        help_text='操作的具体内容，如 {"before": {}, "after": {}}'
    )
    raw_response = models.TextField(
        '原始响应', null=True, blank=True,
        help_text='完整的原始响应数据（用于调试，按需加载）'
    )

    # 请求信息
    request_ip = models.GenericIPAddressField('请求IP', null=True, blank=True)
    request_method = models.CharField('请求方法', max_length=16, null=True, blank=True)
    request_url = models.CharField('请求URL', max_length=512, null=True, blank=True)
    request_params = models.JSONField('请求参数', null=True, blank=True, help_text='脱敏处理')
    user_agent = models.CharField('User-Agent', max_length=512, null=True, blank=True)

    # 结果信息
    status_code = models.IntegerField('HTTP状态码', null=True, blank=True)
    result = models.CharField('结果', max_length=16, choices=RESULT_CHOICES, default='success')
    error_msg = models.TextField('错误信息', null=True, blank=True)
    duration_ms = models.IntegerField('耗时(ms)', null=True, blank=True)

    # 时间戳
    created_at = models.DateTimeField('操作时间', auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'operation_log'
        verbose_name = '操作日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['account_id', 'created_at']),
            models.Index(fields=['module', 'operation']),
            models.Index(fields=['target_type', 'target_id']),
            models.Index(fields=['result', 'created_at']),
        ]

    def __str__(self):
        return f"{self.account_name or self.account_id} - {self.module} - {self.operation}"


class SystemConfig(models.Model):
    """系统配置表"""

    TYPE_CHOICES = [
        ('string', '字符串'),
        ('number', '数字'),
        ('boolean', '布尔值'),
        ('json', 'JSON'),
        ('text', '多行文本'),
    ]

    GROUP_CHOICES = [
        ('ticket', '工单配置'),
        ('asset', '资产配置'),
        ('notification', '通知配置'),
        ('system', '系统配置'),
        ('platform', '平台配置'),
        ('other', '其他'),
    ]

    # 所属组织（为空表示全局配置）
    tenant = models.ForeignKey(
        'Tenant', on_delete=models.CASCADE, null=True, blank=True,
        related_name='system_configs', verbose_name='所属组织',
        help_text='为空表示全局配置；否则该配置仅属于指定组织'
    )

    # 基本信息
    key = models.CharField('配置键', max_length=128, db_index=True)
    value = models.TextField('配置值', null=True, blank=True)
    label = models.CharField('显示名称', max_length=128, null=True, blank=True)
    description = models.CharField('描述', max_length=256, null=True, blank=True)
    placeholder = models.CharField('占位提示', max_length=256, null=True, blank=True)

    # 配置类型
    type = models.CharField('类型', max_length=16, choices=TYPE_CHOICES, default='string')
    group = models.CharField('分组', max_length=32, choices=GROUP_CHOICES, default='other')
    options = models.JSONField(
        '选项', null=True, blank=True,
        help_text='下拉选项，如 [{"label": "是", "value": true}]'
    )

    # 标志位
    is_public = models.BooleanField('公开', default=False, help_text='公开的配置前端可读')
    is_system = models.BooleanField('系统内置', default=False, help_text='系统内置配置不可删除')

    # 配置
    sort = models.IntegerField('排序', default=0)

    # 时间戳
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'system_config'
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name
        ordering = ['group', 'sort', 'key']
        constraints = [
            models.UniqueConstraint(
                fields=['tenant', 'key'],
                name='unique_tenant_key',
                condition=models.Q(tenant__isnull=False)
            ),
        ]

    def __str__(self):
        return f"{self.key} = {self.value}"


class RequestMetrics(TimestampModel):
    """请求指标"""
    tenant = models.ForeignKey(
        "Tenant",
        on_delete=models.CASCADE,
        null=True,
        related_name="request_metrics",
        verbose_name="组织"
    )
    user = models.ForeignKey(
        "Account",
        on_delete=models.SET_NULL,
        null=True,
        related_name="request_metrics",
        verbose_name="用户"
    )
    method = models.CharField("请求方法", max_length=10)
    path = models.CharField("请求路径", max_length=255)
    status_code = models.IntegerField("状态码")
    duration_ms = models.FloatField("耗时(毫秒)")

    class Meta:
        db_table = "request_metrics"
        ordering = ["-id"]
        verbose_name = "请求指标"
        verbose_name_plural = "请求指标"
        indexes = [
            models.Index(fields=["tenant", "-created_at"]),
            models.Index(fields=["path", "-created_at"]),
            models.Index(fields=["status_code"]),
        ]
