# apps package
# 注意：这里不再导入 celery_app，因为在 gunicorn 环境下导入 celery 会触发
# Django models 加载，但此时 Django 还未初始化。如果需要使用 celery_app，
# 请在 django.setup() 之后导入。
__all__ = ()
