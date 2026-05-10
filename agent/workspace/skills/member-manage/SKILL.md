---
name: member-manage
description: 管理团队成员信息
version: 1.0.0
triggers:
  - "添加成员"
  - "查看成员"
  - "更新成员"
  - "成员列表"
tools:
  - member_list
  - member_add
  - member_update
  - member_skills
---

# 成员管理技能

## 功能说明

管理团队成员的基本信息、技能和状态。

## 工作流程

### 1. 查看成员

使用 `member_list` 获取成员列表，格式化显示：

```
👥 团队成员

| 成员 | 技能 | 状态 |
|------|------|------|
| 小明 | UI设计, Figma | ✅ 活跃 |
| 小红 | 前端开发, React | ✅ 活跃 |
| 小刚 | 后端开发, Python | ⏸️ 休息 |
```

### 2. 添加成员

当队长说"添加成员"时：
1. 询问成员姓名和飞书ID
2. 使用 `member_add` 创建记录
3. 询问技能信息
4. 使用 `member_update` 更新技能

### 3. 更新成员

支持更新：
- 技能信息
- 优势/短板描述
- 状态（活跃/休息/离开）
