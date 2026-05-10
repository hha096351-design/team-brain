"""
通道基类

定义所有通道必须实现的接口
"""

from abc import ABC, abstractmethod
from typing import Optional, Callable, Awaitable
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class IncomingMessage:
    """收到的消息"""
    id: str
    sender_id: str
    sender_name: str
    content: str
    channel: str
    timestamp: float
    raw_data: Optional[dict] = None


@dataclass
class OutgoingMessage:
    """要发送的消息"""
    content: str
    recipient_id: Optional[str] = None
    reply_to: Optional[str] = None
    message_type: str = "text"  # text / image / card


MessageHandler = Callable[[IncomingMessage], Awaitable[Optional[str]]]


class BaseChannel(ABC):
    """通道基类"""
    
    def __init__(self, config: dict):
        self.config = config
        self._handler: Optional[MessageHandler] = None
    
    @property
    @abstractmethod
    def name(self) -> str:
        """通道名称"""
        ...
    
    @abstractmethod
    async def start(self):
        """启动通道"""
        ...
    
    @abstractmethod
    async def stop(self):
        """停止通道"""
        ...
    
    @abstractmethod
    async def send(self, user_id: str, message: OutgoingMessage):
        """发送消息"""
        ...
    
    @abstractmethod
    async def reply(self, message_id: str, message: OutgoingMessage):
        """回复消息"""
        ...
    
    def on_message(self, handler: MessageHandler):
        """注册消息处理器"""
        self._handler = handler
    
    async def _dispatch_message(self, message: IncomingMessage):
        """分发消息到处理器"""
        if self._handler:
            try:
                await self._handler(message)
            except Exception as e:
                import logging
                logging.error(f"处理消息失败: {e}")
