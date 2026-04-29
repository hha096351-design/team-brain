from typing import List, Optional
from app.db.models import Conversation
from app.db import crud
from app.db.database import async_session
from app.config import settings


class MemoryManager:
    def __init__(self):
        self.max_history = settings.conversation.max_history
        self.summary_threshold = settings.conversation.summary_threshold

    async def get_history(
        self,
        feishu_user_id: str,
        agent_type: str,
        limit: int = None,
    ) -> List[Conversation]:
        if limit is None:
            limit = self.max_history

        async with async_session() as session:
            return await crud.get_conversation_history(session, feishu_user_id, agent_type, limit)

    async def save_message(
        self,
        feishu_user_id: str,
        role: str,
        content: str,
        agent_type: str,
        task_id: int = None,
    ) -> None:
        async with async_session() as session:
            await crud.save_conversation(session, feishu_user_id, role, content, agent_type, task_id)

    async def get_context_window(
        self,
        feishu_user_id: str,
        agent_type: str,
    ) -> List[dict]:
        history = await self.get_history(feishu_user_id, agent_type)

        messages = []
        for conv in history:
            messages.append({
                "role": conv.role,
                "content": conv.content,
            })

        return messages


memory_manager = MemoryManager()
