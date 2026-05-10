"""
企业微信通道
"""

import httpx
import json
from typing import Optional
from loguru import logger

from .base import BaseChannel, IncomingMessage, OutgoingMessage


class WeComChannel(BaseChannel):
    """企业微信通道"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.corp_id = config.get("corp_id", "")
        self.agent_id = config.get("agent_id", "")
        self.secret = config.get("secret", "")
        self.token = config.get("token", "")
        self.encoding_aes_key = config.get("encoding_aes_key", "")
        self._access_token: Optional[str] = None
    
    @property
    def name(self) -> str:
        return "wecom"
    
    async def start(self):
        """启动通道"""
        try:
            await self._refresh_token()
            logger.info("企业微信通道已启动")
        except Exception as e:
            logger.error(f"企业微信通道启动失败: {e}")
    
    async def stop(self):
        """停止通道"""
        logger.info("企业微信通道已停止")
    
    async def send(self, user_id: str, message: OutgoingMessage):
        """发送消息"""
        if not self._access_token:
            await self._refresh_token()
        
        url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={self._access_token}"
        
        payload = {
            "touser": user_id,
            "msgtype": "text",
            "agentid": self.agent_id,
            "text": {"content": message.content}
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload)
            data = response.json()
            
            if data.get("errcode") != 0:
                logger.error(f"企业微信发送消息失败: {data}")
                raise Exception(f"发送失败: {data.get('errmsg')}")
    
    async def reply(self, message_id: str, message: OutgoingMessage):
        """回复消息"""
        # 企业微信没有直接的回复接口，使用发送代替
        logger.warning("企业微信不支持直接回复消息")
    
    async def handle_webhook(self, request):
        """处理企业微信 Webhook"""
        # TODO: 实现企业微信 Webhook 处理
        pass
    
    async def _refresh_token(self):
        """刷新 access_token"""
        url = "https://qyapi.weixin.qq.com/cgi-bin/gettoken"
        params = {
            "corpid": self.corp_id,
            "corpsecret": self.secret
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()
            
            if data.get("errcode") == 0:
                self._access_token = data["access_token"]
                logger.debug("企业微信 access_token 已刷新")
            else:
                raise Exception(f"获取 token 失败: {data.get('errmsg')}")
