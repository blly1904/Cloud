# -*- coding: utf-8 -*-
"""
动态定时任务调度器
"""
import importlib
import logging
import os
import signal
import threading
import time
import traceback
from contextvars import ContextVar
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from django.utils import timezone

logger = logging.getLogger(__name__)

_scheduler: Optional[BackgroundScheduler] = None
_started = False
_lock = threading.Lock()
_scheduler_pid_file = '/tmp/cloud_scheduler.pid'

# 上下文变量：在当前执行线程中传递 log 主记录 ID
_current_log_id: ContextVar[Optional[int]] = ContextVar('current_log_id', default=None)


def _signal_reload_handler(signum, frame):
    """信号处理：收到信号后重新加载所有任务"""
    global _scheduler
    if _scheduler is None:
        return
    logger.info('收到信号 %s，开始重新加载任务...', signum)
    from v1.tasks.dynamic_scheduler import sync_from_db
    sync_from_db()
    logger.info('任务重新加载完成')


def log_info(message: str):
    """在当前任务上下文中记录 INFO 日志"""
    _log_entry('INFO', message)


def log_warning(message: str):
    """在当前任务上下文中记录 WARNING 日志"""
    _log_entry('WARNING', message)


def log_error(message: str):
    """在当前任务上下文中记录 ERROR 日志"""
    _log_entry('ERROR', message)


def log_debug(message: str):
    """在当前任务上下文中记录 DEBUG 日志"""
    _log_entry('DEBUG', message)


def _log_entry(level: str, message: str):
    """写入一条明细日志到数据库"""
    log_id = _current_log_id.get()
    if log_id is None:
        return
    try:
        from v1.models.task import ScheduledTaskLogEntry
        ScheduledTaskLogEntry.objects.create(log_id=log_id, level=level, message=message)
    except Exception:
        pass  # 日志写入失败不影响主流程


class _DBSessionLogHandler(logging.Handler):
    """将 logger 输出重定向写入 ScheduledTaskLogEntry 的 Handler"""

    def emit(self, record: logging.LogRecord):
        log_id = _current_log_id.get()
        if log_id is None:
            return
        try:
            from v1.models.task import ScheduledTaskLogEntry
            level_map = {
                'DEBUG': 'DEBUG',
                'INFO': 'INFO',
                'WARNING': 'WARNING',
                'ERROR': 'ERROR',
                'CRITICAL': 'ERROR',
            }
            ScheduledTaskLogEntry.objects.create(
                log_id=log_id,
                level=level_map.get(record.levelname, 'INFO'),
                message=record.getMessage(),
            )
        except Exception:
            pass


_db_handler: Optional[_DBSessionLogHandler] = None


def _get_db_handler() -> _DBSessionLogHandler:
    global _db_handler
    if _db_handler is None:
        _db_handler = _DBSessionLogHandler()
    return _db_handler

# 新增代码任务时，在此注册即可自动同步到数据库，无需手动在界面添加
REGISTERED_TASKS: dict = {

}


CELERY_REGISTERED_TASKS: dict = {
    # ---------- 数据库实例类 ----------
    'v1.tasks.instance_tasks.probe_all_instances': {
        'name': '实例存活探测-全部',
        'description': '每 5 分钟探测所有实例端口可达性（Celery Worker）',
    },
    'v1.tasks.instance_tasks.rotate_instance_passwords': {
        'name': '实例账号密码轮换',
        'description': '每 12 小时随机轮换所有实例账号密码（Celery Worker）',
    },
    'v1.tasks.instance_tasks.generate_daily_instance_stats': {
        'name': '实例日统计',
        'description': '每天 00:00 按部门/集群维度统计实例数量（Celery Worker）',
    },
    # ---------- 服务类 ----------
    'v1.tasks.service_tasks.scheduled_health_check': {
        'name': '服务健康',
        'description': '每 1 小时主动巡检所有启用服务并写入日志（Celery Worker）',
    },
    'v1.tasks.service_tasks.reset_service_tokens': {
        'name': '服务 Token 重置',
        'description': '每 8 小时重置所有启用服务的巡检 Token（Celery Worker）',
    },
    'v1.tasks.service_tasks.calculate_health_stats': {
        'name': '服务健康率日统计',
        'description': '每天 00:00 统计昨天的健康率到 ServiceHealthStats（Celery Worker）',
    },
    # ---------- 证书类 ----------
    'v1.tasks.certificate_tasks.check_certificate_renewal': {
        'name': '证书续签检查',
        'description': '每 8 小时检查 30 天内即将过期证书并触发续签（Celery Worker）',
    },
    'v1.tasks.certificate_tasks.verify_all_certificates': {
        'name': '证书批量验证',
        'description': '每小时批量验证所有证书可用性（Celery Worker）',
    },
    'v1.tasks.certificate_tasks.generate_daily_certificate_stats': {
        'name': '证书日统计',
        'description': '每天 00:00 按业务线分档统计当日证书分布（Celery Worker）',
    },
}


def _load_callable(task_key: str):
    """根据 task_key 动态加载可调用对象，支持普通函数和类方法。"""
    if '.' not in task_key:
        raise ValueError(f'task_key 必须包含模块路径: {task_key}')

    parts = task_key.rsplit('.', 1)
    if len(parts) == 2:
        module_path, attr_name = parts
    else:
        raise ValueError(f'task_key 格式无效: {task_key}')

    module = importlib.import_module(module_path)
    return getattr(module, attr_name)


def _build_trigger(task):
    """根据任务配置构建 apscheduler 触发器。"""
    if task.interval_seconds and task.interval_seconds > 0:
        return IntervalTrigger(seconds=task.interval_seconds)
    if task.cron_expression:
        return CronTrigger.from_crontab(task.cron_expression)
    raise ValueError(f'任务 {task.name} 既没有 interval_seconds 也没有 cron_expression')


def _make_wrapper(task_key: str, record_id: int):
    """生成任务执行包装器，自动更新数据库中的执行状态和日志。"""

    def wrapper():
        from v1.models.task import ScheduledTask, ScheduledTaskLog

        try:
            task = ScheduledTask.objects.get(pk=record_id, is_deleted=False)
        except ScheduledTask.DoesNotExist:
            logger.warning('任务记录 %s 不存在，跳过执行', record_id)
            return

        start_time = time.time()
        task.last_run_at = timezone.now()
        task.last_run_status = 'running'
        task.last_run_message = ''
        task.save(update_fields=['last_run_at', 'last_run_status', 'updated_at'])

        log = ScheduledTaskLog.objects.create(
            task=task,
            status='running',
            message='',
        )

        # 将当前 log_id 注入上下文，注册 DB handler
        token = _current_log_id.set(log.id)
        task_logger = logging.getLogger('v1.tasks')
        aps_logger = logging.getLogger('apscheduler')
        db_handler = _get_db_handler()
        task_logger.addHandler(db_handler)
        aps_logger.addHandler(db_handler)

        log_info(f'任务开始执行（{task.name}）')

        try:
            func = _load_callable(task_key)
            result = func()
            status = 'success'
            msg = str(result)[:2000] if result else ''
            log_info(f'任务执行完成，返回值: {msg or "(无)"}')
        except Exception as exc:
            status = 'failed'
            msg = (
                f'{type(exc).__name__}: {exc}\n'
                f'{traceback.format_exc()}'
            )
            log_error(f'任务执行异常: {exc}')
            logger.exception('定时任务 %s 执行失败', task.name)
        finally:
            log_info(f'任务执行结束，状态: {status}')
            _current_log_id.reset(token)
            task_logger.removeHandler(db_handler)
            aps_logger.removeHandler(db_handler)

            duration = int(time.time() - start_time)
            task.last_run_status = status
            task.last_run_message = msg[:2000]
            task.last_run_duration = duration
            task.run_count += 1
            task.save(update_fields=[
                'last_run_status',
                'last_run_message',
                'last_run_duration',
                'run_count',
                'updated_at',
            ])
            log.status = status
            log.duration = duration
            log.message = msg[:2000]
            log.save(update_fields=['status', 'duration', 'message'])

    return wrapper


def add_job(task):
    """将任务添加到 apscheduler。"""
    global _scheduler
    if _scheduler is None:
        return

    job_id = f'dyn_{task.pk}'
    if _scheduler.get_job(job_id):
        _scheduler.remove_job(job_id)

    if not task.is_enabled or task.is_deleted:
        return

    try:
        trigger = _build_trigger(task)
        wrapped = _make_wrapper(task.task_key, task.pk)
        _scheduler.add_job(
            wrapped,
            trigger=trigger,
            id=job_id,
            name=task.name,
            max_instances=1,
            replace_existing=True,
            misfire_grace_time=60,
        )
        logger.info('任务已注册到调度器: %s (%s)', task.name, task.task_key)
    except Exception as exc:
        logger.error('注册任务 %s 失败: %s', task.name, exc)


def remove_job(task_pk: int):
    """从 apscheduler 移除任务。"""
    global _scheduler
    if _scheduler is None:
        return

    job_id = f'dyn_{task_pk}'
    if _scheduler.get_job(job_id):
        _scheduler.remove_job(job_id)
        logger.info('任务已从调度器移除: pk=%s', task_pk)


def sync_from_db():
    """
    """
    from v1.models.task import ScheduledTask

    known_keys: set[str] = set(REGISTERED_TASKS.keys()) | set(CELERY_REGISTERED_TASKS.keys())

    try:
        # 2. 反向清理：代码已删除 + 数据库从未跑过 → 自动软删
        stale_qs = ScheduledTask.objects.filter(
            is_deleted=False,
            run_count=0,
        ).exclude(task_key__in=known_keys)
        stale_ids = list(stale_qs.values_list('id', flat=True))
        if stale_ids:
            stale_count = stale_qs.update(is_deleted=True, is_enabled=False)
            logger.info(
                '自动清理 %d 条僵尸任务（代码已移除且从未执行过），id=%s',
                stale_count, stale_ids,
            )

        # 3. 反向恢复：代码里又出现了 + 数据库里被标了 is_deleted → 复活
        revived_count = ScheduledTask.objects.filter(
            is_deleted=True,
            task_key__in=known_keys,
        ).update(is_deleted=False)
        if revived_count:
            logger.info('自动恢复 %d 条被软删的任务（代码里重新出现）', revived_count)

        # 4. 正向新增：scheduler 模式
        for task_key, cfg in REGISTERED_TASKS.items():
            if not ScheduledTask.objects.filter(task_key=task_key).exists():
                ScheduledTask.objects.create(
                    name=cfg['name'],
                    task_key=task_key,
                    interval_seconds=cfg.get('interval_seconds', 0),
                    cron_expression=cfg.get('cron_expression', ''),
                    description=cfg.get('description', ''),
                    is_enabled=True,
                    is_deleted=False,
                    schedule_mode='scheduler',
                )
                logger.info('已同步代码任务到数据库: %s (%s)', cfg['name'], task_key)

        # 4. 正向新增：celery 模式
        for task_key, cfg in CELERY_REGISTERED_TASKS.items():
            if not ScheduledTask.objects.filter(task_key=task_key).exists():
                ScheduledTask.objects.create(
                    name=cfg['name'],
                    task_key=task_key,
                    interval_seconds=0,
                    cron_expression='',
                    description=cfg.get('description', ''),
                    is_enabled=True,
                    is_deleted=False,
                    schedule_mode='celery',
                )
                logger.info('已同步 Celery 任务到数据库: %s (%s)', cfg['name'], task_key)

        # 5. 把所有未删除的 scheduler 模式任务注册到 apscheduler
        tasks = ScheduledTask.objects.filter(is_deleted=False)
        for task in tasks:
            # celery 模式的任务不由 apscheduler 调度，由 Celery Beat 控制
            if task.schedule_mode == 'celery':
                continue
            add_job(task)
    except Exception as e:
        # 数据库未就绪时跳过（如迁移阶段）
        logger.warning('调度器同步跳过: %s', e)


def start_scheduler():
    """启动调度器（幂等，每个进程只执行一次）。"""
    global _scheduler, _started

    with _lock:
        if _started:
            return
        _started = True

    # 注册信号处理器（只在主进程中生效）
    signal.signal(signal.SIGUSR1, _signal_reload_handler)

    _scheduler = BackgroundScheduler(timezone='Asia/Shanghai', job_defaults={
        'coalesce': True,
        'max_instances': 1,
        'misfire_grace_time': 60,
    })

    sync_from_db()

    _scheduler.start()
    logger.info('动态定时任务调度器已启动，共加载 %s 个任务', _scheduler.get_jobs().__len__())

    # 写入 PID 文件，供 notify_reload 使用
    try:
        os.makedirs(os.path.dirname(_scheduler_pid_file), exist_ok=True)
        with open(_scheduler_pid_file, 'w') as f:
            f.write(str(os.getpid()))
        logger.info('调度器 PID 已写入 %s', _scheduler_pid_file)
    except Exception as e:
        logger.warning('写入调度器 PID 文件失败: %s', e)


def notify_reload():
    """通知调度器重新加载任务（通过信号发送给 master 进程，或直接重载）"""
    pid_file = _scheduler_pid_file
    if not os.path.exists(pid_file):
        logger.warning('调度器 PID 文件不存在，直接重载')
        sync_from_db()
        return

    try:
        with open(pid_file, 'r') as f:
            pid = int(f.read().strip())
        os.kill(pid, signal.SIGUSR1)
        logger.info('已发送重载信号给调度器进程 PID=%s', pid)
    except (ValueError, IOError, OSError) as e:
        logger.error('发送重载信号失败: %s，尝试直接重载', e)
        sync_from_db()


def run_job_now(task_key: str):
    """手动立即执行指定任务（不经过调度器）。"""
    func = _load_callable(task_key)
    return func()


def run_job_now_with_log(task_id: int, task_key: str, run_kwargs: dict | None = None):
    """
    手动触发任务执行。
    """
    from v1.models.task import ScheduledTask

    try:
        task = ScheduledTask.objects.get(pk=task_id, is_deleted=False)
    except ScheduledTask.DoesNotExist:
        logger.warning('手动触发失败，任务记录 %s 不存在', task_id)
        return None

    # scheduler 模式：task_key 是普通 Python 函数，不是 Celery 任务，
    # 强行 app.send_task 会导致 Worker 报 NotRegistered。
    # 改为本进程同步执行 + 写日志。
    if task.schedule_mode == 'scheduler':
        logger.info('scheduler 模式任务，同步执行: %s', task_key)
        result = _run_job_now_with_log_sync(task_id, task_key, run_kwargs)
        return {
            'mode': 'sync',
            'dispatched': False,
            'executed': True,
            'task_key': task_key,
            'result': result,
        }

    # celery 模式
    celery_task_name = task_key
    try:
        from v1.celery import app
        send_kwargs = dict(run_kwargs) if run_kwargs else {}
        app.send_task(
            celery_task_name,
            kwargs=send_kwargs,
            headers={'is_manual': True},
        )
        logger.info('已通过 Celery 触发任务(手动): %s, kwargs=%s', celery_task_name, send_kwargs)
        return {
            'mode': 'celery',
            'dispatched': True,
            'executed': False,
            'task_key': celery_task_name,
            'kwargs': send_kwargs,
        }
    except Exception as exc:
        # Celery broker 不可用时降级为同步执行
        logger.exception('Celery 触发失败，降级为同步执行: %s', exc)
        result = _run_job_now_with_log_sync(task_id, task_key, run_kwargs)
        return {
            'mode': 'sync_fallback',
            'dispatched': False,
            'executed': True,
            'task_key': task_key,
            'result': result,
        }


def _run_job_now_with_log_sync(task_id: int, task_key: str, run_kwargs: dict | None = None):
    """手动执行任务并记录日志（同步降级路径，trigger_type=manual）。"""
    from v1.models.task import ScheduledTask, ScheduledTaskLog

    start_time = time.time()
    task = None
    try:
        task = ScheduledTask.objects.get(pk=task_id, is_deleted=False)
    except ScheduledTask.DoesNotExist:
        logger.warning('手动执行失败，任务记录 %s 不存在', task_id)
        return None

    log = ScheduledTaskLog.objects.create(
        task=task,
        status='running',
        message='',
        trigger_type='manual',
    )

    token = _current_log_id.set(log.id)
    task_logger = logging.getLogger('v1.tasks')
    aps_logger = logging.getLogger('apscheduler')
    db_handler = _get_db_handler()
    task_logger.addHandler(db_handler)
    aps_logger.addHandler(db_handler)

    log_info(f'手动执行开始（{task.name}）')

    try:
        func = _load_callable(task_key)
        # 兼容带参任务（如 probe_single_instance(instance_id)）
        result = func(**(run_kwargs or {}))
        status = 'success'
        msg = str(result)[:2000] if result else ''
        log_info(f'任务执行完成，返回值: {msg or "(无)"}')
    except Exception as exc:
        status = 'failed'
        msg = (
            f'{type(exc).__name__}: {exc}\n'
            f'{traceback.format_exc()}'
        )
        log_error(f'任务执行异常: {exc}')
        logger.exception('手动执行任务 %s 失败', task.name)
    finally:
        log_info(f'手动执行结束，状态: {status}')
        _current_log_id.reset(token)
        task_logger.removeHandler(db_handler)
        aps_logger.removeHandler(db_handler)

        duration = int(time.time() - start_time)
        task.last_run_status = status
        task.last_run_message = msg[:2000]
        task.last_run_duration = duration
        task.last_run_at = timezone.now()
        task.run_count += 1
        task.save(update_fields=[
            'last_run_status', 'last_run_message', 'last_run_duration',
            'last_run_at', 'run_count', 'updated_at',
        ])
        log.status = status
        log.duration = duration
        log.message = msg[:2000]
        log.save(update_fields=['status', 'duration', 'message'])


def get_scheduler():
    return _scheduler


def execute_celery_task(task_key: str, func, *args, **kwargs):
    """
    Celery 任务统一执行入口：执行指定函数并写入 ScheduledTaskLog 日志。
    """
    from celery import current_task
    from v1.models.task import ScheduledTask, ScheduledTaskLog

    # 判断本次执行是「手动触发」还是「Beat 自动派发」
    trigger_type = 'celery'
    try:
        headers = getattr(current_task.request, 'headers', None) or {}
        if headers.get('is_manual') is True:
            trigger_type = 'manual'
    except Exception:
        trigger_type = 'celery'

    start_time = time.time()
    task = None
    try:
        task = ScheduledTask.objects.filter(task_key=task_key, is_deleted=False).first()
    except Exception:
        task = None

    # 检查启/禁用
    if task is not None and not task.is_enabled:
        log = ScheduledTaskLog.objects.create(
            task=task,
            status='success',
            message=f'任务已禁用，跳过执行: {task_key}',
            trigger_type=trigger_type,
            duration=0,
        )
        log_info(f'任务已禁用，跳过执行（{task_key}）')
        return {'skipped': True, 'reason': 'disabled'}

    log = ScheduledTaskLog.objects.create(
        task=task,
        status='running',
        message=f'Celery 任务开始: {task_key}',
        trigger_type=trigger_type,
    )

    token = _current_log_id.set(log.id)
    task_logger = logging.getLogger('v1.tasks')
    celery_logger = logging.getLogger('celery')
    db_handler = _get_db_handler()
    task_logger.addHandler(db_handler)
    celery_logger.addHandler(db_handler)

    log_info(f'Celery 任务开始执行（{task_key}）')

    try:
        result = func(*args, **kwargs)
        status = 'success'
        msg = str(result)[:2000] if result else ''
        log_info(f'任务执行完成，返回值: {msg or "(无)"}')
        return result
    except Exception as exc:
        status = 'failed'
        msg = (
            f'{type(exc).__name__}: {exc}\n'
            f'{traceback.format_exc()}'
        )
        log_error(f'任务执行异常: {exc}')
        logger.exception('Celery 任务 %s 执行失败', task_key)
        raise
    finally:
        # status / msg 在 try/except 中必定赋值；缺失则视为运行失败
        if 'status' not in dir() or 'msg' not in dir():
            status = 'failed'
            msg = msg if 'msg' in dir() else '执行未正常完成'
        log_info(f'任务执行结束，状态: {status}')
        _current_log_id.reset(token)
        task_logger.removeHandler(db_handler)
        celery_logger.removeHandler(db_handler)

        duration = int(time.time() - start_time)
        if task is not None:
            task.last_run_status = status
            task.last_run_message = msg[:2000]
            task.last_run_duration = duration
            task.last_run_at = timezone.now()
            task.run_count += 1
            task.save(update_fields=[
                'last_run_status', 'last_run_message', 'last_run_duration',
                'last_run_at', 'run_count', 'updated_at',
            ])
        log.status = status
        log.duration = duration
        log.message = msg[:2000]
        log.save(update_fields=['status', 'duration', 'message'])
