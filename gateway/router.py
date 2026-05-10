"""
消息路由引擎

根据发送者身份和配置，将消息路由到正确的 Agent
"""

from typing import Dict, Optional
from loguru import logger

from gateway.channels.base import IncomingMessage
from agent.runtime.runner import AgentRunner, Message
from agent.config.settings import AgentSettings


class MessageRouter:
    """消息路由引擎"""
    
    def __init__(self, settings: AgentSettings):
        self.settings = settings
        self.captain_id = settings.team.captain_id
        self.captain_wecom_id = settings.team.captain_wecom_id
        self._agents: Dict[str, AgentRunner] = {}
        self._member_agent_map: Dict[str, str] = {}
    
    def register_agent(self, agent_id: str, agent: AgentRunner):
        """注册 Agent"""
        self._agents[agent_id] = agent
        logger.info(f"已注册 Agent: {agent_id}")
    
    async def route(self, incoming: IncomingMessage) -> Optional[str]:
        """
        路由消息
        
        返回：Agent 的响应内容
        """
        # 转换为内部消息格式
        message = Message(
            id=incoming.id,
            sender_id=incoming.sender_id,
            sender_name=incoming.sender_name,
            content=incoming.content,
            channel=incoming.channel,
            timestamp=incoming.timestamp,
            metadata=incoming.raw_data or {}
        )
        
        # 选择 Agent
        agent = self._select_agent(incoming)
        
        if agent:
            try:
                response = await agent.process_message(message)
                return response.content
            except Exception as e:
                logger.error(f"Agent 处理消息失败: {e}")
                return "抱歉，处理消息时出现了错误，请稍后再试。"
        
        return None
    
    def _select_agent(self, message: IncomingMessage) -> Optional[AgentRunner]:
        """选择要处理消息的 Agent"""
        
        # 1. 队长消息 -> 主 Agent
        if self._is_captain(message.sender_id, message.channel):
            return self._get_or_create_agent("main")
        
        # 2. 成员消息 -> 子 Agent
        agent_id = self._member_agent_map.get(message.sender_id)
        if agent_id:
            return self._get_or_create_agent(agent_id)
        
        # 3. 默认 -> 主 Agent
        return self._get_or_create_agent("main")
    
    def _is_captain(self, sender_id: str, channel: str) -> bool:
        """检查是否是队长"""
        if channel == "feishu":
            return sender_id == self.captain_id
        elif channel == "wecom":
            return sender_id == self.captain_wecom_id
        else:
            # WebChat 默认第一个用户是队长
            return True
    
    def _get_or_create_agent(self, agent_id: str) -> AgentRunner:
        """获取或创建 Agent"""
        if agent_id not in self._agents:
            # 创建新 Agent
            agent = AgentRunner(self.settings)
            self._agents[agent_id] = agent
        
        return self._agents[agent_id]
