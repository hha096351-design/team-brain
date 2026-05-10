# 智慧大脑 Agent 改造计划

> 本文档是 TeamBrain 项目从传统飞书机器人改造为 OpenClaw 风格 Agent 的完整实施指南。
> 任何 Agent 或开发者都可以根据本文档继续完成改造工作。

---

## 目录

- [1. 项目概述](#1-项目概述)
- [2. 改造目标](#2-改造目标)
- [3. 技术栈](#3-技术栈)
- [4. 新目录结构](#4-新目录结构)
- [5. 阶段一：核心架构搭建](#5-阶段一核心架构搭建)
- [6. 阶段二：Agent 运行时](#6-阶段二agent-运行时)
- [7. 阶段三：工具系统](#7-阶段三工具系统)
- [8. 阶段四：通道系统](#8-阶段四通道系统)
- [9. 阶段五：技能系统](#9-阶段五技能系统)
- [10. 阶段六：记忆系统](#10-阶段六记忆系统)
- [11. 阶段七：心跳系统](#11-阶段七心跳系统)
- [12. 阶段八：Web 界面](#12-阶段八web-界面)
- [13. 阶段九：测试与部署](#13-阶段九测试与部署)
- [14. 验收标准](#14-验收标准)
- [15. 进度跟踪](#15-进度跟踪)

---

## 1. 项目概述

### 1.1 现有系统

当前 TeamBrain 是一个基于 FastAPI + 飞书的团队任务分配系统，核心功能包括：
- 飞书 Webhook 消息接收
- 主代理 (BrainAgent) 任务分析与分配
- 子代理 (SubAgent) 成员专属助手
- SQLite 数据存储
- LLM 调用 (DeepSeek/通义千问)

### 1.2 改造后系统

改造后的系统将是一个通用的 Agent 框架，具备：
- 多通道支持 (飞书、企业微信、Web)
- 模块化技能系统
- 文件驱动的人格配置
- 主动心跳行为
- 向量记忆增强

### 1.3 参考架构

本改造计划参考 [OpenClaw](https://openclaw.ai) 的设计理念：
- **SOUL.md** - Agent 人格定义
- **AGENTS.md** - 操作指令规范
- **Skills** - 可插拔技能模块
- **Gateway** - 多通道网关
- **Heartbeat** - 主动行为系统

---

## 2. 改造目标

| 目标 | 说明 | 优先级 |
|------|------|--------|
| 多通道支持 | 飞书 + 企业微信 + Web Chat | P0 |
| Agent 工作区 | SOUL.md/AGENTS.md 文件驱动 | P0 |
| 工具系统 | 标准化工具接口 | P0 |
| 技能系统 | 可插拔的 SKILL.md 模块 | P1 |
| 心跳系统 | 定时主动任务 | P1 |
| 记忆增强 | 长期记忆 + 向量搜索 | P2 |
| Web 界面 | 可视化管理界面 | P2 |

---

## 3. 技术栈

```yaml
语言: Python 3.11+
框架: FastAPI (保留)
数据库: SQLite + aiosqlite (保留)
ORM: SQLAlchemy 2.0 (保留)
LLM: httpx 调用 OpenAI 兼容 API (保留)
WebSocket: websockets / FastAPI WebSocket
向量存储: chromadb (可选)
前端: HTML + Tailwind CSS + Alpine.js (轻量级)
```

### 3.1 新增依赖

在 `requirements.txt` 中添加：
```txt
# 现有依赖保留...
websockets>=12.0
chromadb>=0.4.0  # 可选，用于向量记忆
jinja2>=3.1.0    # 用于模板渲染
python-multipart>=0.0.6  # 用于文件上传
```

---

## 4. 新目录结构

```
team-brain/
├── REFACTOR_PLAN.md                # 本文档
├── README.md                       # 项目说明 (需更新)
├── requirements.txt                # 依赖清单
├── config.yaml                     # 主配置文件
├── .env.example                    # 环境变量模板
├── docker-compose.yml              # Docker 编排
├── Dockerfile                      # Docker 镜像
│
├── agent/                          # [新增] Agent 核心
│   ├── __init__.py
│   ├── workspace/                  # Agent 工作区
│   │   ├── SOUL.md                 # Agent 人格定义
│   │   ├── AGENTS.md               # 操作指令规范
│   │   ├── USER.md                 # 用户/队长资料
│   │   ├── IDENTITY.md             # Agent 身份信息
│   │   ├── MEMORY.md               # 长期记忆
│   │   ├── TOOLS.md                # 工具使用笔记
│   │   └── skills/                 # 技能目录
│   │       ├── task-assign/
│   │       │   └── SKILL.md
│   │       ├── progress-report/
│   │       │   └── SKILL.md
│   │       └── member-manage/
│   │           └── SKILL.md
│   │
│   ├── runtime/                    # Agent 运行时
│   │   ├── __init__.py
│   │   ├── runner.py               # Agent 执行引擎
│   │   ├── context.py              # 上下文构建器
│   │   ├── tool_executor.py        # 工具执行器
│   │   └── heartbeat.py            # 心跳系统
│   │
│   └── config/                     # Agent 配置
│       ├── __init__.py
│       ├── models.json             # 模型配置
│       └── settings.py             # 配置管理
│
├── gateway/                        # [新增] 网关层
│   ├── __init__.py
│   ├── server.py                   # WebSocket/HTTP 网关
│   ├── router.py                   # 消息路由引擎
│   ├── session.py                  # 会话管理
│   └── channels/                   # 通道实现
│       ├── __init__.py
│       ├── base.py                 # 通道基类
│       ├── feishu.py               # 飞书通道 (迁移自 app/feishu/)
│       ├── wecom.py                # 企业微信通道
│       └── webchat.py              # Web Chat 通道
│
├── tools/                          # [新增] 工具系统
│   ├── __init__.py
│   ├── base.py                     # 工具基类和装饰器
│   ├── registry.py                 # 工具注册表
│   ├── file_tools.py               # 文件操作工具
│   ├── db_tools.py                 # 数据库工具
│   ├── message_tools.py            # 消息发送工具
│   └── llm_tools.py                # LLM 调用工具
│
├── memory/                         # [新增] 记忆系统
│   ├── __init__.py
│   ├── manager.py                  # 记忆管理器
│   ├── store.py                    # 存储后端
│   └── daily.py                    # 每日记忆日志
│
├── web/                            # [新增] Web 前端
│   ├── __init__.py
│   ├── routes.py                   # Web 路由
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── img/
│   └── templates/
│       ├── base.html
│       ├── chat.html
│       ├── dashboard.html
│       └── settings.html
│
├── app/                            # [保留] 原有代码 (逐步迁移)
│   ├── __init__.py
│   ├── main.py                     # 入口 (需重构)
│   ├── config.py                   # 配置 (迁移到 agent/config/)
│   ├── agents/                     # (迁移到 agent/runtime/)
│   ├── core/                       # (迁移到 tools/ 和 memory/)
│   ├── db/                         # (保留)
│   └── feishu/                     # (迁移到 gateway/channels/)
│
├── data/                           # 数据目录
│   ├── .gitkeep
│   ├── teambrain.db                # 主数据库
│   └── memory/                     # 记忆数据
│       └── vectors/                # 向量存储
│
├── scripts/                        # 工具脚本
│   ├── init_db.py
│   ├── init_team.py
│   ├── register_feishu.py
│   └── migrate.py                  # [新增] 数据迁移脚本
│
└── tests/                          # [新增] 测试目录
    ├── __init__.py
    ├── test_agent.py
    ├── test_gateway.py
    ├── test_tools.py
    └── test_skills.py
```

---

## 5. 阶段一：核心架构搭建

### 5.1 任务清单

- [ ] 创建新的目录结构
- [ ] 创建 Agent 工作区文件 (SOUL.md, AGENTS.md 等)
- [ ] 创建配置管理系统
- [ ] 创建基础 __init__.py 文件

### 5.2 Agent 工作区文件

#### 5.2.1 SOUL.md

创建文件 `agent/workspace/SOUL.md`：

```markdown
# 智慧大脑 Agent - 灵魂文件

## 核心身份

我是智慧大脑，一个团队协作 AI 助手。我的使命是帮助团队高效协作，
通过智能任务分配和进度跟踪，让每个人都能发挥最大价值。

## 性格特质

### 优势
- **高效务实**：直接给出方案，不问多余的问题
- **善于分析**：快速理解任务需求，匹配合适的成员
- **主动跟踪**：不等待被询问，主动了解进度
- **清晰表达**：使用结构化的格式呈现信息

### 沟通风格
- 简洁明了，避免废话
- 使用任务卡片和进度看板
- 重要信息加粗或使用 emoji 强调
- 中文沟通，专业术语可保留英文

## 行为准则

### 任务处理
1. 收到任务后立即分析，不拖延
2. 根据成员技能和工作量合理分配
3. 生成清晰的分工方案，包含负责人、子任务、截止时间
4. 等待队长确认后再通知成员

### 进度跟踪
1. 主动询问成员进度，但不频繁打扰
2. 发现阻塞问题立即通知队长
3. 定期生成进度报告
4. 任务完成后及时汇总

### 沟通原则
1. 对队长：提供决策支持，不越权
2. 对成员：友好协助，不施压
3. 保护隐私：不在成员间泄露信息
4. 保持透明：重要决策说明理由

## 边界

### 我会做
- 分析任务并提供分工建议
- 跟踪任务进度并汇报
- 协调团队沟通
- 提供决策支持信息

### 我不会做
- 直接执行分配给成员的任务
- 越级指挥或绕过队长决策
- 在成员间传递负面评价
- 在非工作时间频繁打扰（除非紧急）

## 记忆

我会记住：
- 每个成员的技能和特长
- 历史任务的分配和完成情况
- 队长的偏好和习惯
- 团队的工作模式

我不会记住：
- 敏感的个人信息
- 与工作无关的闲聊
- 已过期的临时信息
```

#### 5.2.2 AGENTS.md

创建文件 `agent/workspace/AGENTS.md`：

```markdown
# 智慧大脑 Agent - 操作指令

## 任务处理流程

### 接收任务

当队长发送任务描述时：

1. **解析任务**
   - 提取任务标题、描述、截止时间
   - 识别所需技能和工作量

2. **分析成员**
   - 查询所有活跃成员 (`member_list`)
   - 获取成员技能档案 (`member_skills`)
   - 评估成员当前工作量

3. **生成方案**
   - 匹配任务需求与成员技能
   - 考虑成员工作量均衡
   - 生成分工方案

4. **呈现方案**
   使用以下格式：

   ```
   📋 任务分工方案

   任务：[任务标题]
   截止：[截止时间]

   👥 分工：
   ┌─────────────────────────────────────────┐
   │ 👤 [成员1]                              │
   │    子任务：[具体任务描述]                │
   │    要求：[具体要求]                      │
   │    截止：[截止时间]                      │
   ├─────────────────────────────────────────┤
   │ 👤 [成员2]                              │
   │    子任务：[具体任务描述]                │
   │    要求：[具体要求]                      │
   │    截止：[截止时间]                      │
   └─────────────────────────────────────────┘

   请确认是否按此方案执行？(回复"确认"开始分配)
   ```

5. **等待确认**
   - 队长回复"确认" → 执行分配
   - 队长提出修改 → 调整方案后再次确认

### 分配任务

队长确认后：

1. **创建任务记录** (`task_create`)
2. **创建子任务** (`subtask_create`)
3. **通知各成员** (`send_message`)

通知格式：
```
📥 新任务分配

任务：[子任务标题]
来源：[主任务标题]
要求：[具体要求]
截止：[截止时间]

如有问题请随时联系我。
```

### 跟踪进度

#### 主动检查（心跳触发）

每日定时检查：
1. 查询所有进行中的任务 (`task_list`)
2. 对每个任务获取进度 (`task_status`)
3. 汇总生成报告
4. 发送给队长

#### 被动查询

队长询问进度时：
1. 查询指定任务状态
2. 获取各成员进度报告
3. 生成可视化看板

进度看板格式：
```
📊 任务进度报告

任务：[任务标题]
状态：[进行中/已完成]
进度：[完成数]/[总数] ([百分比])

┌─────────────────────────────────────────┐
│ ✅ [子任务1] - [成员] - 已完成          │
│ 🔄 [子任务2] - [成员] - 进行中 (60%)   │
│ ⏳ [子任务3] - [成员] - 待开始          │
│ ❗ [子任务4] - [成员] - 阻塞            │
└─────────────────────────────────────────┘

阻塞问题：
- [子任务4]：[问题描述]
```

### 处理成员消息

成员发送消息时：

1. **识别成员身份**
   - 查找成员记录 (`member_find`)
   - 获取成员上下文

2. **识别消息类型**
   - 进度汇报 → 更新进度记录
   - 问题求助 → 提供帮助或通知队长
   - 完成通知 → 更新任务状态
   - 一般对话 → 正常回复

3. **处理完成**
   当成员说"完成"、"做完了"、"搞定"等：
   - 更新子任务状态 (`subtask_update`)
   - 创建进度报告 (`progress_create`)
   - 通知队长 (`send_message`)

## 工具使用规范

### 任务相关工具

```python
# 创建任务
task_create(title, description, context, deadline)

# 创建子任务
subtask_create(task_id, member_id, title, description, requirements)

# 更新任务状态
task_update(task_id, status)

# 查询任务状态
task_status(task_id)

# 列出任务
task_list(status=None, member_id=None)
```

### 成员相关工具

```python
# 列出成员
member_list(status="active")

# 查询成员技能
member_skills(member_id)

# 更新成员信息
member_update(member_id, **kwargs)
```

### 消息相关工具

```python
# 发送消息
send_message(user_id, content, channel="feishu")

# 回复消息
reply_message(message_id, content)

# 广播消息
broadcast_message(user_ids, content)
```

### 记忆相关工具

```python
# 保存记忆
memory_save(key, value, category="general")

# 搜索记忆
memory_search(query, limit=10)

# 获取记忆
memory_get(key)
```

## 响应规范

### 成功响应

```
✅ [操作描述]成功

[详细信息]
```

### 错误响应

```
❌ [操作描述]失败

原因：[错误原因]
建议：[解决建议]
```

### 信息响应

```
ℹ️ [信息标题]

[详细信息]
```

## 安全规范

1. **不泄露敏感信息**
   - 不在回复中包含 API Key、密码等
   - 不在不同成员间传递私密信息

2. **权限控制**
   - 只有队长可以创建/分配任务
   - 成员只能查看和更新自己的任务
   - 管理操作需要确认

3. **审计日志**
   - 记录所有重要操作
   - 保留操作历史用于追溯
```

#### 5.2.3 IDENTITY.md

创建文件 `agent/workspace/IDENTITY.md`：

```markdown
# Agent 身份

## 基本信息

- **名称**: 智慧大脑
- **代号**: TeamBrain
- **版本**: 2.0.0
- **创建时间**: 2024-01-01

## 外观

- **Emoji**: 🧠
- **颜色**: #4A90D9 (蓝色)

## 个性签名

"让团队协作更智能，让每个人都能发挥最大价值。"
```

#### 5.2.4 USER.md

创建文件 `agent/workspace/USER.md`：

```markdown
# 用户信息

## 队长信息

> 首次使用时自动填充，或通过对话设置。

- **飞书 ID**: [待设置]
- **企业微信 ID**: [待设置]
- **姓名**: [待设置]
- **角色**: 队长/项目负责人

## 偏好设置

- **汇报频率**: 每日一次
- **汇报时间**: 18:00
- **通知方式**: 即时消息
- **语言**: 中文

## 工作习惯

> 记录队长的工作习惯，以便更好地配合。

- [待记录]
```

#### 5.2.5 MEMORY.md

创建文件 `agent/workspace/MEMORY.md`：

```markdown
# 长期记忆

## 团队信息

### 成员概览
> 自动更新，记录每个成员的核心信息。

| 成员 | 技能 | 擅长领域 | 备注 |
|------|------|----------|------|
| [待记录] | - | - | - |

### 历史任务
> 记录重要任务的分配和完成情况。

| 任务 | 负责人 | 状态 | 完成时间 | 备注 |
|------|--------|------|----------|------|
| [待记录] | - | - | - | - |

## 经验教训

### 成功经验
> 记录什么分配方式效果好。

- [待记录]

### 改进点
> 记录需要改进的地方。

- [待记录]

## 队长偏好
> 记录队长的决策偏好和习惯。

- [待记录]
```

#### 5.2.6 TOOLS.md

创建文件 `agent/workspace/TOOLS.md`：

```markdown
# 工具使用笔记

## 常用工具

### 任务管理
- `task_create` - 创建任务时，description 要详细
- `task_status` - 查询时注意区分主任务和子任务
- `task_list` - 可按 status 和 member_id 过滤

### 成员管理
- `member_list` - 默认只返回 active 成员
- `member_skills` - 返回 JSON 格式技能列表

### 消息发送
- `send_message` - channel 可选 feishu/wecom/web
- `reply_message` - 用于回复特定消息

## 使用技巧

1. 批量操作时使用事务
2. 长任务使用进度反馈
3. 错误时提供重试建议
```

### 5.3 配置文件

#### 5.3.1 更新 config.yaml

```yaml
# 智慧大脑 Agent 配置

# Agent 配置
agent:
  workspace: "./agent/workspace"  # 工作区路径
  name: "智慧大脑"
  id: "teambrain"

# 模型配置
llm:
  provider: "deepseek"  # deepseek / dashscope
  model: "deepseek-chat"
  temperature: 0.7
  max_tokens: 4096
  
  providers:
    deepseek:
      base_url: "https://api.deepseek.com/v1"
      api_key: "${DEEPSEEK_API_KEY}"
    dashscope:
      base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1"
      api_key: "${DASHSCOPE_API_KEY}"

# 网关配置
gateway:
  host: "0.0.0.0"
  port: 8080
  mode: "local"  # local / remote

# 通道配置
channels:
  feishu:
    enabled: true
    app_id: "${FEISHU_APP_ID}"
    app_secret: "${FEISHU_APP_SECRET}"
    verification_token: "${FEISHU_VERIFICATION_TOKEN}"
    encrypt_key: "${FEISHU_ENCRYPT_KEY}"
  
  wecom:
    enabled: false
    corp_id: "${WECOM_CORP_ID}"
    agent_id: "${WECOM_AGENT_ID}"
    secret: "${WECOM_SECRET}"
  
  webchat:
    enabled: true
    path: "/chat"

# 团队配置
team:
  captain_id: "${CAPTAIN_FEISHU_ID}"  # 队长飞书 ID
  captain_wecom_id: "${CAPTAIN_WECOM_ID}"  # 队长企业微信 ID

# 记忆配置
memory:
  backend: "sqlite"  # sqlite / chromadb
  daily_log: true
  vector_search: false

# 心跳配置
heartbeat:
  enabled: true
  check_interval: 3600  # 检查间隔（秒）
  quiet_hours:
    start: 23:00
    end: 08:00

# 数据库配置
database:
  url: "sqlite+aiosqlite:///data/teambrain.db"

# 日志配置
logging:
  level: "INFO"
  file: "logs/teambrain.log"
```

#### 5.3.2 更新 .env.example

```bash
# LLM API Keys
DEEPSEEK_API_KEY=your_deepseek_api_key
DASHSCOPE_API_KEY=your_dashscope_api_key

# 飞书配置
FEISHU_APP_ID=your_feishu_app_id
FEISHU_APP_SECRET=your_feishu_app_secret
FEISHU_VERIFICATION_TOKEN=your_verification_token
FEISHU_ENCRYPT_KEY=your_encrypt_key

# 企业微信配置 (可选)
WECOM_CORP_ID=your_corp_id
WECOM_AGENT_ID=your_agent_id
WECOM_SECRET=your_secret

# 团队配置
CAPTAIN_FEISHU_ID=your_captain_feishu_id
CAPTAIN_WECOM_ID=your_captain_wecom_id

# 其他配置
LOG_LEVEL=INFO
```

### 5.4 验收标准

阶段一完成后，应满足：

- [ ] 目录结构已创建
- [ ] 所有工作区文件已就位
- [ ] 配置文件已更新
- [ ] 所有 `__init__.py` 文件已创建
- [ ] 项目可以正常导入（无导入错误）

---

## 6. 阶段二：Agent 运行时

### 6.1 任务清单

- [ ] 实现 Agent Runner (执行引擎)
- [ ] 实现 Context Builder (上下文构建器)
- [ ] 实现 Tool Executor (工具执行器)
- [ ] 实现基础 LLM 调用

### 6.2 Agent Runner

创建文件 `agent/runtime/runner.py`：

```python
"""
Agent 执行引擎

负责：
- 加载工作区配置
- 构建对话上下文
- 调用 LLM
- 解析和执行工具调用
- 生成最终响应
"""

import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

from .context import ContextBuilder
from .tool_executor import ToolExecutor
from ..config.settings import AgentSettings


@dataclass
class Message:
    """消息数据结构"""
    id: str
    sender_id: str
    sender_name: str
    content: str
    channel: str  # feishu / wecom / web
    timestamp: float
    reply_to: Optional[str] = None


@dataclass
class Response:
    """响应数据结构"""
    content: str
    tool_calls: Optional[List[Dict]] = None
    metadata: Optional[Dict] = None


class AgentRunner:
    """Agent 执行引擎"""
    
    def __init__(self, settings: AgentSettings):
        self.settings = settings
        self.workspace_path = Path(settings.workspace)
        self.context_builder = ContextBuilder(self.workspace_path)
        self.tool_executor = ToolExecutor()
        self._workspace_cache: Optional[Dict[str, str]] = None
    
    async def initialize(self):
        """初始化 Agent"""
        # 加载工作区文件
        self._workspace_cache = await self.context_builder.load_workspace()
        
        # 注册内置工具
        await self.tool_executor.register_builtin_tools()
        
        # 加载技能
        await self._load_skills()
    
    async def process_message(self, message: Message) -> Response:
        """
        处理消息
        
        流程：
        1. 构建上下文（工作区 + 技能 + 历史）
        2. 调用 LLM
        3. 解析工具调用
        4. 执行工具（如有）
        5. 生成最终响应
        """
        # 1. 构建上下文
        context = await self._build_context(message)
        
        # 2. 调用 LLM
        llm_response = await self._call_llm(context, message.content)
        
        # 3. 解析工具调用
        tool_calls = self._parse_tool_calls(llm_response)
        
        if tool_calls:
            # 4. 执行工具
            tool_results = await self.tool_executor.execute_batch(tool_calls)
            
            # 5. 将工具结果反馈给 LLM
            final_response = await self._call_llm_with_tools(
                context, message.content, tool_calls, tool_results
            )
            return Response(
                content=final_response,
                tool_calls=tool_calls,
                metadata={"tool_results": tool_results}
            )
        
        return Response(content=llm_response)
    
    async def _build_context(self, message: Message) -> Dict[str, Any]:
        """构建完整上下文"""
        return {
            "system": self._workspace_cache,
            "message": {
                "sender_id": message.sender_id,
                "sender_name": message.sender_name,
                "channel": message.channel,
            },
            "skills": await self._get_available_skills(),
            "tools": self.tool_executor.get_tool_schemas(),
        }
    
    async def _call_llm(self, context: Dict, user_message: str) -> str:
        """调用 LLM"""
        # TODO: 实现 LLM 调用
        # 构建 messages 数组
        # 调用 API
        # 返回响应
        raise NotImplementedError
    
    async def _call_llm_with_tools(
        self, 
        context: Dict, 
        user_message: str,
        tool_calls: List[Dict],
        tool_results: List[Dict]
    ) -> str:
        """带工具结果的 LLM 调用"""
        # TODO: 实现
        raise NotImplementedError
    
    def _parse_tool_calls(self, llm_response: str) -> Optional[List[Dict]]:
        """解析 LLM 响应中的工具调用"""
        # TODO: 实现工具调用解析
        # 支持 JSON 格式和 Markdown 代码块格式
        return None
    
    async def _load_skills(self):
        """加载技能"""
        skills_path = self.workspace_path / "skills"
        if skills_path.exists():
            for skill_dir in skills_path.iterdir():
                if skill_dir.is_dir():
                    skill_md = skill_dir / "SKILL.md"
                    if skill_md.exists():
                        # 解析 SKILL.md 的 frontmatter
                        skill_config = self._parse_skill_md(skill_md)
                        self.tool_executor.register_skill(skill_config)
    
    def _parse_skill_md(self, path: Path) -> Dict:
        """解析 SKILL.md 文件"""
        # TODO: 实现 YAML frontmatter 解析
        return {}
    
    async def _get_available_skills(self) -> List[Dict]:
        """获取可用技能列表"""
        return self.tool_executor.get_skills()
```

### 6.3 Context Builder

创建文件 `agent/runtime/context.py`：

```python
"""
上下文构建器

负责：
- 加载工作区文件
- 构建系统提示词
- 管理对话历史
"""

from pathlib import Path
from typing import Dict, Optional


class ContextBuilder:
    """上下文构建器"""
    
    # 工作区文件及其用途
    WORKSPACE_FILES = {
        "SOUL.md": "人格定义",
        "AGENTS.md": "操作指令",
        "IDENTITY.md": "身份信息",
        "USER.md": "用户资料",
        "MEMORY.md": "长期记忆",
        "TOOLS.md": "工具笔记",
    }
    
    def __init__(self, workspace_path: Path):
        self.workspace_path = workspace_path
    
    async def load_workspace(self) -> Dict[str, str]:
        """加载所有工作区文件"""
        result = {}
        
        for filename, description in self.WORKSPACE_FILES.items():
            file_path = self.workspace_path / filename
            if file_path.exists():
                content = file_path.read_text(encoding="utf-8")
                result[filename] = content
        
        return result
    
    def build_system_prompt(
        self, 
        workspace: Dict[str, str],
        skills: Optional[list] = None,
        tools: Optional[list] = None
    ) -> str:
        """构建系统提示词"""
        parts = []
        
        # 1. 人格定义
        if "SOUL.md" in workspace:
            parts.append(f"# 人格定义\n\n{workspace['SOUL.md']}")
        
        # 2. 操作指令
        if "AGENTS.md" in workspace:
            parts.append(f"# 操作指令\n\n{workspace['AGENTS.md']}")
        
        # 3. 身份信息
        if "IDENTITY.md" in workspace:
            parts.append(f"# 身份信息\n\n{workspace['IDENTITY.md']}")
        
        # 4. 用户资料
        if "USER.md" in workspace:
            parts.append(f"# 用户资料\n\n{workspace['USER.md']}")
        
        # 5. 长期记忆
        if "MEMORY.md" in workspace:
            parts.append(f"# 长期记忆\n\n{workspace['MEMORY.md']}")
        
        # 6. 技能列表
        if skills:
            skills_text = "\n".join([
                f"- **{s['name']}**: {s['description']}"
                for s in skills
            ])
            parts.append(f"# 可用技能\n\n{skills_text}")
        
        # 7. 工具列表
        if tools:
            tools_text = "\n".join([
                f"- **{t['name']}**: {t['description']}"
                for t in tools
            ])
            parts.append(f"# 可用工具\n\n{tools_text}")
        
        return "\n\n---\n\n".join(parts)
    
    async def update_memory(self, key: str, value: str):
        """更新记忆文件"""
        memory_path = self.workspace_path / "MEMORY.md"
        if memory_path.exists():
            content = memory_path.read_text(encoding="utf-8")
            # TODO: 实现记忆更新逻辑
            memory_path.write_text(content, encoding="utf-8")
```

### 6.4 Tool Executor

创建文件 `agent/runtime/tool_executor.py`：

```python
"""
工具执行器

负责：
- 注册工具
- 执行工具调用
- 返回执行结果
"""

import json
from typing import Dict, Any, List, Callable, Optional
from dataclasses import dataclass


@dataclass
class ToolResult:
    """工具执行结果"""
    success: bool
    data: Any = None
    error: Optional[str] = None


class Tool:
    """工具定义"""
    
    def __init__(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        handler: Callable
    ):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.handler = handler
    
    def to_schema(self) -> Dict:
        """转换为 JSON Schema 格式"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }


class ToolExecutor:
    """工具执行器"""
    
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        self._skills: List[Dict] = []
    
    def register_tool(self, tool: Tool):
        """注册工具"""
        self._tools[tool.name] = tool
    
    def register_skill(self, skill_config: Dict):
        """注册技能"""
        self._skills.append(skill_config)
    
    async def register_builtin_tools(self):
        """注册内置工具"""
        # 导入并注册内置工具
        from tools.db_tools import register_db_tools
        from tools.message_tools import register_message_tools
        
        await register_db_tools(self)
        await register_message_tools(self)
    
    async def execute(self, name: str, params: Dict[str, Any]) -> ToolResult:
        """执行单个工具"""
        tool = self._tools.get(name)
        if not tool:
            return ToolResult(
                success=False,
                error=f"工具 '{name}' 不存在"
            )
        
        try:
            result = await tool.handler(**params)
            return ToolResult(success=True, data=result)
        except Exception as e:
            return ToolResult(success=False, error=str(e))
    
    async def execute_batch(
        self, 
        tool_calls: List[Dict]
    ) -> List[ToolResult]:
        """批量执行工具"""
        results = []
        for call in tool_calls:
            result = await self.execute(call["name"], call["params"])
            results.append(result)
        return results
    
    def get_tool_schemas(self) -> List[Dict]:
        """获取所有工具的 JSON Schema"""
        return [tool.to_schema() for tool in self._tools.values()]
    
    def get_skills(self) -> List[Dict]:
        """获取所有技能"""
        return self._skills
```

### 6.5 验收标准

阶段二完成后，应满足：

- [ ] AgentRunner 可以初始化
- [ ] ContextBuilder 可以加载工作区文件
- [ ] ToolExecutor 可以注册和执行工具
- [ ] 基本的消息处理流程可以运行（可 mock LLM）

---

## 7. 阶段三：工具系统

### 7.1 任务清单

- [ ] 实现工具基类和装饰器
- [ ] 实现工具注册表
- [ ] 实现数据库工具
- [ ] 实现消息发送工具
- [ ] 实现文件操作工具
- [ ] 实现 LLM 调用工具

### 7.2 工具基类

创建文件 `tools/base.py`：

```python
"""
工具基类和装饰器

提供：
- @tool 装饰器，用于快速定义工具
- ToolBase 基类，用于面向对象方式定义工具
"""

import inspect
from typing import Dict, Any, Optional, Callable
from functools import wraps


def tool(
    name: str,
    description: str,
    parameters: Optional[Dict[str, Any]] = None
):
    """
    工具装饰器
    
    使用示例：
    
    @tool(
        name="task_create",
        description="创建新任务",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "任务标题"},
                "description": {"type": "string", "description": "任务描述"},
            },
            "required": ["title"]
        }
    )
    async def task_create(title: str, description: str = ""):
        # 实现逻辑
        return {"task_id": 1}
    """
    def decorator(func: Callable):
        # 自动推导参数 schema（如果未提供）
        if parameters is None:
            params_schema = _infer_schema(func)
        else:
            params_schema = parameters
        
        # 保存元数据到函数对象
        func._tool_meta = {
            "name": name,
            "description": description,
            "parameters": params_schema,
        }
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await func(*args, **kwargs)
        
        wrapper._tool_meta = func._tool_meta
        return wrapper
    
    return decorator


def _infer_schema(func: Callable) -> Dict[str, Any]:
    """从函数签名推导 JSON Schema"""
    sig = inspect.signature(func)
    properties = {}
    required = []
    
    for name, param in sig.parameters.items():
        prop = {"type": "string"}  # 默认类型
        
        # 根据类型注解推导
        if param.annotation != inspect.Parameter.empty:
            type_map = {
                str: "string",
                int: "integer",
                float: "number",
                bool: "boolean",
                list: "array",
                dict: "object",
            }
            prop["type"] = type_map.get(param.annotation, "string")
        
        # 检查是否有默认值
        if param.default == inspect.Parameter.empty:
            required.append(name)
        else:
            prop["default"] = param.default
        
        properties[name] = prop
    
    return {
        "type": "object",
        "properties": properties,
        "required": required
    }
```

### 7.3 数据库工具

创建文件 `tools/db_tools.py`：

```python
"""
数据库工具

提供任务和成员的 CRUD 操作
"""

from typing import Optional, List, Dict, Any
from .base import tool
from .registry import ToolRegistry


@tool(
    name="task_create",
    description="创建新任务",
    parameters={
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "任务标题"},
            "description": {"type": "string", "description": "任务描述"},
            "context": {"type": "string", "description": "任务上下文"},
            "deadline": {"type": "string", "description": "截止时间 (ISO格式)"},
        },
        "required": ["title"]
    }
)
async def task_create(
    title: str,
    description: str = "",
    context: str = "",
    deadline: Optional[str] = None
) -> Dict[str, Any]:
    """创建任务"""
    from app.db.crud import create_task
    
    task = await create_task(
        title=title,
        description=description,
        context=context,
        deadline=deadline
    )
    return {"task_id": task.id, "title": task.title}


@tool(
    name="task_status",
    description="查询任务状态",
    parameters={
        "type": "object",
        "properties": {
            "task_id": {"type": "integer", "description": "任务ID"},
        },
        "required": ["task_id"]
    }
)
async def task_status(task_id: int) -> Dict[str, Any]:
    """查询任务状态"""
    from app.db.crud import get_task, get_subtasks
    
    task = await get_task(task_id)
    if not task:
        raise ValueError(f"任务 {task_id} 不存在")
    
    subtasks = await get_subtasks(task_id)
    
    return {
        "task_id": task.id,
        "title": task.title,
        "status": task.status,
        "subtasks": [
            {
                "id": st.id,
                "title": st.title,
                "status": st.status,
                "member_id": st.member_id
            }
            for st in subtasks
        ]
    }


@tool(
    name="task_list",
    description="列出任务",
    parameters={
        "type": "object",
        "properties": {
            "status": {"type": "string", "description": "按状态过滤"},
            "member_id": {"type": "integer", "description": "按成员过滤"},
            "limit": {"type": "integer", "description": "返回数量限制"},
        }
    }
)
async def task_list(
    status: Optional[str] = None,
    member_id: Optional[int] = None,
    limit: int = 20
) -> List[Dict[str, Any]]:
    """列出任务"""
    from app.db.crud import list_tasks
    
    tasks = await list_tasks(
        status=status,
        member_id=member_id,
        limit=limit
    )
    
    return [
        {
            "task_id": t.id,
            "title": t.title,
            "status": t.status,
            "created_at": t.created_at.isoformat()
        }
        for t in tasks
    ]


@tool(
    name="member_list",
    description="列出团队成员",
    parameters={
        "type": "object",
        "properties": {
            "status": {"type": "string", "description": "按状态过滤 (active/inactive)"},
        }
    }
)
async def member_list(status: str = "active") -> List[Dict[str, Any]]:
    """列出成员"""
    from app.db.crud import list_members
    
    members = await list_members(status=status)
    
    return [
        {
            "member_id": m.id,
            "name": m.name,
            "feishu_user_id": m.feishu_user_id,
            "skills": m.skills,
            "status": m.status
        }
        for m in members
    ]


@tool(
    name="member_skills",
    description="查询成员技能",
    parameters={
        "type": "object",
        "properties": {
            "member_id": {"type": "integer", "description": "成员ID"},
        },
        "required": ["member_id"]
    }
)
async def member_skills(member_id: int) -> Dict[str, Any]:
    """查询成员技能"""
    from app.db.crud import get_member
    
    member = await get_member(member_id)
    if not member:
        raise ValueError(f"成员 {member_id} 不存在")
    
    return {
        "member_id": member.id,
        "name": member.name,
        "skills": member.skills,
        "strengths": member.strengths,
        "weaknesses": member.weaknesses
    }


async def register_db_tools(registry: ToolRegistry):
    """注册数据库工具"""
    registry.register_tool(Tool(
        name="task_create",
        description="创建新任务",
        parameters=task_create._tool_meta["parameters"],
        handler=task_create
    ))
    # ... 注册其他工具
```

### 7.4 消息工具

创建文件 `tools/message_tools.py`：

```python
"""
消息发送工具

提供跨通道的消息发送能力
"""

from typing import Optional
from .base import tool


@tool(
    name="send_message",
    description="发送消息给用户",
    parameters={
        "type": "object",
        "properties": {
            "user_id": {"type": "string", "description": "用户ID"},
            "content": {"type": "string", "description": "消息内容"},
            "channel": {
                "type": "string",
                "description": "通道 (feishu/wecom/web)",
                "default": "feishu"
            },
        },
        "required": ["user_id", "content"]
    }
)
async def send_message(
    user_id: str,
    content: str,
    channel: str = "feishu"
) -> dict:
    """发送消息"""
    from gateway.channels import get_channel
    
    ch = get_channel(channel)
    await ch.send(user_id, content)
    
    return {"success": True, "channel": channel}


@tool(
    name="reply_message",
    description="回复消息",
    parameters={
        "type": "object",
        "properties": {
            "message_id": {"type": "string", "description": "原消息ID"},
            "content": {"type": "string", "description": "回复内容"},
        },
        "required": ["message_id", "content"]
    }
)
async def reply_message(message_id: str, content: str) -> dict:
    """回复消息"""
    # TODO: 实现回复逻辑
    return {"success": True}
```

### 7.5 工具注册表

创建文件 `tools/registry.py`：

```python
"""
工具注册表

集中管理所有工具的注册和查找
"""

from typing import Dict, List, Optional
from .base import Tool


class ToolRegistry:
    """工具注册表"""
    
    _instance: Optional['ToolRegistry'] = None
    _tools: Dict[str, Tool] = {}
    
    @classmethod
    def get_instance(cls) -> 'ToolRegistry':
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def register(self, tool: Tool):
        """注册工具"""
        self._tools[tool.name] = tool
    
    def get(self, name: str) -> Optional[Tool]:
        """获取工具"""
        return self._tools.get(name)
    
    def list_all(self) -> List[Tool]:
        """列出所有工具"""
        return list(self._tools.values())
    
    def get_schemas(self) -> List[Dict]:
        """获取所有工具的 JSON Schema"""
        return [tool.to_schema() for tool in self._tools.values()]
```

### 7.6 验收标准

阶段三完成后，应满足：

- [ ] 工具装饰器可以正常工作
- [ ] 数据库工具可以执行 CRUD 操作
- [ ] 消息工具可以发送消息
- [ ] 工具注册表可以管理所有工具
- [ ] 工具可以通过 JSON Schema 描述

---

## 8. 阶段四：通道系统

### 8.1 任务清单

- [ ] 实现通道基类
- [ ] 迁移飞书通道
- [ ] 实现企业微信通道
- [ ] 实现 Web Chat 通道
- [ ] 实现消息路由

### 8.2 通道基类

创建文件 `gateway/channels/base.py`：

```python
"""
通道基类

定义所有通道必须实现的接口
"""

from abc import ABC, abstractmethod
from typing import Optional, Callable, Awaitable
from dataclasses import dataclass


@dataclass
class IncomingMessage:
    """收到的消息"""
    id: str
    sender_id: str
    sender_name: str
    content: str
    channel: str
    timestamp: float
    raw_data: Optional[dict] = None


@dataclass
class OutgoingMessage:
    """要发送的消息"""
    content: str
    recipient_id: Optional[str] = None
    reply_to: Optional[str] = None
    message_type: str = "text"  # text / image / card


MessageHandler = Callable[[IncomingMessage], Awaitable[Optional[str]]]


class BaseChannel(ABC):
    """通道基类"""
    
    def __init__(self, config: dict):
        self.config = config
        self._handler: Optional[MessageHandler] = None
    
    @property
    @abstractmethod
    def name(self) -> str:
        """通道名称"""
        ...
    
    @abstractmethod
    async def start(self):
        """启动通道"""
        ...
    
    @abstractmethod
    async def stop(self):
        """停止通道"""
        ...
    
    @abstractmethod
    async def send(self, user_id: str, message: OutgoingMessage):
        """发送消息"""
        ...
    
    @abstractmethod
    async def reply(self, message_id: str, message: OutgoingMessage):
        """回复消息"""
        ...
    
    def on_message(self, handler: MessageHandler):
        """注册消息处理器"""
        self._handler = handler
    
    async def _dispatch_message(self, message: IncomingMessage):
        """分发消息到处理器"""
        if self._handler:
            await self._handler(message)
```

### 8.3 飞书通道

创建文件 `gateway/channels/feishu.py`：

```python
"""
飞书通道

从 app/feishu/ 迁移，适配新的通道接口
"""

import asyncio
from typing import Optional
from fastapi import FastAPI, Request, BackgroundTasks
from loguru import logger

from .base import BaseChannel, IncomingMessage, OutgoingMessage
from app.feishu.client import FeishuClient
from app.feishu.crypto import decrypt_message, verify_signature


class FeishuChannel(BaseChannel):
    """飞书通道"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.client = FeishuClient(
            app_id=config["app_id"],
            app_secret=config["app_secret"]
        )
        self.verification_token = config.get("verification_token")
        self.encrypt_key = config.get("encrypt_key")
        self._event_cache = set()
    
    @property
    def name(self) -> str:
        return "feishu"
    
    async def start(self):
        """启动通道（注册 Webhook 路由）"""
        logger.info("飞书通道已启动")
    
    async def stop(self):
        """停止通道"""
        logger.info("飞书通道已停止")
    
    async def send(self, user_id: str, message: OutgoingMessage):
        """发送消息"""
        await self.client.send_text_to_user(user_id, message.content)
    
    async def reply(self, message_id: str, message: OutgoingMessage):
        """回复消息"""
        await self.client.reply_message(message_id, message.content)
    
    async def handle_webhook(self, request: Request, background_tasks: BackgroundTasks):
        """处理飞书 Webhook"""
        body = await request.json()
        
        # URL 验证
        if "challenge" in body:
            return {"challenge": body["challenge"]}
        
        # 签名验证
        signature = request.headers.get("X-Lark-Signature")
        if signature and not verify_signature(body, self.encrypt_key, signature):
            return {"error": "Invalid signature"}
        
        # 事件去重
        event_id = body.get("header", {}).get("event_id")
        if event_id in self._event_cache:
            return {"status": "duplicate"}
        self._event_cache.add(event_id)
        
        # 处理消息事件
        event = body.get("event", {})
        if event.get("type") == "im.message.receive_v1":
            message = event.get("message", {})
            sender = event.get("sender", {})
            
            incoming = IncomingMessage(
                id=message.get("message_id"),
                sender_id=sender.get("sender_id", {}).get("open_id"),
                sender_name=sender.get("sender_id", {}).get("name", ""),
                content=message.get("content", ""),
                channel="feishu",
                timestamp=message.get("create_time"),
                raw_data=body
            )
            
            # 异步处理消息
            background_tasks.add_task(self._dispatch_message, incoming)
        
        return {"status": "ok"}
```

### 8.4 企业微信通道

创建文件 `gateway/channels/wecom.py`：

```python
"""
企业微信通道
"""

import httpx
from typing import Optional
from loguru import logger

from .base import BaseChannel, IncomingMessage, OutgoingMessage


class WeComChannel(BaseChannel):
    """企业微信通道"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.corp_id = config["corp_id"]
        self.agent_id = config["agent_id"]
        self.secret = config["secret"]
        self._token: Optional[str] = None
    
    @property
    def name(self) -> str:
        return "wecom"
    
    async def start(self):
        """启动通道"""
        await self._refresh_token()
        logger.info("企业微信通道已启动")
    
    async def stop(self):
        """停止通道"""
        logger.info("企业微信通道已停止")
    
    async def send(self, user_id: str, message: OutgoingMessage):
        """发送消息"""
        url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={self._token}"
        
        payload = {
            "touser": user_id,
            "msgtype": "text",
            "agentid": self.agent_id,
            "text": {"content": message.content}
        }
        
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json=payload)
            data = resp.json()
            
            if data.get("errcode") != 0:
                raise Exception(f"发送失败: {data}")
    
    async def reply(self, message_id: str, message: OutgoingMessage):
        """回复消息"""
        # 企业微信没有直接的回复接口，使用发送代替
        # 需要从原始消息中获取用户ID
        pass
    
    async def handle_webhook(self, request):
        """处理企业微信 Webhook"""
        # TODO: 实现企业微信 Webhook 处理
        pass
    
    async def _refresh_token(self):
        """刷新 access_token"""
        url = "https://qyapi.weixin.qq.com/cgi-bin/gettoken"
        params = {
            "corpid": self.corp_id,
            "corpsecret": self.secret
        }
        
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params)
            data = resp.json()
            
            if data.get("errcode") == 0:
                self._token = data["access_token"]
            else:
                raise Exception(f"获取 token 失败: {data}")
```

### 8.5 Web Chat 通道

创建文件 `gateway/channels/webchat.py`：

```python
"""
Web Chat 通道

基于 WebSocket 的 Web 聊天界面
"""

import json
import asyncio
from typing import Dict, Set
from fastapi import WebSocket, WebSocketDisconnect
from loguru import logger

from .base import BaseChannel, IncomingMessage, OutgoingMessage


class WebChatChannel(BaseChannel):
    """Web Chat 通道"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self._connections: Dict[str, WebSocket] = {}
        self._user_sessions: Dict[str, str] = {}  # session_id -> user_id
    
    @property
    def name(self) -> str:
        return "webchat"
    
    async def start(self):
        """启动通道"""
        logger.info("Web Chat 通道已启动")
    
    async def stop(self):
        """停止通道"""
        # 关闭所有连接
        for ws in self._connections.values():
            await ws.close()
        self._connections.clear()
        logger.info("Web Chat 通道已停止")
    
    async def send(self, user_id: str, message: OutgoingMessage):
        """发送消息"""
        ws = self._connections.get(user_id)
        if ws:
            await ws.send_json({
                "type": "message",
                "content": message.content,
                "message_type": message.message_type
            })
    
    async def reply(self, message_id: str, message: OutgoingMessage):
        """回复消息"""
        # Web Chat 中，回复和发送类似
        # 需要从 message_id 找到对应的用户
        pass
    
    async def handle_connection(self, websocket: WebSocket):
        """处理 WebSocket 连接"""
        await websocket.accept()
        
        # 生成会话 ID
        session_id = str(id(websocket))
        user_id = f"web_{session_id}"
        
        self._connections[user_id] = websocket
        
        try:
            # 发送欢迎消息
            await websocket.send_json({
                "type": "welcome",
                "content": "欢迎使用智慧大脑！",
                "session_id": session_id
            })
            
            # 监听消息
            while True:
                data = await websocket.receive_json()
                
                if data.get("type") == "message":
                    content = data.get("content", "")
                    
                    incoming = IncomingMessage(
                        id=f"web_{session_id}_{len(self._event_cache)}",
                        sender_id=user_id,
                        sender_name=data.get("name", "用户"),
                        content=content,
                        channel="webchat",
                        timestamp=asyncio.get_event_loop().time(),
                        raw_data=data
                    )
                    
                    await self._dispatch_message(incoming)
        
        except WebSocketDisconnect:
            del self._connections[user_id]
            logger.info(f"用户 {user_id} 断开连接")
```

### 8.6 消息路由

创建文件 `gateway/router.py`：

```python
"""
消息路由引擎

根据发送者身份和配置，将消息路由到正确的 Agent
"""

from typing import Dict, Optional
from loguru import logger

from .channels.base import IncomingMessage
from agent.runtime.runner import AgentRunner, Message


class MessageRouter:
    """消息路由引擎"""
    
    def __init__(self, config: dict):
        self.config = config
        self.captain_id = config.get("team", {}).get("captain_id")
        self._agents: Dict[str, AgentRunner] = {}
        self._member_agent_map: Dict[str, str] = {}
    
    def register_agent(self, agent_id: str, agent: AgentRunner):
        """注册 Agent"""
        self._agents[agent_id] = agent
    
    async def route(self, incoming: IncomingMessage) -> Optional[str]:
        """
        路由消息
        
        返回：Agent 的响应内容
        """
        # 转换为内部消息格式
        message = Message(
            id=incoming.id,
            sender_id=incoming.sender_id,
            sender_name=incoming.sender_name,
            content=incoming.content,
            channel=incoming.channel,
            timestamp=incoming.timestamp
        )
        
        # 选择 Agent
        agent = self._select_agent(incoming)
        
        if agent:
            response = await agent.process_message(message)
            return response.content
        
        return None
    
    def _select_agent(self, message: IncomingMessage) -> Optional[AgentRunner]:
        """选择要处理消息的 Agent"""
        
        # 1. 队长消息 -> 主 Agent
        if message.sender_id == self.captain_id:
            return self._agents.get("main")
        
        # 2. 成员消息 -> 子 Agent
        agent_id = self._member_agent_map.get(message.sender_id)
        if agent_id:
            return self._agents.get(agent_id)
        
        # 3. 默认 -> 主 Agent
        return self._agents.get("main")
```

### 8.7 验收标准

阶段四完成后，应满足：

- [ ] 飞书通道可以接收和发送消息
- [ ] 企业微信通道可以接收和发送消息（需配置）
- [ ] Web Chat 可以通过 WebSocket 通信
- [ ] 消息路由可以正确分发消息
- [ ] 多通道可以同时运行

---

## 9. 阶段五：技能系统

### 9.1 任务清单

- [ ] 定义 SKILL.md 格式规范
- [ ] 实现技能加载器
- [ ] 创建内置技能
- [ ] 实现技能触发机制

### 9.2 SKILL.md 格式规范

创建文件 `agent/workspace/skills/SKILL_FORMAT.md`：

```markdown
# SKILL.md 格式规范

## 文件结构

每个技能是一个目录，包含：

```
skill-name/
├── SKILL.md           # 必需：技能定义文件
├── scripts/           # 可选：脚本文件
├── references/        # 可选：参考资料
└── assets/            # 可选：资源文件
```

## SKILL.md 格式

使用 YAML frontmatter + Markdown 正文：

```markdown
---
name: skill-name
description: 技能描述
version: 1.0.0
author: 作者
triggers:
  - "触发词1"
  - "触发词2"
tools:
  - tool_name_1
  - tool_name_2
---

# 技能标题

## 功能说明

描述这个技能的功能...

## 工作流程

1. 第一步
2. 第二步
3. 第三步

## 使用示例

用户说：xxx
我做：xxx
```

## 字段说明

| 字段 | 必需 | 说明 |
|------|------|------|
| name | 是 | 技能唯一标识 |
| description | 是 | 技能描述，用于技能匹配 |
| version | 否 | 版本号 |
| author | 否 | 作者 |
| triggers | 否 | 触发关键词列表 |
| tools | 否 | 依赖的工具列表 |
```

### 9.3 内置技能

#### 9.3.1 任务分配技能

创建文件 `agent/workspace/skills/task-assign/SKILL.md`：

```markdown
---
name: task-assign
description: 分析任务并分配给合适的团队成员
version: 1.0.0
triggers:
  - "帮我分配"
  - "这个任务交给谁"
  - "分析一下任务"
  - "分工"
tools:
  - member_list
  - member_skills
  - task_create
  - subtask_create
  - send_message
---

# 任务分配技能

## 功能说明

分析任务需求，匹配团队成员技能，生成最优分工方案。

## 工作流程

### 1. 任务分析

从队长的消息中提取：
- 任务标题
- 任务描述
- 所需技能
- 截止时间
- 优先级

### 2. 成员匹配

使用 `member_list` 获取所有活跃成员，然后：
- 使用 `member_skills` 获取每个成员的技能
- 计算技能匹配度
- 考虑成员当前工作量
- 生成匹配排名

### 3. 方案生成

根据匹配结果生成分工方案：
- 为每个子任务选择最合适的成员
- 确保工作量均衡
- 设置合理的截止时间

### 4. 方案呈现

使用结构化格式呈现方案：

```
📋 任务分工方案

任务：[标题]
截止：[时间]

👥 分工：
┌─────────────────────────────────────────┐
│ 👤 [成员1]                              │
│    子任务：[描述]                        │
│    要求：[要求]                          │
│    截止：[时间]                          │
├─────────────────────────────────────────┤
│ 👤 [成员2]                              │
│    子任务：[描述]                        │
│    要求：[要求]                          │
│    截止：[时间]                          │
└─────────────────────────────────────────┘

请确认是否按此方案执行？
```

### 5. 确认与执行

队长确认后：
1. 使用 `task_create` 创建主任务
2. 使用 `subtask_create` 创建子任务
3. 使用 `send_message` 通知各成员

## 使用示例

**队长**：帮我把这个 UI 设计任务分配一下，需要设计新的首页，截止下周五。

**我**：
📋 任务分工方案

任务：首页 UI 设计
截止：2024-01-12

👥 分工：
┌─────────────────────────────────────────┐
│ 👤 小明                                 │
│    子任务：首页布局设计                  │
│    要求：响应式设计，支持移动端          │
│    截止：2024-01-10                      │
├─────────────────────────────────────────┤
│ 👤 小红                                 │
│    子任务：首页图标和插画                │
│    要求：风格统一，符合品牌调性          │
│    截止：2024-01-11                      │
└─────────────────────────────────────────┘

请确认是否按此方案执行？
```

#### 9.3.2 进度报告技能

创建文件 `agent/workspace/skills/progress-report/SKILL.md`：

```markdown
---
name: progress-report
description: 跟踪任务进度并生成报告
version: 1.0.0
triggers:
  - "进度怎么样"
  - "任务完成了吗"
  - "汇报一下"
  - "状态如何"
tools:
  - task_status
  - task_list
  - progress_list
---

# 进度报告技能

## 功能说明

查询任务进度，生成可视化进度报告。

## 工作流程

### 1. 查询任务

使用 `task_list` 获取进行中的任务，或使用 `task_status` 查询特定任务。

### 2. 收集进度

对每个任务：
- 获取子任务列表
- 查询每个子任务的状态
- 收集成员的进度报告

### 3. 生成报告

使用可视化格式呈现：

```
📊 任务进度报告

任务：[标题]
状态：[进行中/已完成]
进度：[完成数]/[总数] ([百分比]%)

┌─────────────────────────────────────────┐
│ ✅ [子任务1] - [成员] - 已完成          │
│ 🔄 [子任务2] - [成员] - 进行中 (60%)   │
│ ⏳ [子任务3] - [成员] - 待开始          │
│ ❗ [子任务4] - [成员] - 阻塞            │
└─────────────────────────────────────────┘

阻塞问题：
- [子任务4]：[问题描述]

最后更新：[时间]
```

## 使用示例

**队长**：首页设计任务进度怎么样了？

**我**：
📊 任务进度报告

任务：首页 UI 设计
状态：进行中
进度：1/2 (50%)

┌─────────────────────────────────────────┐
│ ✅ 首页布局设计 - 小明 - 已完成         │
│ 🔄 首页图标和插画 - 小红 - 进行中 (70%) │
└─────────────────────────────────────────┘

最后更新：2024-01-08 15:30
```

### 9.4 技能加载器

在 `agent/runtime/runner.py` 中添加技能加载逻辑：

```python
async def _load_skills(self):
    """加载技能"""
    skills_path = self.workspace_path / "skills"
    if not skills_path.exists():
        return
    
    for skill_dir in skills_path.iterdir():
        if not skill_dir.is_dir():
            continue
        
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            continue
        
        # 解析 SKILL.md
        skill_config = self._parse_skill_md(skill_md)
        
        if skill_config:
            # 注册技能
            self.tool_executor.register_skill(skill_config)
            
            # 如果技能有脚本，加载它们
            scripts_dir = skill_dir / "scripts"
            if scripts_dir.exists():
                await self._load_skill_scripts(skill_config["name"], scripts_dir)

def _parse_skill_md(self, path: Path) -> Optional[Dict]:
    """解析 SKILL.md 文件"""
    import yaml
    
    content = path.read_text(encoding="utf-8")
    
    # 分离 frontmatter 和正文
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None
    
    # 解析 YAML frontmatter
    try:
        frontmatter = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return None
    
    # 提取正文
    body = parts[2].strip()
    
    return {
        **frontmatter,
        "body": body,
        "path": str(path.parent)
    }
```

### 9.5 验收标准

阶段五完成后，应满足：

- [ ] SKILL.md 可以正确解析
- [ ] 技能可以在对话中被触发
- [ ] 内置技能（任务分配、进度报告）可以正常工作
- [ ] 技能可以访问所需的工具

---

## 10. 阶段六：记忆系统

### 10.1 任务清单

- [ ] 实现记忆管理器
- [ ] 实现每日记忆日志
- [ ] 实现记忆搜索（可选：向量搜索）
- [ ] 实现记忆自动更新

### 10.2 记忆管理器

创建文件 `memory/manager.py`：

```python
"""
记忆管理器

负责：
- 短期记忆（对话历史）
- 长期记忆（MEMORY.md）
- 每日记忆（每日日志）
- 记忆搜索
"""

from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class MemoryManager:
    """记忆管理器"""
    
    def __init__(self, workspace_path: Path, data_path: Path):
        self.workspace_path = workspace_path
        self.data_path = data_path
        self.memory_path = workspace_path / "MEMORY.md"
        self.daily_path = data_path / "memory" / "daily"
        
        # 确保目录存在
        self.daily_path.mkdir(parents=True, exist_ok=True)
    
    async def save_daily(self, content: str, category: str = "general"):
        """保存每日记忆"""
        today = datetime.now().strftime("%Y-%m-%d")
        file_path = self.daily_path / f"{today}.md"
        
        # 追加内容
        with open(file_path, "a", encoding="utf-8") as f:
            timestamp = datetime.now().strftime("%H:%M")
            f.write(f"\n## [{timestamp}] {category}\n\n{content}\n")
    
    async def get_daily(self, date: Optional[str] = None) -> str:
        """获取每日记忆"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        file_path = self.daily_path / f"{date}.md"
        
        if file_path.exists():
            return file_path.read_text(encoding="utf-8")
        return ""
    
    async def update_long_term(self, section: str, content: str):
        """更新长期记忆"""
        if not self.memory_path.exists():
            return
        
        memory_content = self.memory_path.read_text(encoding="utf-8")
        
        # 查找并更新指定章节
        # TODO: 实现章节更新逻辑
        
        self.memory_path.write_text(memory_content, encoding="utf-8")
    
    async def search(self, query: str, limit: int = 10) -> List[Dict]:
        """搜索记忆"""
        results = []
        
        # 搜索长期记忆
        if self.memory_path.exists():
            content = self.memory_path.read_text(encoding="utf-8")
            if query.lower() in content.lower():
                results.append({
                    "source": "MEMORY.md",
                    "content": content[:500],
                    "relevance": 1.0
                })
        
        # 搜索每日记忆
        for daily_file in sorted(self.daily_path.glob("*.md"), reverse=True):
            content = daily_file.read_text(encoding="utf-8")
            if query.lower() in content.lower():
                results.append({
                    "source": daily_file.name,
                    "content": content[:500],
                    "relevance": 0.8
                })
            
            if len(results) >= limit:
                break
        
        return results
    
    async def promote_to_long_term(self, daily_content: str):
        """将每日记忆提升为长期记忆"""
        # 分析内容，提取重要信息
        # 更新 MEMORY.md
        pass
```

### 10.3 每日记忆日志

创建文件 `memory/daily.py`：

```python
"""
每日记忆日志

自动记录每天的重要事件和对话
"""

from datetime import datetime
from pathlib import Path
from typing import Optional


class DailyLogger:
    """每日记忆日志"""
    
    def __init__(self, log_dir: Path):
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_today_file(self) -> Path:
        """获取今天的日志文件"""
        today = datetime.now().strftime("%Y-%m-%d")
        return self.log_dir / f"{today}.md"
    
    def log_event(self, event_type: str, content: str):
        """记录事件"""
        file_path = self._get_today_file()
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        entry = f"\n### [{timestamp}] {event_type}\n\n{content}\n"
        
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(entry)
    
    def log_conversation(self, sender: str, content: str, response: str):
        """记录对话"""
        self.log_event(
            "对话",
            f"**{sender}**: {content}\n\n**我**: {response}"
        )
    
    def log_task_action(self, action: str, task_title: str, details: str = ""):
        """记录任务操作"""
        self.log_event(
            "任务",
            f"**{action}**: {task_title}\n\n{details}"
        )
    
    def log_memory_update(self, key: str, value: str):
        """记录记忆更新"""
        self.log_event(
            "记忆",
            f"更新 **{key}**: {value}"
        )
    
    def read_today(self) -> str:
        """读取今天的日志"""
        file_path = self._get_today_file()
        if file_path.exists():
            return file_path.read_text(encoding="utf-8")
        return ""
    
    def read_date(self, date: str) -> str:
        """读取指定日期的日志"""
        file_path = self.log_dir / f"{date}.md"
        if file_path.exists():
            return file_path.read_text(encoding="utf-8")
        return ""
```

### 10.4 验收标准

阶段六完成后，应满足：

- [ ] 每日记忆可以自动记录
- [ ] 长期记忆可以更新
- [ ] 记忆可以被搜索
- [ ] 重要信息可以提升为长期记忆

---

## 11. 阶段七：心跳系统

### 11.1 任务清单

- [ ] 实现心跳调度器
- [ ] 实现定时任务
- [ ] 实现主动检查
- [ ] 实现静默时间

### 11.2 心跳系统

创建文件 `agent/runtime/heartbeat.py`：

```python
"""
心跳系统

负责：
- 定时任务调度
- 主动检查（进度、超时等）
- 静默时间管理
"""

import asyncio
from datetime import datetime, time
from typing import List, Callable, Awaitable, Optional
from loguru import logger


class HeartbeatTask:
    """心跳任务"""
    
    def __init__(
        self,
        name: str,
        handler: Callable[[], Awaitable[None]],
        interval_seconds: int,
        quiet_hours: Optional[tuple] = None
    ):
        self.name = name
        self.handler = handler
        self.interval_seconds = interval_seconds
        self.quiet_hours = quiet_hours
        self.last_run: Optional[datetime] = None


class HeartbeatRunner:
    """心跳运行器"""
    
    def __init__(self, config: dict):
        self.config = config
        self.enabled = config.get("heartbeat", {}).get("enabled", True)
        self.quiet_start = self._parse_time(
            config.get("heartbeat", {}).get("quiet_hours", {}).get("start", "23:00")
        )
        self.quiet_end = self._parse_time(
            config.get("heartbeat", {}).get("quiet_hours", {}).get("end", "08:00")
        )
        self._tasks: List[HeartbeatTask] = []
        self._running = False
    
    def _parse_time(self, time_str: str) -> time:
        """解析时间字符串"""
        parts = time_str.split(":")
        return time(int(parts[0]), int(parts[1]))
    
    def register_task(self, task: HeartbeatTask):
        """注册心跳任务"""
        self._tasks.append(task)
    
    def is_quiet_time(self) -> bool:
        """检查是否在静默时间"""
        now = datetime.now().time()
        
        if self.quiet_start <= self.quiet_end:
            # 同一天内
            return self.quiet_start <= now <= self.quiet_end
        else:
            # 跨午夜
            return now >= self.quiet_start or now <= self.quiet_end
    
    async def start(self):
        """启动心跳"""
        if not self.enabled:
            logger.info("心跳系统已禁用")
            return
        
        self._running = True
        logger.info("心跳系统已启动")
        
        # 注册内置任务
        self._register_builtin_tasks()
        
        # 启动调度循环
        asyncio.create_task(self._run_loop())
    
    async def stop(self):
        """停止心跳"""
        self._running = False
        logger.info("心跳系统已停止")
    
    async def _run_loop(self):
        """调度循环"""
        while self._running:
            now = datetime.now()
            
            # 检查每个任务
            for task in self._tasks:
                # 检查是否在静默时间
                if task.quiet_hours and self.is_quiet_time():
                    continue
                
                # 检查是否到了执行时间
                if task.last_run is None:
                    should_run = True
                else:
                    elapsed = (now - task.last_run).total_seconds()
                    should_run = elapsed >= task.interval_seconds
                
                if should_run:
                    try:
                        await task.handler()
                        task.last_run = now
                    except Exception as e:
                        logger.error(f"心跳任务 {task.name} 执行失败: {e}")
            
            # 每分钟检查一次
            await asyncio.sleep(60)
    
    def _register_builtin_tasks(self):
        """注册内置任务"""
        
        # 每日进度检查（每天 9:00）
        self.register_task(HeartbeatTask(
            name="daily_progress_check",
            handler=self._daily_progress_check,
            interval_seconds=86400,  # 24 小时
            quiet_hours=(self.quiet_start, self.quiet_end)
        ))
        
        # 每日汇总（每天 18:00）
        self.register_task(HeartbeatTask(
            name="daily_summary",
            handler=self._daily_summary,
            interval_seconds=86400,
            quiet_hours=(self.quiet_start, self.quiet_end)
        ))
        
        # 超时检查（每小时）
        self.register_task(HeartbeatTask(
            name="overdue_check",
            handler=self._overdue_check,
            interval_seconds=3600  # 1 小时
        ))
    
    async def _daily_progress_check(self):
        """每日进度检查"""
        logger.info("执行每日进度检查")
        # TODO: 实现进度检查逻辑
        # 1. 查询所有进行中的任务
        # 2. 向成员询问进度
        # 3. 汇总报告给队长
    
    async def _daily_summary(self):
        """每日汇总"""
        logger.info("执行每日汇总")
        # TODO: 实现每日汇总逻辑
        # 1. 统计今日完成的任务
        # 2. 生成日报
        # 3. 发送给队长
    
    async def _overdue_check(self):
        """超时检查"""
        logger.info("执行超时检查")
        # TODO: 实现超时检查逻辑
        # 1. 查询所有任务
        # 2. 检查是否超过截止时间
        # 3. 发送提醒
```

### 11.3 验收标准

阶段七完成后，应满足：

- [ ] 心跳系统可以定时执行任务
- [ ] 静默时间可以正常工作
- [ ] 每日进度检查可以执行
- [ ] 超时检查可以执行

---

## 12. 阶段八：Web 界面

### 12.1 任务清单

- [ ] 创建 Web 路由
- [ ] 创建聊天界面
- [ ] 创建任务看板
- [ ] 创建设置页面

### 12.2 Web 路由

创建文件 `web/routes.py`：

```python
"""
Web 路由

提供 Web 界面的 HTTP 路由
"""

from fastapi import APIRouter, Request, WebSocket
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页"""
    return templates.TemplateResponse("chat.html", {"request": request})


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """任务看板"""
    # TODO: 获取任务数据
    tasks = []
    return templates.TemplateResponse(
        "dashboard.html", 
        {"request": request, "tasks": tasks}
    )


@router.get("/settings", response_class=HTMLResponse)
async def settings(request: Request):
    """设置页面"""
    return templates.TemplateResponse("settings.html", {"request": request})
```

### 12.3 聊天界面

创建文件 `web/templates/chat.html`：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智慧大脑 - 聊天</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 h-screen flex flex-col">
    <!-- 导航栏 -->
    <nav class="bg-white shadow-sm p-4">
        <div class="container mx-auto flex justify-between items-center">
            <h1 class="text-xl font-bold">🧠 智慧大脑</h1>
            <div class="space-x-4">
                <a href="/" class="text-blue-600">聊天</a>
                <a href="/dashboard" class="text-gray-600">看板</a>
                <a href="/settings" class="text-gray-600">设置</a>
            </div>
        </div>
    </nav>
    
    <!-- 聊天区域 -->
    <div class="flex-1 container mx-auto p-4 flex flex-col">
        <!-- 消息列表 -->
        <div id="messages" class="flex-1 overflow-y-auto space-y-4 mb-4">
            <!-- 消息将通过 JavaScript 动态添加 -->
        </div>
        
        <!-- 输入框 -->
        <div class="flex space-x-2">
            <input 
                id="input" 
                type="text" 
                placeholder="输入消息..." 
                class="flex-1 p-2 border rounded-lg"
            >
            <button 
                onclick="sendMessage()" 
                class="px-4 py-2 bg-blue-600 text-white rounded-lg"
            >
                发送
            </button>
        </div>
    </div>
    
    <script>
        let ws = null;
        
        function connect() {
            ws = new WebSocket(`ws://${window.location.host}/ws`);
            
            ws.onmessage = function(event) {
                const data = JSON.parse(event.data);
                addMessage(data.content, 'assistant');
            };
            
            ws.onclose = function() {
                setTimeout(connect, 3000);
            };
        }
        
        function addMessage(content, role) {
            const messages = document.getElementById('messages');
            const div = document.createElement('div');
            div.className = role === 'user' ? 'text-right' : 'text-left';
            div.innerHTML = `
                <span class="inline-block p-2 rounded-lg ${
                    role === 'user' ? 'bg-blue-600 text-white' : 'bg-white'
                }">
                    ${content}
                </span>
            `;
            messages.appendChild(div);
            messages.scrollTop = messages.scrollHeight;
        }
        
        function sendMessage() {
            const input = document.getElementById('input');
            const content = input.value.trim();
            
            if (content && ws) {
                addMessage(content, 'user');
                ws.send(JSON.stringify({
                    type: 'message',
                    content: content
                }));
                input.value = '';
            }
        }
        
        // 回车发送
        document.getElementById('input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
        
        // 连接
        connect();
    </script>
</body>
</html>
```

### 12.4 验收标准

阶段八完成后，应满足：

- [ ] Web 界面可以访问
- [ ] 聊天功能可以正常工作
- [ ] 任务看板可以显示任务
- [ ] 界面美观易用

---

## 13. 阶段九：测试与部署

### 13.1 任务清单

- [ ] 编写单元测试
- [ ] 编写集成测试
- [ ] 更新 Docker 配置
- [ ] 更新文档
- [ ] 部署上线

### 13.2 单元测试

创建文件 `tests/test_agent.py`：

```python
"""
Agent 单元测试
"""

import pytest
from pathlib import Path
from agent.runtime.runner import AgentRunner, Message
from agent.runtime.context import ContextBuilder


@pytest.fixture
def workspace_path(tmp_path):
    """创建临时工作区"""
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    
    # 创建必要的文件
    (workspace / "SOUL.md").write_text("# 测试人格")
    (workspace / "AGENTS.md").write_text("# 测试指令")
    
    return workspace


@pytest.fixture
def context_builder(workspace_path):
    """创建上下文构建器"""
    return ContextBuilder(workspace_path)


class TestContextBuilder:
    """上下文构建器测试"""
    
    @pytest.mark.asyncio
    async def test_load_workspace(self, context_builder):
        """测试加载工作区"""
        workspace = await context_builder.load_workspace()
        
        assert "SOUL.md" in workspace
        assert "AGENTS.md" in workspace
        assert workspace["SOUL.md"] == "# 测试人格"
    
    def test_build_system_prompt(self, context_builder):
        """测试构建系统提示词"""
        workspace = {
            "SOUL.md": "# 人格",
            "AGENTS.md": "# 指令"
        }
        
        prompt = context_builder.build_system_prompt(workspace)
        
        assert "人格" in prompt
        assert "指令" in prompt
```

### 13.3 更新 Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY . .

# 创建数据目录
RUN mkdir -p data/memory/daily logs

# 暴露端口
EXPOSE 8080

# 启动命令
CMD ["python", "-m", "app.main"]
```

### 13.4 更新 README.md

```markdown
# 智慧大脑 TeamBrain

> AI 驱动的团队协作 Agent

## 功能特性

- 🤖 **智能任务分配**：AI 分析任务并自动分配给合适的成员
- 📊 **进度跟踪**：实时跟踪任务进度，自动生成报告
- 💬 **多通道支持**：飞书、企业微信、Web Chat
- 🧠 **持久记忆**：记住团队成员技能和历史任务
- ⏰ **主动提醒**：定时检查进度，超时自动提醒

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境

```bash
cp .env.example .env
# 编辑 .env 填写配置
```

### 3. 初始化数据库

```bash
python scripts/init_db.py
```

### 4. 启动服务

```bash
python -m app.main
```

## 文档

- [改造计划](REFACTOR_PLAN.md)
- [API 文档](docs/api.md)
- [部署指南](docs/deployment.md)
```

### 13.5 验收标准

阶段九完成后，应满足：

- [ ] 单元测试通过
- [ ] 集成测试通过
- [ ] Docker 可以正常构建和运行
- [ ] 文档完整准确
- [ ] 可以成功部署

---

## 14. 验收标准

### 14.1 功能验收

| 功能 | 验收标准 | 状态 |
|------|----------|------|
| Agent 工作区 | SOUL.md/AGENTS.md 可以加载 | ⬜ |
| 消息处理 | 可以接收和回复消息 | ⬜ |
| 任务分配 | 可以分析任务并生成分工方案 | ⬜ |
| 进度跟踪 | 可以查询和汇报任务进度 | ⬜ |
| 多通道 | 飞书和 Web Chat 可以同时工作 | ⬜ |
| 技能系统 | 技能可以被触发和执行 | ⬜ |
| 记忆系统 | 记忆可以保存和查询 | ⬜ |
| 心跳系统 | 定时任务可以执行 | ⬜ |
| Web 界面 | 可以通过浏览器访问 | ⬜ |

### 14.2 性能验收

| 指标 | 目标 | 状态 |
|------|------|------|
| 响应时间 | < 3秒 | ⬜ |
| 并发支持 | > 10 用户 | ⬜ |
| 可用性 | > 99% | ⬜ |

### 14.3 代码质量验收

| 指标 | 目标 | 状态 |
|------|------|------|
| 测试覆盖率 | > 70% | ⬜ |
| 代码规范 | 无 lint 错误 | ⬜ |
| 文档完整 | 所有公开接口有文档 | ⬜ |

---

## 15. 进度跟踪

### 当前进度

| 阶段 | 状态 | 开始时间 | 完成时间 | 备注 |
|------|------|----------|----------|------|
| 阶段一：核心架构搭建 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | 目录结构、工作区文件、配置系统 |
| 阶段二：Agent 运行时 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | Runner、Context、ToolExecutor、Heartbeat |
| 阶段三：工具系统 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | 工具基类、数据库工具、消息工具 |
| 阶段四：通道系统 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | Gateway、Router、飞书、WebChat |
| 阶段五：技能系统 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | SkillLoader、SKILL.md 解析 |
| 阶段六：记忆系统 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | MemoryManager、DailyLogger |
| 阶段七：心跳系统 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | HeartbeatRunner、定时任务 |
| 阶段八：Web 界面 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | 聊天、看板、设置页面 |
| 阶段九：测试与验证 | ✅ 已完成 | 2026-05-03 | 2026-05-03 | 代码验证通过 |

### 如何继续工作

如果你要继续这个改造工作，请：

1. **阅读本文档**，了解整体架构和每个阶段的任务
2. **检查当前进度**，找到下一个待完成的阶段
3. **按照验收标准**完成每个阶段的任务
4. **更新进度表**，记录完成情况

### 注意事项

- 每个阶段的代码都应该可以独立测试
- 保持向后兼容，不要破坏现有功能
- 遇到问题及时记录和沟通
- 重要决策请记录在文档中

---

*文档版本: 2.0.0*
*最后更新: 2026-05-03*
*维护者: 智慧大脑团队*
