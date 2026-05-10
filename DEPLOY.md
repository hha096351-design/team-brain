# 智慧大脑 TeamBrain - 部署指南

## 快速开始

### 1. 本地运行

```bash
# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python scripts/init_db.py

# 启动服务
python start.py
```

服务启动后访问 http://localhost:8080

### 2. Docker 部署

```bash
# 构建镜像
docker build -t teambrain .

# 运行容器
docker run -d \
  --name teambrain \
  -p 8080:8080 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  --env-file .env \
  teambrain
```

或使用 docker-compose:

```bash
docker-compose up -d
```

## 阿里云轻量应用服务器部署

### 前置条件

1. 一台阿里云轻量应用服务器（推荐 2核4G 或以上）
2. 已安装 Docker 和 Docker Compose
3. 已开放 8080 端口（在轻量应用服务器防火墙中设置）

### 部署步骤

#### 1. 连接服务器

```bash
ssh root@你的服务器IP
```

#### 2. 安装 Docker（如未安装）

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
systemctl start docker
systemctl enable docker

# 安装 docker-compose
apt install docker-compose-plugin
```

#### 3. 上传项目文件

```bash
# 方式一：使用 scp
scp -r D:\智慧大脑\team-brain root@你的服务器IP:/opt/teambrain

# 方式二：使用 git
cd /opt
git clone your-repo-url teambrain
```

#### 4. 配置环境变量

```bash
cd /opt/teambrain
cp .env.example .env
vi .env
```

编辑 .env 文件，填入你的 API Key：

```
DEEPSEEK_API_KEY=sk-your-key-here
JWT_SECRET_KEY=your-random-secret-key
```

#### 5. 启动服务

```bash
docker-compose up -d
```

#### 6. 访问服务

在浏览器中访问: http://你的服务器IP:8080

默认管理员账号:
- 用户名: `admin`
- 密码: `admin123`

**请登录后立即修改密码！**

### 配置域名和 HTTPS（可选）

#### 使用 Nginx 反向代理

安装 Nginx:

```bash
apt install nginx
```

创建配置文件 `/etc/nginx/sites-available/teambrain`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket 支持
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

启用配置:

```bash
ln -s /etc/nginx/sites-available/teambrain /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

#### 使用 Certbot 配置 HTTPS

```bash
apt install certbot python3-certbot-nginx
certbot --nginx -d your-domain.com
```

## 系统功能说明

### 用户角色

- **管理员 (admin)**: 可以管理所有用户、查看所有任务和知识库
- **队长 (captain)**: 可以创建任务、分配任务、审核成果
- **成员 (member)**: 可以查看自己的任务、提交成果、管理个人知识库

### 页面说明

| 页面 | 路径 | 说明 |
|------|------|------|
| 登录 | /login | 用户登录页面 |
| 聊天 | / | 与 AI 助手对话 |
| 任务看板 | /dashboard | 查看和管理任务 |
| 知识库 | /knowledge | 管理公共/个人知识库 |
| 成果提交 | /submissions | 提交和审核成果 |
| 设置 | /settings | 修改密码等 |
| 用户管理 | /admin/users | 管理员专用 |

### API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/auth/login | POST | 用户登录 |
| /api/auth/logout | POST | 用户登出 |
| /api/auth/me | GET | 获取当前用户信息 |
| /api/auth/change-password | POST | 修改密码 |
| /api/auth/users | GET | 获取用户列表（管理员） |
| /api/auth/users | POST | 创建用户（管理员） |
| /api/tasks/ | GET | 获取任务列表 |
| /api/tasks/ | POST | 创建任务 |
| /api/tasks/stats/overview | GET | 任务统计 |
| /api/knowledge/items | GET | 获取知识库条目 |
| /api/knowledge/upload | POST | 上传文件到知识库 |
| /api/submissions/items | GET | 获取提交列表 |
| /api/submissions/{id}/ai-review | POST | 触发 AI 审核 |
| /api/submissions/{id}/human-review | POST | 人工审核 |

## 常见问题

### 忘记管理员密码

直接修改数据库:

```bash
# 进入容器
docker exec -it teambrain python

# 在 Python 中执行
import asyncio
from app.db.database import async_session
from app.db.crud import update_user

async def reset():
    async with async_session() as session:
        await update_user(session, 1, password="new_password")

asyncio.run(reset())
```

### 数据备份

数据存储在 `data/` 目录中:

```bash
# 备份
tar -czf teambrain-backup.tar.gz data/ .env config.yaml

# 恢复
tar -xzf teambrain-backup.tar.gz
```

### 查看日志

```bash
# Docker 日志
docker logs -f teambrain

# 或查看日志文件
tail -f logs/teambrain.log
```
