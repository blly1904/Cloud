# Gunicorn 多环境配置文件
# 端口从环境变量 BACKEND_PORT 读取（环境变量由 apps/.env/.env.{env} 提供）
# 默认兜底 8000
# 运行方式: gunicorn -c scripts/gunicorn.py v1.wsgi:application

import multiprocessing
import os
import sys

# 获取环境变量
env = os.environ.get('ENVIRONMENT', 'development')
backend_port = os.environ.get('BACKEND_PORT', '8000')

# 各环境进程名（便于 ps 区分）
proc_names = {
    'development': 'cloud-dev',
    'testing':     'cloud-test',
    'production':  'cloud-prod',
}
proc_name = proc_names.get(env, 'cloud-dev')

# 绑定地址（端口从 env 读，兜底8000）
bind = f'0.0.0.0:{backend_port}'

# 工作进程数（建议: CPU核心数 * 2 + 1）
workers = 4

# 工作模式
worker_class = 'sync'

# 超时时间
timeout = 120

# 保持连接时间
keepalive = 5

# 进程名称前缀（已在上面基于 env 计算）
proc_name = proc_names.get(env, 'cloud-dev')

# 日志
log_dirs = {
    'development': '/tmp/logs',
    'testing':     '/tmp/logs',
    'production':  '/var/log/cloud',
}
log_dir = log_dirs.get(env, '/tmp/logs')
os.makedirs(log_dir, exist_ok=True)

accesslog = f'{log_dir}/{proc_name}_access.log'
errorlog = f'{log_dir}/{proc_name}_error.log'
loglevel = 'info'

# 预加载应用
preload_app = True


def on_starting(server):
    """Master 进程启动时初始化 Django 并启动调度器"""
    os.chdir(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'apps'))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'apps'))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'v1.settings')

    import django
    django.setup()

    from v1.tasks.dynamic_scheduler import start_scheduler
    start_scheduler()


def worker_int(worker):
    """Worker 被中断时清理资源"""
    pass
