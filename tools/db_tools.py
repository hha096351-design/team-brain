"""
数据库工具

提供任务和成员的 CRUD 操作
"""

import json
from typing import Optional, List, Dict, Any
from .base import tool
from agent.runtime.tool_executor import ToolExecutor, Tool


# 任务相关工具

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
    from app.db.database import async_session
    from app.db.crud import create_task
    
    async with async_session() as session:
        task = await create_task(
            session=session,
            title=title,
            description=description,
            context=context,
            deadline=deadline
        )
        return {"task_id": task.id, "title": task.title, "status": task.status}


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
    from app.db.database import async_session
    from app.db.crud import get_task_by_id, get_subtasks_by_task_id
    
    async with async_session() as session:
        task = await get_task_by_id(session, task_id)
        if not task:
            raise ValueError(f"任务 {task_id} 不存在")
        
        subtasks = await get_subtasks_by_task_id(session, task_id)
        
        return {
            "task_id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "deadline": task.deadline.isoformat() if task.deadline else None,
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
            "status": {"type": "string", "description": "按状态过滤 (created/in_progress/completed)"},
            "limit": {"type": "integer", "description": "返回数量限制"},
        }
    }
)
async def task_list(
    status: Optional[str] = None,
    limit: int = 20
) -> List[Dict[str, Any]]:
    """列出任务"""
    from app.db.database import async_session
    from app.db.models import Task
    from sqlalchemy import select
    
    async with async_session() as session:
        query = select(Task)
        
        if status:
            query = query.where(Task.status == status)
        
        query = query.order_by(Task.created_at.desc()).limit(limit)
        
        result = await session.execute(query)
        tasks = result.scalars().all()
        
        return [
            {
                "task_id": t.id,
                "title": t.title,
                "status": t.status,
                "created_at": t.created_at.isoformat() if t.created_at else None
            }
            for t in tasks
        ]


@tool(
    name="task_update",
    description="更新任务状态",
    parameters={
        "type": "object",
        "properties": {
            "task_id": {"type": "integer", "description": "任务ID"},
            "status": {"type": "string", "description": "新状态 (created/in_progress/completed)"},
        },
        "required": ["task_id", "status"]
    }
)
async def task_update(task_id: int, status: str) -> Dict[str, Any]:
    """更新任务状态"""
    from app.db.database import async_session
    from app.db.crud import update_task_status
    
    async with async_session() as session:
        await update_task_status(session, task_id, status)
        return {"task_id": task_id, "status": status, "success": True}


# 子任务相关工具

@tool(
    name="subtask_create",
    description="创建子任务",
    parameters={
        "type": "object",
        "properties": {
            "task_id": {"type": "integer", "description": "主任务ID"},
            "member_id": {"type": "integer", "description": "负责人ID"},
            "title": {"type": "string", "description": "子任务标题"},
            "description": {"type": "string", "description": "子任务描述"},
            "requirements": {"type": "string", "description": "具体要求"},
        },
        "required": ["task_id", "member_id", "title"]
    }
)
async def subtask_create(
    task_id: int,
    member_id: int,
    title: str,
    description: str = "",
    requirements: str = ""
) -> Dict[str, Any]:
    """创建子任务"""
    from app.db.database import async_session
    from app.db.crud import create_subtask
    
    async with async_session() as session:
        subtask = await create_subtask(
            session=session,
            task_id=task_id,
            member_id=member_id,
            title=title,
            description=description,
            requirements=requirements
        )
        return {
            "subtask_id": subtask.id,
            "task_id": subtask.task_id,
            "member_id": subtask.member_id,
            "title": subtask.title,
            "status": subtask.status
        }


@tool(
    name="subtask_update",
    description="更新子任务状态",
    parameters={
        "type": "object",
        "properties": {
            "subtask_id": {"type": "integer", "description": "子任务ID"},
            "status": {"type": "string", "description": "新状态 (pending/in_progress/completed)"},
        },
        "required": ["subtask_id", "status"]
    }
)
async def subtask_update(subtask_id: int, status: str) -> Dict[str, Any]:
    """更新子任务状态"""
    from app.db.database import async_session
    from app.db.crud import update_subtask_status
    
    async with async_session() as session:
        await update_subtask_status(session, subtask_id, status)
        return {"subtask_id": subtask_id, "status": status, "success": True}


# 成员相关工具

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
    from app.db.database import async_session
    from app.db.crud import get_all_active_members
    from app.db.models import Member
    from sqlalchemy import select
    
    async with async_session() as session:
        if status == "active":
            members = await get_all_active_members(session)
        else:
            result = await session.execute(select(Member))
            members = result.scalars().all()
        
        return [
            {
                "member_id": m.id,
                "name": m.name,
                "feishu_user_id": m.feishu_user_id,
                "skills": json.loads(m.skills) if m.skills else [],
                "strengths": m.strengths,
                "weaknesses": m.weaknesses,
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
    from app.db.database import async_session
    from app.db.crud import get_member_by_id
    
    async with async_session() as session:
        member = await get_member_by_id(session, member_id)
        if not member:
            raise ValueError(f"成员 {member_id} 不存在")
        
        return {
            "member_id": member.id,
            "name": member.name,
            "skills": json.loads(member.skills) if member.skills else [],
            "strengths": member.strengths,
            "weaknesses": member.weaknesses,
            "status": member.status
        }


@tool(
    name="member_add",
    description="添加团队成员",
    parameters={
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "成员姓名"},
            "feishu_user_id": {"type": "string", "description": "飞书用户ID"},
            "feishu_name": {"type": "string", "description": "飞书显示名"},
            "skills": {"type": "array", "items": {"type": "string"}, "description": "技能列表"},
        },
        "required": ["name", "feishu_user_id"]
    }
)
async def member_add(
    name: str,
    feishu_user_id: str,
    feishu_name: str = "",
    skills: List[str] = None
) -> Dict[str, Any]:
    """添加成员"""
    from app.db.database import async_session
    from app.db.crud import create_member
    
    async with async_session() as session:
        member = await create_member(
            session=session,
            name=name,
            feishu_user_id=feishu_user_id,
            feishu_name=feishu_name or name,
            skills=skills or []
        )
        return {
            "member_id": member.id,
            "name": member.name,
            "feishu_user_id": member.feishu_user_id,
            "status": member.status
        }


# 进度报告工具

@tool(
    name="progress_create",
    description="创建进度报告",
    parameters={
        "type": "object",
        "properties": {
            "subtask_id": {"type": "integer", "description": "子任务ID"},
            "member_id": {"type": "integer", "description": "报告人ID"},
            "content": {"type": "string", "description": "报告内容"},
            "status": {"type": "string", "description": "当前状态"},
        },
        "required": ["subtask_id", "member_id", "content"]
    }
)
async def progress_create(
    subtask_id: int,
    member_id: int,
    content: str,
    status: str = ""
) -> Dict[str, Any]:
    """创建进度报告"""
    from app.db.database import async_session
    from app.db.crud import create_progress_report
    
    async with async_session() as session:
        report = await create_progress_report(
            session=session,
            subtask_id=subtask_id,
            member_id=member_id,
            content=content,
            status=status
        )
        return {
            "report_id": report.id,
            "subtask_id": report.subtask_id,
            "member_id": report.member_id,
            "created_at": report.created_at.isoformat() if report.created_at else None
        }


@tool(
    name="progress_list",
    description="列出进度报告",
    parameters={
        "type": "object",
        "properties": {
            "subtask_id": {"type": "integer", "description": "子任务ID"},
        },
        "required": ["subtask_id"]
    }
)
async def progress_list(subtask_id: int) -> List[Dict[str, Any]]:
    """列出进度报告"""
    from app.db.database import async_session
    from app.db.crud import get_progress_reports_by_subtask
    
    async with async_session() as session:
        reports = await get_progress_reports_by_subtask(session, subtask_id)
        
        return [
            {
                "report_id": r.id,
                "subtask_id": r.subtask_id,
                "member_id": r.member_id,
                "content": r.content,
                "status": r.status,
                "created_at": r.created_at.isoformat() if r.created_at else None
            }
            for r in reports
        ]


async def register_db_tools(executor: ToolExecutor):
    """注册数据库工具"""
    tools = [
        task_create,
        task_status,
        task_list,
        task_update,
        subtask_create,
        subtask_update,
        member_list,
        member_skills,
        member_add,
        progress_create,
        progress_list,
    ]
    
    for func in tools:
        meta = getattr(func, "_tool_meta", None)
        if meta:
            executor.register_tool(Tool(
                name=meta["name"],
                description=meta["description"],
                parameters=meta["parameters"],
                handler=func
            ))
