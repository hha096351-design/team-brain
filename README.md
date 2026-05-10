# 智慧大脑 TeamBrain v2.0

> AI 驱动的团队协作 Agent - Web 版

## 功能特性

- 🤖 **智能任务分配**：AI 分析任务并自动分配给合适的成员
- 📊 **进度跟踪**：实时跟踪任务进度，自动生成报告
- 🌐 **Web 界面**：聊天、任务看板、知识库、成果提交
- 🔐 **用户认证**：账号密码登录，角色权限管理
- 📚 **知识库系统**：公共知识库 + 个人知识库
- ✅ **成果审核**：AI 初审 + 人工复核
- 🧠 **持久记忆**：记住团队成员技能和历史任务

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境

```bash
cp .env.example .env
# 编辑 .env 填写 DEEPSEEK_API_KEY
```

### 3. 初始化数据库

```bash
python scripts/init_db.py
```

### 4. 启动服务

```bash
python start.py
```

服务启动后访问 http://localhost:8080

默认管理员账号：`admin` / `admin123`

## 页面说明

| 页面 | 路径 | 说明 |
|------|------|------|
| 登录 | /login | 用户登录页面 |
| 聊天 | / | 与 AI 助手对话 |
| 任务看板 | /dashboard | 查看和管理任务 |
| 知识库 | /knowledge | 管理公共/个人知识库 |
| 成果提交 | /submissions | 提交和审核成果 |
| 设置 | /settings | 修改密码等 |
| 用户管理 | /admin/users | 管理员专用 |

## 项目结构

```
team-brain/
├── agent/                          # Agent 核心
│   ├── config/                     # 配置管理
│   ├── runtime/                    # 运行时
│   └── workspace/                  # 工作区
├── app/                            # 应用
│   ├── api_auth.py                 # 认证 API
│   ├── api_tasks.py                # 任务 API
│   ├── api_knowledge.py            # 知识库 API
│   ├── api_submissions.py          # 成果提交 API
│   ├── auth.py                     # 认证模块
│   └── db/                         # 数据库
├── gateway/                        # 网关
│   ├── server.py                   # 服务器
│   ├── router.py                   # 消息路由
│   └── channels/                   # 通道
├── web/                            # Web 界面
│   ├── routes.py                   # 路由
│   └── templates/                  # 模板
├── data/                           # 数据目录
├── config.yaml                     # 配置文件
├── Dockerfile                      # Docker 配置
├── docker-compose.yml              # Docker Compose
└── DEPLOY.md                       # 部署指南
```

## Docker 部署

```bash
docker-compose up -d
```

详见 [DEPLOY.md](DEPLOY.md)

## 许可证

MIT License
