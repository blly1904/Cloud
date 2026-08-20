"""
Celery 配置文件
"""
import os
from celery import Celery

# 设置默认Django settings模块
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "v1.settings")

app = Celery("Cloud")

# 从Django settings加载配置
app.config_from_object("django.conf:settings", namespace="CELERY")

# 自动发现tasks（对 v1 project 包无效，仅扫 installed_apps）
app.autodiscover_tasks()


# v1 是 project 包而不是 installed app，autodiscover_tasks() 默认扫描逻辑
# 不会进入 v1.tasks.*，导致 @shared_task 任务未注册到当前 app，
# Beat 派发后 Worker 报 NotRegistered 丢弃任务。
# 这里显式 import 所有 tasks 子模块，确保 @shared_task 被注册。
# 使用单独函数 + try，避免 Worker 启动时 import 阶段触发模型加载冲突。
def _register_celery_tasks():
    try:
        from django.apps import apps as django_apps
        if not django_apps.ready:
            import django
            django.setup()
    except Exception:
        # 若调用方已经 setup 过，django.apps 可直接访问
        pass

    for _module_name in _CELERY_TASK_MODULES:
        __import__(_module_name)


_CELERY_TASK_MODULES = [
    "v1.tasks.certificate_tasks",
    "v1.tasks.service_tasks",
    "v1.tasks.instance_tasks",
    # 其他含 @shared_task 的 tasks 模块继续在此追加
]

# 仅在非 gunicorn 环境下（如直接运行 celery worker）才在模块加载时注册任务
# gunicorn 环境下通过 on_starting 钩子注册
import os
import sys
# 检查是否在 gunicorn 进程中（通过检查调用栈）
_in_gunicorn = "gunicorn" in os.environ.get("RUN_MAIN", "") or any(
    "gunicorn" in arg for arg in sys.argv
)
if not _in_gunicorn:
    _register_celery_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f"Request: {self.request!r}")