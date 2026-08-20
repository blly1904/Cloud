# -*- coding: utf-8 -*-
"""
数据库连接管理
提供数据库连接池和查询接口
"""
from django.db import connection


def get_connection():
    """获取数据库连接"""
    return connection


def close_connection():
    """关闭数据库连接"""
    connection.close()


def execute_query(sql: str, params=None):
    """执行查询 SQL"""
    with connection.cursor() as cursor:
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        return cursor.fetchall()


def execute_write(sql: str, params=None):
    """执行写入 SQL"""
    with connection.cursor() as cursor:
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        return cursor.rowcount
