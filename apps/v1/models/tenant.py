# -*- coding: utf-8 -*-
"""
组织/公司模型
多组织隔离架构的核心：每个组织代表一个公司/客户，数据完全隔离
"""
from django.db import models


class Tenant(models.Model):
    """组织/公司表"""

    STATUS_CHOICES = [
        (1, '启用'),
        (0, '禁用'),
    ]

    # 基本信息
    name = models.CharField('公司名称', max_length=128)
    code = models.CharField('公司编码', max_length=64, unique=True, help_text='唯一标识，用于API等')
    logo = models.URLField('Logo', max_length=512, null=True, blank=True)
    domain = models.CharField('访问域名', max_length=128, null=True, blank=True, help_text='可选，用于多域名场景')
    description = models.TextField('描述', null=True, blank=True)

    # 联系信息
    contact = models.CharField('联系人', max_length=64, null=True, blank=True)
    mobile = models.CharField('联系电话', max_length=32, null=True, blank=True)
    email = models.EmailField('邮箱', null=True, blank=True)

    # 配额与配置
    max_users = models.IntegerField('最大用户数', default=0, help_text='0表示无限制')
    expire_time = models.DateTimeField('到期时间', null=True, blank=True, help_text='为空表示永不到期')
    settings = models.JSONField('配置', default=dict, blank=True)

    # 状态
    status = models.SmallIntegerField('状态', choices=STATUS_CHOICES, default=1)

    # 时间戳
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'tenant'
        verbose_name = '组织'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def is_expired(self):
        """检查是否已过期"""
        if self.expire_time is None:
            return False
        from django.utils import timezone
        return timezone.now() > self.expire_time

    @property
    def is_active(self):
        """检查是否可用（启用且未过期）"""
        return self.status == 1 and not self.is_expired
