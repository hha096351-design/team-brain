import json
from typing import List, Optional
from loguru import logger
from app.agents.base import BaseAgent
from app.agents.prompts import SUB_AGENT_SYSTEM_PROMPT
from app.db.models import Member, SubTask, Conversation
from app.db import crud
from app.db.database import async_session
from app.feishu.client import feishu_client
from app.config import settings


class SubAgent(BaseAgent):
    def __init__(self, member: Member):
        super().__init__(f"sub_agent_{member.feishu_user_id}")
        self.member = member
        self._current_subtask: Optional[SubTask] = None

    def _build_system_prompt(self, task_context: str = "暂无任务") -> str:
        return SUB_AGENT_SYSTEM_PROMPT.format(
            member_name=self.member.name,
            member_strengths=self.member.strengths or "未设置",
            task_context=task_context,
        )

    async def process_message(
        self,
        message: str,
        history: List[Conversation],
    ) -> str:
        task_context = "暂无任务"
        if self._current_subtask:
            task_context = f"任务：{self._current_subtask.title}\n"
            task_context += f"描述：{self._current_subtask.description}\n"
            if self._current_subtask.requirements:
                task_context += f"要求：{self._current_subtask.requirements}"

        system_prompt = self._build_system_prompt(task_context)

        if any(keyword in message for keyword in ["完成", "做完了", "搞定了", "finished"]):
            await self._handle_completion(message)
            return f"太棒了！🎉 我已经通知主代理你完成了任务。辛苦了！"

        if any(keyword in message for keyword in ["问题", "困难", "卡住", "help"]):
            return await self.get_response(system_prompt, history, message) + "\n\n如果这个问题无法解决，我可以帮你上报给主代理。"

        return await self.get_response(system_prompt, history, message)

    async def _handle_completion(self, message: str):
        if not self._current_subtask:
            return

        async with async_session() as session:
            await crud.update_subtask_status(session, self._current_subtask.id, "completed")
            await crud.create_progress_report(
                session,
                subtask_id=self._current_subtask.id,
                member_id=self.member.id,
                content=message,
                status="completed",
            )

        captain_id = settings.team.captain_feishu_id
        notification = f"✅ {self.member.name} 完成了任务：{self._current_subtask.title}"
        await feishu_client.send_text_to_user(captain_id, notification)

    async def assign_subtask(self, subtask: SubTask):
        self._current_subtask = subtask
        logger.info(f"Assigned subtask '{subtask.title}' to {self.member.name}")


_sub_agents = {}


def get_sub_agent(member: Member) -> SubAgent:
    if member.feishu_user_id not in _sub_agents:
        _sub_agents[member.feishu_user_id] = SubAgent(member)
    return _sub_agents[member.feishu_user_id]
