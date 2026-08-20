# -*- coding: utf-8 -*-
"""
Redis 缓存管理
提供 Redis 连接和常用缓存操作
"""
import json
from typing import Any, Optional
from django.core.cache import cache

DEFAULT_TIMEOUT = 60 * 60 * 24  # 24 小时


def get_cache(key: str) -> Optional[Any]:
    """获取缓存"""
    value = cache.get(key)
    if value is None:
        return None
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return value


def set_cache(key: str, value: Any, timeout: int = DEFAULT_TIMEOUT) -> bool:
    """设置缓存"""
    try:
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        return cache.set(key, value, timeout)
    except Exception:
        return False


def delete_cache(key: str) -> bool:
    """删除缓存"""
    return cache.delete(key)


def clear_cache_pattern(pattern: str) -> int:
    """清除匹配模式的所有缓存（需 Redis 支持）"""
    from django_redis import get_redis_connection
    try:
        redis_conn = get_redis_connection('default')
        keys = redis_conn.keys(pattern)
        if keys:
            return redis_conn.delete(*keys)
        return 0
    except Exception:
        return 0


def increment_cache(key: str, delta: int = 1) -> int:
    """递增缓存值"""
    return cache.incr(key, delta)


def decrement_cache(key: str, delta: int = 1) -> int:
    """递减缓存值"""
    return cache.decr(key, delta)
