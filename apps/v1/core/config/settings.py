# -*- coding: utf-8 -*-
"""
配置管理模块
集中管理项目配置
"""
import os
from pathlib import Path
from typing import List

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# 安全密钥
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'dev-secret-key-change-in-production')

# 调试模式
DEBUG = os.environ.get('DJANGO_DEBUG', 'True').lower() == 'true'

# 允许的 hosts
ALLOWED_HOSTS: List[str] = os.environ.get('DJANGO_ALLOWED_HOSTS', '*').split(',')


# ========== 数据库配置 ==========
DATABASE_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'port': int(os.environ.get('DB_PORT', 3306)),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'cloud_dev'),
    'charset': 'utf8mb4',
}


# ========== Redis 配置 ==========
REDIS_CONFIG = {
    'host': os.environ.get('REDIS_HOST', 'localhost'),
    'port': int(os.environ.get('REDIS_PORT', 6379)),
    'db': int(os.environ.get('REDIS_DB', 0)),
    'password': os.environ.get('REDIS_PASSWORD', None),
}


# ========== API 配置 ==========
API_CONFIG = {
    'page_size': int(os.environ.get('API_PAGE_SIZE', 20)),
    'max_page_size': int(os.environ.get('API_MAX_PAGE_SIZE', 100)),
    'page_query_param': 'page',
    'page_size_query_param': 'page_size',
}
