import json
from typing import List, Optional
from loguru import logger
from app.agents.base import BaseAgent
from app.agents.prompts import BRAIN_SYSTEM_PROMPT
from app.db.models import Member, Conversation
from app.db import crud
from app.db.database import async_session
from app.feishu.client import feishu_client


class BrainAgent(BaseAgent):
    def __init__(self):
        super().__init__("brain")

    def _build_member_profiles(self, members: List[Member]) -> str:
        profiles = []
        for m in members:
            skills = json.loads(m.skills) if m.skills else []
            profile = f"- {m.name}（ID: {m.feishu_user_id}）\n"
            profile += f"  技能：{', '.join(skills) if skills else '未设置'}\n"
            if m.strengths:
                profile += f"  优势：{m.strengths}\n"
            if m.weaknesses:
                profile += f"  短板：{m.weaknesses}\n"
            profiles.append(profile)
        return "\n".join(profiles) if profiles else "暂无成员信息"

    def _build_system_prompt(self, members: List[Member]) -> str:
        member_profiles = self._build_member_profiles(members)
        return BRAIN_SYSTEM_PROMPT.format(member_profiles=member_profiles)

    async def process_message(
        self,
        sender_id: str,
        message: str,
        history: List[Conversation],
    ) -> str:
        async with async_session() as session:
            members = await crud.get_all_active_members(session)

        system_prompt = self._build_system_prompt(members)
        response = await self.get_response(system_prompt, history, message)

        if "确认" in message and ("开始" in message or len(message) <= 4):
            await self._handle_confirmation(sender_id)

        return response

    async def _handle_confirmation(self, captain_id: str):
        logger.info(f"Captain confirmed task assignment, distributing to sub-agents...")

    async def assign_task_to_member(
        self,
        member: Member,
        task_title: str,
        task_description: str,
        requirements: str,
        deadline: str = None,
    ) -> bool:
        try:
            message = f"🎯 你有新的任务分配\n\n"
            message += f"📋 任务：{task_title}\n\n"
            message += f"📝 详情：{task_description}\n\n"
            if requirements:
                message += f"✅ 要求：{requirements}\n\n"
            if deadline:
                message += f"⏰ 截止时间：{deadline}\n\n"
            message += f"有问题可以随时问我，完成后告诉我"完成"即可。"

            await feishu_client.send_text_to_user(member.feishu_user_id, message)
            return True
        except Exception as e:
            logger.error(f"Failed to assign task to {member.name}: {e}")
            return False

    async def notify_captain_progress(self, captain_id: str, progress_summary: str):
        try:
            await feishu_client.send_text_to_user(captain_id, progress_summary)
        except Exception as e:
            logger.error(f"Failed to notify captain: {e}")


brain_agent = BrainAgent()
