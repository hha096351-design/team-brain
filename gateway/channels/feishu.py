"""
飞书通道

从 app/feishu/ 迁移，适配新的通道接口
"""

import json
import hashlib
from typing import Optional, Set
from fastapi import Request, BackgroundTasks
from loguru import logger

from .base import BaseChannel, IncomingMessage, OutgoingMessage


class FeishuCrypto:
    """飞书加解密工具"""
    
    @staticmethod
    def verify_signature(verification_token: str, timestamp: str, nonce: str, body: str, signature: str) -> bool:
        """验证签名"""
        content = timestamp + nonce + verification_token + body
        calculated_signature = hashlib.sha256(content.encode("utf-8")).hexdigest()
        return calculated_signature == signature


class FeishuChannel(BaseChannel):
    """飞书通道"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.app_id = config.get("app_id", "")
        self.app_secret = config.get("app_secret", "")
        self.verification_token = config.get("verification_token", "")
        self.encrypt_key = config.get("encrypt_key", "")
        self._event_cache: Set[str] = set()
        self._access_token: Optional[str] = None
    
    @property
    def name(self) -> str:
        return "feishu"
    
    async def start(self):
        """启动通道"""
        logger.info("飞书通道已启动")
    
    async def stop(self):
        """停止通道"""
        logger.info("飞书通道已停止")
    
    async def send(self, user_id: str, message: OutgoingMessage):
        """发送消息"""
        import httpx
        
        if not self._access_token:
            await self._refresh_token()
        
        url = "https://open.feishu.cn/open-apis/im/v1/messages"
        headers = {
            "Authorization": f"Bearer {self._access_token}",
            "Content-Type": "application/json"
        }
        params = {"receive_id_type": "open_id"}
        payload = {
            "receive_id": user_id,
            "msg_type": "text",
            "content": json.dumps({"text": message.content})
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers, params=params)
            data = response.json()
            
            if data.get("code") != 0:
                logger.error(f"发送消息失败: {data}")
                raise Exception(f"发送消息失败: {data.get('msg')}")
    
    async def reply(self, message_id: str, message: OutgoingMessage):
        """回复消息"""
        import httpx
        
        if not self._access_token:
            await self._refresh_token()
        
        url = f"https://open.feishu.cn/open-apis/im/v1/messages/{message_id}/reply"
        headers = {
            "Authorization": f"Bearer {self._access_token}",
            "Content-Type": "application/json"
        }
        payload = {
            "msg_type": "text",
            "content": json.dumps({"text": message.content})
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
            data = response.json()
            
            if data.get("code") != 0:
                logger.error(f"回复消息失败: {data}")
                raise Exception(f"回复消息失败: {data.get('msg')}")
    
    async def handle_webhook(self, request: Request, background_tasks: BackgroundTasks):
        """处理飞书 Webhook"""
        body = await request.body()
        body_str = body.decode("utf-8")
        
        # 获取签名
        timestamp = request.headers.get("X-Lark-Request-Timestamp", "")
        nonce = request.headers.get("X-Lark-Request-Nonce", "")
        signature = request.headers.get("X-Lark-Signature", "")
        
        # 验证签名
        if signature and self.verification_token:
            if not FeishuCrypto.verify_signature(
                self.verification_token, timestamp, nonce, body_str, signature
            ):
                logger.warning("飞书签名验证失败")
                return {"code": 403, "msg": "Invalid signature"}
        
        # 解析请求体
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            return {"code": 400, "msg": "Invalid JSON"}
        
        # URL 验证
        if "challenge" in data:
            return {"challenge": data["challenge"]}
        
        # 事件去重
        header = data.get("header", {})
        event_id = header.get("event_id", "")
        event_type = header.get("event_type", "")
        
        if event_id in self._event_cache:
            return {"code": 0}
        self._event_cache.add(event_id)
        
        # 清理缓存
        if len(self._event_cache) > 10000:
            self._event_cache.clear()
        
        # 处理消息事件
        if event_type == "im.message.receive_v1":
            background_tasks.add_task(self._process_message_event, data.get("event", {}))
        
        return {"code": 0}
    
    async def _process_message_event(self, event: dict):
        """处理消息事件"""
        try:
            message = event.get("message", {})
            sender = event.get("sender", {})
            
            message_id = message.get("message_id", "")
            sender_id = sender.get("sender_id", {}).get("open_id", "")
            sender_name = sender.get("sender_id", {}).get("name", "")
            
            content_str = message.get("content", "")
            try:
                content = json.loads(content_str)
            except json.JSONDecodeError:
                content = {"text": content_str}
            
            text = content.get("text", "")
            
            logger.info(f"收到飞书消息: {sender_name} - {text[:50]}...")
            
            # 创建 IncomingMessage
            incoming = IncomingMessage(
                id=message_id,
                sender_id=sender_id,
                sender_name=sender_name,
                content=text,
                channel="feishu",
                timestamp=float(message.get("create_time", "0")) / 1000,
                raw_data=event
            )
            
            # 分发消息
            await self._dispatch_message(incoming)
            
        except Exception as e:
            logger.error(f"处理飞书消息事件失败: {e}")
    
    async def _refresh_token(self):
        """刷新 access_token"""
        import httpx
        
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        payload = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload)
            data = response.json()
            
            if data.get("code") == 0:
                self._access_token = data["tenant_access_token"]
                logger.debug("飞书 access_token 已刷新")
            else:
                logger.error(f"获取飞书 access_token 失败: {data}")
                raise Exception(f"获取飞书 access_token 失败: {data.get('msg')}")
