# -*- coding: utf-8 -*-
"""
日期时间工具函数
"""
from datetime import datetime, timedelta, timezone
from typing import Optional


def now() -> datetime:
    """获取当前时间（带时区）"""
    return datetime.now(timezone.utc)


def now_local() -> datetime:
    """获取当前本地时间"""
    return datetime.now()


def format_datetime(dt: datetime, fmt: str = '%Y-%m-%d %H:%M:%S') -> str:
    """格式化日期时间为字符串"""
    if dt is None:
        return ''
    return dt.strftime(fmt)


def format_date(dt: datetime, fmt: str = '%Y-%m-%d') -> str:
    """格式化日期为字符串"""
    if dt is None:
        return ''
    return dt.strftime(fmt)


def parse_datetime(dt_str: str, fmt: str = '%Y-%m-%d %H:%M:%S') -> Optional[datetime]:
    """解析字符串为日期时间"""
    try:
        return datetime.strptime(dt_str, fmt)
    except (ValueError, TypeError):
        return None


def parse_date(date_str: str, fmt: str = '%Y-%m-%d') -> Optional[datetime]:
    """解析字符串为日期"""
    return parse_datetime(date_str, fmt)


def add_days(dt: datetime, days: int) -> datetime:
    """日期加天数"""
    return dt + timedelta(days=days)


def add_hours(dt: datetime, hours: int) -> datetime:
    """日期加小时"""
    return dt + timedelta(hours=hours)


def get_date_range(start: datetime, end: datetime) -> list:
    """获取日期范围内的所有日期"""
    delta = end - start
    return [start + timedelta(days=i) for i in range(delta.days + 1)]
