# -*- coding: utf-8 -*-
"""
基础模型类
包含审计字段等公共属性
"""
from django.db import models

# 通用状态选项
STATUS_CHOICES = [
    ("active", "启用"),
    ("inactive", "停用"),
    ("deleted", "已删除"),
]


class BaseModel(models.Model):
    """
    基础模型抽象类
    提供 created_at 和 updated_at 审计字段
    """

    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        abstract = True
        ordering = ['-created_at']


class TimestampModel(models.Model):
    """
    带时间戳的模型
    包含创建时间、更新时间、创建人、更新时间人
    """

    created_by = models.CharField('创建人', max_length=50, blank=True, null=True)
    updated_by = models.CharField('更新人', max_length=50, blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        abstract = True
        ordering = ['-created_at']
