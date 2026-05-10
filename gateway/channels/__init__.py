"""
通道模块

支持多种消息通道
"""

from .base import BaseChannel, IncomingMessage, OutgoingMessage, MessageHandler
from .feishu import FeishuChannel
from .wecom import WeComChannel
from .webchat import WebChatChannel


def get_channel(name: str, config: dict = None) -> BaseChannel:
    """
    获取通道实例
    
    Args:
        name: 通道名称 (feishu/wecom/webchat)
        config: 通道配置
    
    Returns:
        通道实例
    """
    channels = {
        "feishu": FeishuChannel,
        "wecom": WeComChannel,
        "webchat": WebChatChannel,
    }
    
    channel_class = channels.get(name)
    if not channel_class:
        raise ValueError(f"未知通道: {name}")
    
    return channel_class(config or {})


__all__ = [
    "BaseChannel",
    "IncomingMessage",
    "OutgoingMessage",
    "MessageHandler",
    "FeishuChannel",
    "WeComChannel",
    "WebChatChannel",
    "get_channel",
]
