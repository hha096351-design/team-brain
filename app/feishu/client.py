import httpx
import json
from typing import Optional
from loguru import logger
from app.config import settings


class FeishuClient:
    BASE_URL = "https://open.feishu.cn/open-apis"

    def __init__(self):
        self.app_id = settings.feishu.app_id
        self.app_secret = settings.feishu.app_secret
        self._tenant_token: Optional[str] = None

    async def _get_tenant_token(self) -> str:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.BASE_URL}/auth/v3/tenant_access_token/internal",
                json={"app_id": self.app_id, "app_secret": self.app_secret},
            )
            data = resp.json()
            if data.get("code") != 0:
                raise Exception(f"Failed to get tenant token: {data}")
            self._tenant_token = data["tenant_access_token"]
            return self._tenant_token

    async def _get_headers(self) -> dict:
        if not self._tenant_token:
            await self._get_tenant_token()
        return {"Authorization": f"Bearer {self._tenant_token}"}

    async def reply_message(self, message_id: str, content: str, msg_type: str = "text") -> dict:
        headers = await self._get_headers()
        payload = {"content": content, "msg_type": msg_type}
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.BASE_URL}/im/v1/messages/{message_id}/reply",
                headers=headers,
                json=payload,
            )
            data = resp.json()
            if data.get("code") != 0:
                logger.error(f"Failed to reply message: {data}")
            return data

    async def create_message(self, receive_id: str, content: str, msg_type: str = "text", receive_id_type: str = "open_id") -> dict:
        headers = await self._get_headers()
        payload = {"receive_id": receive_id, "content": content, "msg_type": msg_type}
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.BASE_URL}/im/v1/messages?receive_id_type={receive_id_type}",
                headers=headers,
                json=payload,
            )
            data = resp.json()
            if data.get("code") != 0:
                logger.error(f"Failed to create message: {data}")
            return data

    async def get_user_info(self, user_id: str, user_id_type: str = "open_id") -> dict:
        headers = await self._get_headers()
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.BASE_URL}/contact/v3/users/{user_id}?user_id_type={user_id_type}",
                headers=headers,
            )
            data = resp.json()
            if data.get("code") != 0:
                logger.error(f"Failed to get user info: {data}")
            return data

    async def send_text_to_user(self, open_id: str, text: str) -> dict:
        content = json.dumps({"text": text})
        return await self.create_message(open_id, content, "text", "open_id")

    async def send_card_to_user(self, open_id: str, card: dict) -> dict:
        content = json.dumps(card)
        return await self.create_message(open_id, content, "interactive", "open_id")


feishu_client = FeishuClient()
