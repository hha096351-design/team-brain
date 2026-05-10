"""
任务管理 API 路由
"""

import json
from fastapi import APIRouter, Request, HTTPException
from typing import Optional
from app.db.database import get_session
from app.db.crud import (
    get_task_by_id, get_all_tasks, create_task, update_task_status,
    get_subtasks_by_task_id, create_subtask, update_subtask_status,
    get_member_by_id, get_all_active_members,
)
from app.auth import require_login

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("/")
async def list_tasks(request: Request, status: Optional[str] = None):
    user = await require_login(request)
    async for session in get_session():
        tasks = await get_all_tasks(session, status=status)
        result = []
        for t in tasks:
            subtasks = await get_subtasks_by_task_id(session, t.id)
            assigned_members = []
            for st in subtasks:
                if st.member_id:
                    m = await get_member_by_id(session, st.member_id)
                    if m:
                        assigned_members.append(m.name)
            result.append({
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "context": t.context,
                "status": t.status,
                "created_by": t.created_by,
                "deadline": t.deadline.isoformat() if t.deadline else None,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "subtask_count": len(subtasks),
                "assigned_members": assigned_members,
            })
        return result


@router.get("/{task_id}")
async def get_task_detail(task_id: int, request: Request):
    user = await require_login(request)
    async for session in get_session():
        task = await get_task_by_id(session, task_id)
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        subtasks = await get_subtasks_by_task_id(session, task_id)
        subtask_list = []
        for st in subtasks:
            member = await get_member_by_id(session, st.member_id) if st.member_id else None
            subtask_list.append({
                "id": st.id,
                "title": st.title,
                "description": st.description,
                "requirements": st.requirements,
                "status": st.status,
                "member_id": st.member_id,
                "member_name": member.name if member else None,
                "created_at": st.created_at.isoformat() if st.created_at else None,
            })
        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "context": task.context,
            "status": task.status,
            "created_by": task.created_by,
            "deadline": task.deadline.isoformat() if task.deadline else None,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "subtasks": subtask_list,
        }


@router.post("/")
async def create_new_task(request: Request):
    user = await require_login(request)
    body = await request.json()
    async for session in get_session():
        task = await create_task(
            session,
            title=body["title"],
            description=body.get("description"),
            context=body.get("context"),
            created_by=str(user.id),
            deadline=body.get("deadline"),
        )
        return {"success": True, "id": task.id}


@router.put("/{task_id}/status")
async def update_status(task_id: int, request: Request):
    user = await require_login(request)
    body = await request.json()
    async for session in get_session():
        task = await get_task_by_id(session, task_id)
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        await update_task_status(session, task_id, body["status"])
        return {"success": True, "message": "状态已更新"}


@router.get("/members/list")
async def list_members(request: Request):
    user = await require_login(request)
    async for session in get_session():
        members = await get_all_active_members(session)
        return [{
            "id": m.id,
            "name": m.name,
            "skills": json.loads(m.skills) if m.skills else [],
            "strengths": m.strengths,
            "status": m.status,
        } for m in members]


@router.get("/stats/overview")
async def task_stats(request: Request):
    user = await require_login(request)
    async for session in get_session():
        all_tasks = await get_all_tasks(session)
        stats = {
            "total": len(all_tasks),
            "created": sum(1 for t in all_tasks if t.status == "created"),
            "assigned": sum(1 for t in all_tasks if t.status == "assigned"),
            "in_progress": sum(1 for t in all_tasks if t.status == "in_progress"),
            "completed": sum(1 for t in all_tasks if t.status == "completed"),
            "cancelled": sum(1 for t in all_tasks if t.status == "cancelled"),
        }
        return stats
