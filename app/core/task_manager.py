import json
from typing import List, Optional, Dict
from datetime import datetime
from loguru import logger
from app.db import crud
from app.db.database import async_session
from app.db.models import Task, SubTask, Member


class TaskManager:
    async def create_task_with_subtasks(
        self,
        title: str,
        description: str,
        context: str,
        created_by: str,
        deadline: datetime = None,
        subtasks_data: List[Dict] = None,
    ) -> Task:
        async with async_session() as session:
            task = await crud.create_task(
                session,
                title=title,
                description=description,
                context=context,
                created_by=created_by,
                deadline=deadline,
            )

            if subtasks_data:
                for st in subtasks_data:
                    await crud.create_subtask(
                        session,
                        task_id=task.id,
                        member_id=st["member_id"],
                        title=st["title"],
                        description=st.get("description"),
                        requirements=st.get("requirements"),
                    )

            logger.info(f"Created task '{title}' with {len(subtasks_data or [])} subtasks")
            return task

    async def get_task_progress(self, task_id: int) -> Dict:
        async with async_session() as session:
            task = await crud.get_task_by_id(session, task_id)
            if not task:
                return {"error": "Task not found"}

            subtasks = await crud.get_subtasks_by_task_id(session, task_id)

            total = len(subtasks)
            completed = sum(1 for st in subtasks if st.status == "completed")
            in_progress = sum(1 for st in subtasks if st.status == "in_progress")
            pending = sum(1 for st in subtasks if st.status == "pending")

            return {
                "task_id": task.id,
                "title": task.title,
                "status": task.status,
                "total_subtasks": total,
                "completed": completed,
                "in_progress": in_progress,
                "pending": pending,
                "progress_percentage": round(completed / total * 100, 1) if total > 0 else 0,
                "subtasks": [
                    {
                        "id": st.id,
                        "title": st.title,
                        "status": st.status,
                        "member_id": st.member_id,
                    }
                    for st in subtasks
                ],
            }

    async def format_progress_board(self, task_id: int) -> str:
        progress = await self.get_task_progress(task_id)

        if "error" in progress:
            return progress["error"]

        board = f"📊 任务进度看板\n"
        board += f"━━━━━━━━━━━━━━━━\n"
        board += f"📋 任务：{progress['title']}\n"
        board += f"📈 总进度：{progress['progress_percentage']}%\n"
        board += f"━━━━━━━━━━━━━━━━\n\n"

        for st in progress["subtasks"]:
            status_icon = {"completed": "✅", "in_progress": "🔄", "pending": "⏳"}.get(st["status"], "❓")
            board += f"{status_icon} {st['title']}\n"

        board += f"\n━━━━━━━━━━━━━━━━\n"
        board += f"✅ 已完成：{progress['completed']}/{progress['total_subtasks']}\n"
        board += f"🔄 进行中：{progress['in_progress']}\n"
        board += f"⏳ 待处理：{progress['pending']}"

        return board


task_manager = TaskManager()
