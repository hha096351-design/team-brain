"""
Web Chat 通道

基于 WebSocket 的 Web 聊天界面
"""

import json
import asyncio
from typing import Dict
from fastapi import WebSocket, WebSocketDisconnect
from loguru import logger

from .base import BaseChannel, IncomingMessage, OutgoingMessage


class WebChatChannel(BaseChannel):
    """Web Chat 通道"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self._connections: Dict[str, WebSocket] = {}
        self._message_counter = 0
    
    @property
    def name(self) -> str:
        return "webchat"
    
    async def start(self):
        """启动通道"""
        logger.info("Web Chat 通道已启动")
    
    async def stop(self):
        """停止通道"""
        # 关闭所有连接
        for ws in self._connections.values():
            try:
                await ws.close()
            except Exception:
                pass
        self._connections.clear()
        logger.info("Web Chat 通道已停止")
    
    async def send(self, user_id: str, message: OutgoingMessage):
        """发送消息"""
        ws = self._connections.get(user_id)
        if ws:
            try:
                await ws.send_json({
                    "type": "message",
                    "content": message.content,
                    "message_type": message.message_type
                })
            except Exception as e:
                logger.error(f"发送消息失败: {e}")
                # 移除断开的连接
                self._connections.pop(user_id, None)
    
    async def reply(self, message_id: str, message: OutgoingMessage):
        """回复消息"""
        # Web Chat 中，回复和发送类似
        pass
    
    async def handle_connection(self, websocket: WebSocket):
        """处理 WebSocket 连接"""
        await websocket.accept()
        
        # 生成用户 ID
        user_id = f"web_{id(websocket)}"
        
        self._connections[user_id] = websocket
        logger.info(f"WebChat 用户连接: {user_id}")
        
        try:
            # 发送欢迎消息
            await websocket.send_json({
                "type": "welcome",
                "content": "欢迎使用智慧大脑！我是你的团队协作助手。",
                "user_id": user_id
            })
            
            # 监听消息
            while True:
                data = await websocket.receive_json()
                
                if data.get("type") == "message":
                    content = data.get("content", "").strip()
                    
                    if not content:
                        continue
                    
                    self._message_counter += 1
                    
                    incoming = IncomingMessage(
                        id=f"web_msg_{self._message_counter}",
                        sender_id=user_id,
                        sender_name=data.get("name", "用户"),
                        content=content,
                        channel="webchat",
                        timestamp=asyncio.get_event_loop().time(),
                        raw_data=data
                    )
                    
                    await self._dispatch_message(incoming)
        
        except WebSocketDisconnect:
            logger.info(f"WebChat 用户断开: {user_id}")
            self._connections.pop(user_id, None)
        except Exception as e:
            logger.error(f"WebChat 连接错误: {e}")
            self._connections.pop(user_id, None)
