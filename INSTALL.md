# 项目初始化

## 快速初始化

```bash
# 1. 安装 uv
pip install uv

# 2. 创建虚拟环境
uv venv .venv --python 3.12

# 3. 激活虚拟环境
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 4. 配置 Git 用户
git config user.name "xin.lei"
git config user.email "blly1904@163.com"

# 5. 安装依赖
uv sync

# 6. 创建 Django 项目
uv add django
django-admin startproject v1 apps

# 7. 创建数据库表
CREATE DATABASE cloud CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 8. 数据迁移
python manage.py migrate
python manage.py makemigrations

#测试环境
ls -la /root/tmp/Cloud/apps/v1/dashboard/frontend/.local/node-v20.19.0-linux-x64-glibc-217/bin/node && export PATH=/root/tmp/Cloud/apps/v1/dashboard/frontend/.local/node-v20.19.0-linux-x64-glibc-217/bin:$PATH && node -v && npm -v && rm -rf node_modules && npm ci && npm run dev -- --host 0.0.0.0 --port 5173

#数据同步
mysqldump -u root -p cloud > db.sql

mysql -u root -p -e ""

mysql -u root -p12345678 -e "USE cloud_dev; SHOW TABLES;"

mysql -u root -p -e "DROP DATABASE IF EXISTS cloud_dev; CREATE DATABASE cloud_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

mysql -u root -p cloud_dev < sql/cloud_dev.sql

mysql -u 用户名 -p

USE cloud;

INSERT INTO 表名 (column1, column2) VALUES (value1, value2);

```
