from typing import Optional
from loguru import logger
from app.config import settings
from app.db import crud
from app.db.database import async_session
from app.agents.brain import brain_agent
from app.agents.sub_agent import get_sub_agent
from app.feishu.client import feishu_client


class MessageRouter:
    def __init__(self):
        self.captain_id = settings.team.captain_feishu_id

    async def route_message(
        self,
        sender_id: str,
        message_id: str,
        chat_id: str,
        chat_type: str,
        message_type: str,
        text: str,
        raw_content: dict,
    ):
        try:
            if sender_id == self.captain_id:
                await self._handle_captain_message(sender_id, message_id, text)
            else:
                await self._handle_member_message(sender_id, message_id, text)
        except Exception as e:
            logger.error(f"Error routing message: {e}")
            try:
                await feishu_client.reply_message(message_id, "抱歉，处理消息时出现错误，请稍后再试。")
            except Exception:
                pass

    async def _handle_captain_message(self, sender_id: str, message_id: str, text: str):
        logger.info(f"Processing captain message: {text[:50]}...")

        async with async_session() as session:
            history = await crud.get_conversation_history(session, sender_id, "brain", limit=20)

            await crud.save_conversation(session, sender_id, "user", text, "brain")

            response = await brain_agent.process_message(sender_id, text, history)

            await crud.save_conversation(session, sender_id, "assistant", response, "brain")

        await feishu_client.reply_message(message_id, response)

    async def _handle_member_message(self, sender_id: str, message_id: str, text: str):
        logger.info(f"Processing member message from {sender_id}: {text[:50]}...")

        async with async_session() as session:
            member = await crud.get_member_by_feishu_id(session, sender_id)
            if not member:
                await feishu_client.reply_message(message_id, "你好，你还没有在系统中注册，请联系队长添加你的信息。")
                return

            history = await crud.get_conversation_history(session, sender_id, "sub_agent", limit=20)

            await crud.save_conversation(session, sender_id, "user", text, "sub_agent")

            sub_agent = get_sub_agent(member)
            response = await sub_agent.process_message(text, history)

            await crud.save_conversation(session, sender_id, "assistant", response, "sub_agent")

        await feishu_client.reply_message(message_id, response)


message_router = MessageRouter()
