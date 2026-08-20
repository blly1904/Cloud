# -*- coding: utf-8 -*-
"""
组织上下文管理器
提供请求级别的组织隔离能力
"""
from threading import local

_thread_locals = local()


def set_current_tenant(tenant):
    """设置当前线程的组织"""
    _thread_locals.tenant = tenant


def get_current_tenant():
    """获取当前线程的组织"""
    return getattr(_thread_locals, 'tenant', None)


def set_current_account(account):
    """设置当前线程的系统账户"""
    _thread_locals.account = account


def get_current_account():
    """获取当前线程的系统账户"""
    return getattr(_thread_locals, 'account', None)


class TenantContext:
    """组织上下文管理器，用于 with 语句"""

    def __init__(self, tenant):
        self.tenant = tenant
        self.old_tenant = None

    def __enter__(self):
        self.old_tenant = get_current_tenant()
        set_current_tenant(self.tenant)
        return self.tenant

    def __exit__(self, exc_type, exc_val, exc_tb):
        set_current_tenant(self.old_tenant)
        return False
