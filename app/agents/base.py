from typing import List, Dict, Optional
from loguru import logger
from app.agents.llm import llm_client
from app.db.models import Conversation


class BaseAgent:
    def __init__(self, agent_type: str):
        self.agent_type = agent_type
        self.llm = llm_client

    async def get_response(
        self,
        system_prompt: str,
        history: List[Conversation],
        user_message: str,
    ) -> str:
        messages = [{"role": "system", "content": system_prompt}]

        for conv in history:
            messages.append({"role": conv.role, "content": conv.content})

        messages.append({"role": "user", "content": user_message})

        try:
            response = await self.llm.chat(messages)
            return response
        except Exception as e:
            logger.error(f"Agent {self.agent_type} LLM call failed: {e}")
            return "抱歉，AI服务暂时不可用，请稍后再试。"

    async def get_response_stream(
        self,
        system_prompt: str,
        history: List[Conversation],
        user_message: str,
    ):
        messages = [{"role": "system", "content": system_prompt}]

        for conv in history:
            messages.append({"role": conv.role, "content": conv.content})

        messages.append({"role": "user", "content": user_message})

        try:
            async for chunk in self.llm.chat_stream(messages):
                yield chunk
        except Exception as e:
            logger.error(f"Agent {self.agent_type} LLM stream failed: {e}")
            yield "抱歉，AI服务暂时不可用，请稍后再试。"
