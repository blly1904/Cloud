# -*- coding: utf-8 -*-
"""
定时任务调度 - API 接口
"""
import logging
import re

from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample

from v1.models.task import ScheduledTask, ScheduledTaskLog, ScheduledTaskLogEntry
from v1.serializers.task import (
    ScheduledTaskSerializer,
    ScheduledTaskCreateSerializer,
    ScheduledTaskUpdateSerializer,
    ScheduledTaskLogSerializer,
    ScheduledTaskLogEntrySerializer,
)
from v1.tasks.dynamic_scheduler import add_job, remove_job, run_job_now_with_log, notify_reload

logger = logging.getLogger(__name__)


class ScheduledTaskListView(APIView):
    """定时任务列表 + 新增"""

    @extend_schema(
        tags=['定时任务管理'],
        summary='定时任务列表',
        parameters=[
            OpenApiParameter(name='search', description='搜索（任务名称/task_key）'),
            OpenApiParameter(name='is_enabled', description='是否启用（0/1）'),
            OpenApiParameter(name='include_deleted', description='包含已删除（0/1，默认 0）'),
        ],
    )
    def get(self, request):
        search = request.query_params.get('search', '').strip()
        is_enabled = request.query_params.get('is_enabled')
        include_deleted = request.query_params.get('include_deleted') == '1'

        if include_deleted:
            queryset = ScheduledTask.objects.filter(is_deleted=True)
        else:
            queryset = ScheduledTask.objects.filter(is_deleted=False)

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(task_key__icontains=search)
            )
        if is_enabled is not None:
            queryset = queryset.filter(is_enabled=(is_enabled == '1'))

        queryset = queryset.order_by('-created_at')
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        start = (page - 1) * page_size
        end = start + page_size

        total = queryset.count()
        tasks = queryset[start:end]
        serializer = ScheduledTaskSerializer(tasks, many=True)

        return Response({
            'code': 0,
            'msg': 'success',
            'data': {
                'list': serializer.data,
                'total': total,
                'page': page,
                'page_size': page_size,
                'include_deleted': include_deleted,
            },
        })

    @extend_schema(
        tags=['定时任务管理'],
        summary='新增定时任务',
        request=ScheduledTaskCreateSerializer,
        responses={200: {'type': 'object'}},
    )
    def post(self, request):
        serializer = ScheduledTaskCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'code': 1, 'msg': '参数错误', 'errors': serializer.errors}, status=400)

        task = serializer.save()
        notify_reload()

        return Response({
            'code': 0,
            'msg': '创建成功',
            'data': ScheduledTaskSerializer(task).data,
        }, status=201)


class ScheduledTaskDetailView(APIView):
    """定时任务详情 + 编辑 + 删除（软删）"""

    @extend_schema(tags=['定时任务管理'])
    def get(self, request, pk):
        try:
            task = ScheduledTask.objects.get(pk=pk, is_deleted=False)
        except ScheduledTask.DoesNotExist:
            return Response({'code': 1, 'msg': '任务不存在'}, status=404)

        return Response({
            'code': 0,
            'data': ScheduledTaskSerializer(task).data,
        })

    @extend_schema(
        tags=['定时任务管理'],
        summary='更新定时任务',
        request=ScheduledTaskUpdateSerializer,
    )
    def put(self, request, pk):
        try:
            task = ScheduledTask.objects.get(pk=pk, is_deleted=False)
        except ScheduledTask.DoesNotExist:
            return Response({'code': 1, 'msg': '任务不存在'}, status=404)

        serializer = ScheduledTaskUpdateSerializer(task, data=request.data)
        if not serializer.is_valid():
            return Response({'code': 1, 'msg': '参数错误', 'errors': serializer.errors}, status=400)

        task = serializer.save()
        notify_reload()

        return Response({
            'code': 0,
            'msg': '更新成功',
            'data': ScheduledTaskSerializer(task).data,
        })

    @extend_schema(
        tags=['定时任务管理'],
        summary='删除定时任务（软删除）',
    )
    def delete(self, request, pk):
        try:
            task = ScheduledTask.objects.get(pk=pk, is_deleted=False)
        except ScheduledTask.DoesNotExist:
            return Response({'code': 1, 'msg': '任务不存在'}, status=404)

        task.is_deleted = True
        task.is_enabled = False
        task.save(update_fields=['is_deleted', 'is_enabled', 'updated_at'])
        notify_reload()

        return Response({'code': 0, 'msg': '删除成功'})


class ScheduledTaskToggleView(APIView):
    """启用 / 禁用定时任务"""

    @extend_schema(
        tags=['定时任务管理'],
        summary='启用/禁用定时任务',
    )
    def post(self, request, pk):
        try:
            task = ScheduledTask.objects.get(pk=pk, is_deleted=False)
        except ScheduledTask.DoesNotExist:
            return Response({'code': 1, 'msg': '任务不存在'}, status=404)

        task.is_enabled = not task.is_enabled
        task.save(update_fields=['is_enabled', 'updated_at'])
        notify_reload()

        return Response({
            'code': 0,
            'msg': ('启用成功' if task.is_enabled else '禁用成功'),
            'data': {'is_enabled': task.is_enabled},
        })


class ScheduledTaskRestoreView(APIView):
    """恢复已删除的定时任务"""

    @extend_schema(
        tags=['定时任务管理'],
        summary='恢复已删除的定时任务',
    )
    def post(self, request, pk):
        try:
            task = ScheduledTask.objects.get(pk=pk, is_deleted=True)
        except ScheduledTask.DoesNotExist:
            return Response({'code': 1, 'msg': '任务不存在或未删除'}, status=404)

        task.is_deleted = False
        task.save(update_fields=['is_deleted', 'updated_at'])
        notify_reload()

        return Response({'code': 0, 'msg': '恢复成功'})


class ScheduledTaskRunNowView(APIView):
    """手动立即执行定时任务"""

    @extend_schema(
        tags=['定时任务管理'],
        summary='手动立即执行定时任务',
        description='通过 Celery 异步触发任务，立即返回。Celery Worker 会执行并写日志。',
    )
    def post(self, request, pk):
        try:
            task = ScheduledTask.objects.get(pk=pk, is_deleted=False)
        except ScheduledTask.DoesNotExist:
            return Response({'code': 1, 'msg': '任务不存在'}, status=404)

        # 透传前端传来的运行时参数（如 instance_id），没有就不传
        run_kwargs = request.data.get('kwargs') or {}
        if not isinstance(run_kwargs, dict):
            run_kwargs = {}

        result = run_job_now_with_log(task.pk, task.task_key, run_kwargs=run_kwargs)
        if result is None:
            return Response({'code': 1, 'msg': '任务触发失败'}, status=400)

        mode = result.get('mode')
        if mode == 'celery':
            # 异步派发到 Celery Worker，execute_celery_task 会写日志
            return Response({
                'code': 0,
                'msg': '任务已通过 Celery 派发，请稍后刷新查看日志',
            })
        if mode == 'sync':
            # scheduler 模式：本进程同步执行已完成，返回值已落库
            return Response({
                'code': 0,
                'msg': '任务已同步执行（apscheduler 模式），可在日志查看详情',
            })
        if mode == 'sync_fallback':
            # Celery broker 不可用时的同步降级
            return Response({
                'code': 0,
                'msg': '任务已同步执行（Celery 不可用降级），可在日志查看详情',
            })
        # 兜底：旧版本返回结构
        if result.get('dispatched'):
            return Response({
                'code': 0,
                'msg': '任务已通过 Celery 派发，请稍后刷新查看日志',
            })
        return Response({
            'code': 0,
            'msg': '任务已同步执行完成',
        })


class ScheduledTaskLogListView(APIView):
    """定时任务执行日志列表"""

    @extend_schema(
        tags=['定时任务管理'],
        summary='定时任务执行日志列表',
        parameters=[
            OpenApiParameter(name='task_id', description='任务 ID', required=True),
            OpenApiParameter(name='status', description='执行状态（success/failed）'),
            OpenApiParameter(name='page', description='页码（默认 1）'),
            OpenApiParameter(name='page_size', description='每页数量（默认 20）'),
        ],
    )
    def get(self, request):
        task_id = request.query_params.get('task_id')
        if not task_id:
            return Response({'code': 1, 'msg': 'task_id 参数必填'}, status=400)

        try:
            task = ScheduledTask.objects.get(pk=task_id, is_deleted=False)
        except ScheduledTask.DoesNotExist:
            return Response({'code': 1, 'msg': '任务不存在'}, status=404)

        status_filter = request.query_params.get('status')
        queryset = ScheduledTaskLog.objects.filter(task=task)
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        queryset = queryset.order_by('-run_at')
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        start = (page - 1) * page_size
        end = start + page_size

        total = queryset.count()
        logs = queryset[start:end]
        serializer = ScheduledTaskLogSerializer(logs, many=True)

        return Response({
            'code': 0,
            'msg': 'success',
            'data': {
                'list': serializer.data,
                'total': total,
                'page': page,
                'page_size': page_size,
            },
        })


class ScheduledTaskLogEntryListView(APIView):
    """定时任务执行明细日志列表"""

    @extend_schema(
        tags=['定时任务管理'],
        summary='定时任务执行明细日志列表',
        parameters=[
            OpenApiParameter(name='log_id', description='执行日志 ID', required=True),
        ],
    )
    def get(self, request):
        log_id = request.query_params.get('log_id')
        if not log_id:
            return Response({'code': 1, 'msg': 'log_id 参数必填'}, status=400)

        try:
            log = ScheduledTaskLog.objects.get(pk=log_id)
        except ScheduledTaskLog.DoesNotExist:
            return Response({'code': 1, 'msg': '执行日志不存在'}, status=404)

        entries = ScheduledTaskLogEntry.objects.filter(log=log).order_by('created_at')
        serializer = ScheduledTaskLogEntrySerializer(entries, many=True)

        return Response({
            'code': 0,
            'msg': 'success',
            'data': {
                'list': serializer.data,
                'total': entries.count(),
            },
        })


class ScheduledTaskLogBatchDeleteView(APIView):
    """批量删除定时任务执行日志"""

    @extend_schema(
        tags=['定时任务管理'],
        summary='批量删除定时任务执行日志',
        request={'type': 'object', 'properties': {
            'task_id': {'type': 'integer', 'description': '任务 ID（可选，传入则删除该任务所有日志）'},
            'log_ids': {'type': 'array', 'items': {'type': 'integer'}, 'description': '日志 ID 列表（可选）'},
            'days': {'type': 'integer', 'description': '删除多少天前的日志（可选，配合 task_id 使用）'},
        }},
    )
    def post(self, request):
        task_id = request.data.get('task_id')
        log_ids = request.data.get('log_ids', [])
        days = request.data.get('days')

        deleted_count = 0

        if task_id:
            try:
                task = ScheduledTask.objects.get(pk=task_id, is_deleted=False)
            except ScheduledTask.DoesNotExist:
                return Response({'code': 1, 'msg': '任务不存在'}, status=404)

            logs = ScheduledTaskLog.objects.filter(task=task)
            if days and days > 0:
                from datetime import timedelta
                cutoff = timezone.now() - timedelta(days=days)
                logs = logs.filter(run_at__lt=cutoff)
            elif log_ids:
                logs = logs.filter(id__in=log_ids)

            deleted_count, _ = logs.delete()

        elif log_ids:
            deleted_count, _ = ScheduledTaskLog.objects.filter(id__in=log_ids).delete()

        else:
            return Response(
                {'code': 1, 'msg': '请传入 task_id 或 log_ids'},
                status=400,
            )

        return Response({
            'code': 0,
            'msg': f'已删除 {deleted_count} 条日志',
            'data': {'deleted_count': deleted_count},
        })
