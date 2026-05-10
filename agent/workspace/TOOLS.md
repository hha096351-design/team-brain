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
