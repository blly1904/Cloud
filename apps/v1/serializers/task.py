# -*- coding: utf-8 -*-
"""
定时任务调度 - 序列化器
"""
import re
from rest_framework import serializers
from v1.models.task import ScheduledTask, ScheduledTaskLog, ScheduledTaskLogEntry


class ScheduledTaskSerializer(serializers.ModelSerializer):
    """定时任务序列化器"""

    status_badge = serializers.SerializerMethodField()
    schedule_mode_display = serializers.SerializerMethodField()
    schedule_mode_badge = serializers.SerializerMethodField()

    class Meta:
        model = ScheduledTask
        fields = [
            'id',
            'name',
            'task_key',
            'cron_expression',
            'interval_seconds',
            'is_enabled',
            'is_deleted',
            'description',
            'schedule_mode',
            'schedule_mode_display',
            'schedule_mode_badge',
            'last_run_at',
            'last_run_duration',
            'last_run_status',
            'last_run_message',
            'run_count',
            'created_at',
            'updated_at',
            'status_badge',
        ]
        read_only_fields = [
            'schedule_mode',
            'schedule_mode_display',
            'schedule_mode_badge',
            'last_run_at',
            'last_run_duration',
            'last_run_status',
            'last_run_message',
            'run_count',
            'created_at',
            'updated_at',
        ]

    SCHEDULE_MODE_LABEL_MAP = {
        'scheduler': 'apscheduler',
        'celery': 'Celery Beat',
    }

    def get_schedule_mode_display(self, obj):
        return self.SCHEDULE_MODE_LABEL_MAP.get(
            obj.schedule_mode, obj.schedule_mode or 'scheduler',
        )

    def get_schedule_mode_badge(self, obj):
        # 不同调度方式用不同的 theme，前端可据此直接展示
        mode = obj.schedule_mode or 'scheduler'
        badge_map = {
            'scheduler': {'text': 'apscheduler', 'theme': 'primary'},
            'celery': {'text': 'Celery Beat', 'theme': 'warning'},
        }
        return badge_map.get(mode, {'text': mode, 'theme': 'default'})

    def get_status_badge(self, obj):
        status_map = {
            'success': {'text': '成功', 'theme': 'success'},
            'failed': {'text': '失败', 'theme': 'danger'},
            'running': {'text': '执行中', 'theme': 'warning'},
            '': {'text': '未执行', 'theme': 'default'},
        }
        return status_map.get(obj.last_run_status, {'text': '未知', 'theme': 'default'})

    def validate_task_key(self, value):
        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_.]*$', value):
            raise serializers.ValidationError(
                'task_key 格式无效，应为 Python 模块路径格式，如 v1.tasks.example.my_func'
            )
        return value

    def validate_cron_expression(self, value):
        if not value:
            return value
        # 简单校验 cron 表达式格式（5 段）
        parts = value.strip().split()
        if len(parts) == 1 and ',' not in value:
            # 可能是 crontab 格式（空格分隔）
            parts = value.strip().split()
        if len(parts) != 5:
            # 尝试用空格分隔
            parts = value.split()
        if len(parts) != 5:
            raise serializers.ValidationError(
                'cron 表达式格式错误，应为 5 段（分 时 日 月 周），'
                '如 "*/5 * * * *" 或 "0 2 * * *"，当前段数: %s' % len(parts)
            )
        return value

    def validate(self, attrs):
        cron = attrs.get('cron_expression') or (
            self.instance.cron_expression if self.instance else None
        )
        interval = attrs.get('interval_seconds') or (
            self.instance.interval_seconds if self.instance else 0
        )
        if not cron and not interval:
            raise serializers.ValidationError(
                {'interval_seconds': 'interval_seconds 和 cron_expression 至少填写一个'}
            )
        return attrs


class ScheduledTaskCreateSerializer(ScheduledTaskSerializer):
    """创建任务时使用，task_key 唯一性校验"""

    def validate_task_key(self, value):
        value = super().validate_task_key(value)
        if ScheduledTask.objects.filter(task_key=value, is_deleted=False).exists():
            raise serializers.ValidationError('该 task_key 已存在')
        return value


class ScheduledTaskUpdateSerializer(ScheduledTaskSerializer):
    """更新任务时使用"""

    def validate_task_key(self, value):
        value = super().validate_task_key(value)
        exists = ScheduledTask.objects.filter(
            task_key=value,
            is_deleted=False,
        ).exclude(pk=self.instance.pk if self.instance else None).exists()
        if exists:
            raise serializers.ValidationError('该 task_key 已被其他任务使用')
        return value


class ScheduledTaskLogSerializer(serializers.ModelSerializer):
    """定时任务执行日志序列化器"""

    trigger_type_display = serializers.SerializerMethodField()
    trigger_type_badge = serializers.SerializerMethodField()

    TRIGGER_LABEL_MAP = {
        'scheduler': '定时调度',
        'manual': '手动触发',
        'celery': '定时调度',
    }
    TRIGGER_BADGE_MAP = {
        'scheduler': {'text': '定时调度', 'theme': 'primary'},
        'manual': {'text': '手动触发', 'theme': 'success'},
        'celery': {'text': '定时调度', 'theme': 'warning'},
    }

    class Meta:
        model = ScheduledTaskLog
        fields = [
            'id', 'status', 'duration', 'message', 'run_at',
            'trigger_type', 'trigger_type_display', 'trigger_type_badge',
        ]

    def get_trigger_type_display(self, obj):
        return self.TRIGGER_LABEL_MAP.get(obj.trigger_type, obj.trigger_type or '')

    def get_trigger_type_badge(self, obj):
        return self.TRIGGER_BADGE_MAP.get(
            obj.trigger_type, {'text': obj.trigger_type or '', 'theme': 'default'},
        )


class ScheduledTaskLogEntrySerializer(serializers.ModelSerializer):
    """定时任务执行明细日志序列化器"""

    class Meta:
        model = ScheduledTaskLogEntry
        fields = ['id', 'level', 'message', 'created_at']
