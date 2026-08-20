# Cloud

## 环境要求

- Python 3.12+
- uv (推荐)

## 快速开始

```bash
# 安装依赖
uv sync

# 激活虚拟环境
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 运行项目
python main.py
```

## 项目结构

```
Cloud/
├── main.py              # 项目入口
├── pyproject.toml       # 项目配置
├── .python-version      # Python 版本
├── .venv/               # 虚拟环境
└── apps/                # Django 应用目录
    └── v1/               # Django 主项目配置
        ├── settings.py  # 项目设置
        ├── urls.py      # URL 路由
        ├── wsgi.py      # WSGI 入口
        ├── asgi.py      # ASGI 入口
        └── manage.py    # Django 管理脚本
```

## Django 开发

```bash
# 激活虚拟环境
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 运行开发服务器
cd apps && python manage.py runserver
```

## License

MIT
