# -*- coding: utf-8 -*-
"""
定时任务调度 - 数据模型
"""
from django.db import models

from v1.models.base import BaseModel


class ScheduledTask(BaseModel):
    """
    定时任务配置表
    所有任务由 dynamic_scheduler 动态调度，不在代码中硬编码 scheduler.add_job
    """

    STATUS_CHOICES = [
        ('success', '成功'),
        ('failed', '失败'),
        ('running', '执行中'),
        ('', '未执行'),
    ]

    name = models.CharField('任务名称', max_length=128)
    task_key = models.CharField(
        '任务标识',
        max_length=255,
        unique=True,
        help_text='Python 模块路径格式，如 v1.tasks.xiaolou_tasks.parse_xiaolou_orders_today',
    )
    cron_expression = models.CharField(
        'Cron 表达式',
        max_length=64,
        blank=True,
        null=True,
        help_text='格式: * * * * * (分 时 日 月 周)，留空则使用 interval_minutes',
    )
    interval_seconds = models.IntegerField(
        '间隔秒数',
        default=0,
        help_text='非 0 时优先于 cron_expression，0 则使用 cron',
    )
    is_enabled = models.BooleanField('是否启用', default=True)
    description = models.TextField('任务描述', blank=True, null=True)

    # 执行状态（由 dynamic_scheduler 在每次执行后更新）
    last_run_at = models.DateTimeField('上次执行时间', blank=True, null=True)
    last_run_duration = models.IntegerField('上次执行耗时(秒)', default=0)
    last_run_status = models.CharField(
        '上次状态',
        max_length=16,
        choices=STATUS_CHOICES,
        default='',
    )
    last_run_message = models.TextField('上次执行信息', blank=True, null=True)
    run_count = models.IntegerField('累计执行次数', default=0)
    is_deleted = models.BooleanField('已删除', default=False)
    schedule_mode = models.CharField(
        '调度方式',
        max_length=16,
        choices=[
            ('scheduler', 'apscheduler'),
            ('celery', 'Celery Beat'),
        ],
        default='scheduler',
        help_text='scheduler=由 apscheduler 调度；celery=由 Celery Beat 调度',
    )

    class Meta:
        db_table = 'tencent_scheduled_task'
        verbose_name = '定时任务'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.task_key})'


class ScheduledTaskLog(BaseModel):
    """
    定时任务执行日志表
    """

    STATUS_CHOICES = [
        ('success', '成功'),
        ('failed', '失败'),
        ('running', '执行中'),
    ]

    task = models.ForeignKey(
        ScheduledTask,
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name='所属任务',
        null=True,
        blank=True,
    )
    status = models.CharField(
        '执行状态',
        max_length=16,
        choices=STATUS_CHOICES,
    )
    duration = models.IntegerField('执行耗时(秒)', default=0)
    message = models.TextField('执行信息', blank=True, null=True)
    trigger_type = models.CharField(
        '触发方式',
        max_length=16,
        choices=[
            ('scheduler', '定时调度'),
            ('manual', '手动触发'),
            ('celery', 'Celery Worker'),
        ],
        default='scheduler',
    )
    run_at = models.DateTimeField('执行时间', auto_now_add=True)

    class Meta:
        db_table = 'tencent_scheduled_task_log'
        verbose_name = '定时任务执行日志'
        verbose_name_plural = verbose_name
        ordering = ['-run_at']
        indexes = [
            models.Index(fields=['task', '-run_at']),
            models.Index(fields=['trigger_type', '-run_at']),
        ]

    def __str__(self):
        return f'{self.task.name} - {self.status} @ {self.run_at}'


class ScheduledTaskLogEntry(BaseModel):
    """
    定时任务执行明细日志表
    每条 ScheduledTaskLog 可以有多条明细日志条目，记录任务执行过程中的每一步
    """

    LEVEL_CHOICES = [
        ('DEBUG', '调试'),
        ('INFO', '信息'),
        ('WARNING', '警告'),
        ('ERROR', '错误'),
    ]

    log = models.ForeignKey(
        ScheduledTaskLog,
        on_delete=models.CASCADE,
        related_name='entries',
        verbose_name='所属执行日志',
    )
    level = models.CharField(
        '日志级别',
        max_length=16,
        choices=LEVEL_CHOICES,
        default='INFO',
    )
    message = models.TextField('日志内容')
    created_at = models.DateTimeField('记录时间', auto_now_add=True)

    class Meta:
        db_table = 'tencent_scheduled_task_log_entry'
        verbose_name = '定时任务执行明细日志'
        verbose_name_plural = verbose_name
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['log', 'created_at']),
        ]

    def __str__(self):
        return f'[{self.level}] {self.message[:50]}'
