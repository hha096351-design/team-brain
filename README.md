# TeamBrain - 团队AI协作系统

一个以AI代理为核心的团队任务分配与管理系统，通过飞书与团队成员交互，实现智能任务分配、进度追踪和协作管理。

## 功能特性

- 🧠 **智能任务分配**: 主代理分析任务，根据成员技能自动分配
- 👥 **子代理服务**: 每个成员有专属AI助手，解答任务疑问
- 📊 **进度追踪**: 实时汇总任务进度，超时自动提醒
- 💬 **飞书集成**: 通过飞书机器人无缝交互

## 技术栈

- Python 3.11+
- FastAPI
- SQLAlchemy + SQLite
- 飞书 SDK (lark-oapi)
- 支持通义千问 / DeepSeek

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填入你的配置
```

### 3. 初始化团队

```bash
python scripts/init_team.py
```

### 4. 启动服务

```bash
python -m app.main
```

### Docker 部署

```bash
docker-compose up -d
```

## 飞书配置

1. 在飞书开放平台创建自建应用
2. 开启机器人能力
3. 设置事件订阅 URL: `https://your-domain/feishu/webhook`
4. 订阅事件: `im.message.receive_v1`

## 项目结构

```
team-brain/
├── app/
│   ├── feishu/          # 飞书集成
│   ├── agents/          # AI代理
│   ├── core/            # 核心业务逻辑
│   └── db/              # 数据库
├── scripts/             # 初始化脚本
├── data/                # 数据存储
├── config.yaml          # 配置文件
└── .env                 # 环境变量
```

## 使用流程

1. 队长在飞书私聊主代理，描述任务
2. 主代理分析任务，输出分工方案
3. 队长确认后，任务自动分配给各成员
4. 成员与子代理沟通获取详情、提问
5. 完成后通知子代理，主代理更新进度

## License

MIT
