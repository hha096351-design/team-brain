"""
Gateway 服务器

负责：
- HTTP/WebSocket 服务
- 通道管理
- 请求路由
- Web 界面
- 用户认证
- 知识库
- 成果提交
"""

import asyncio
import sys
from pathlib import Path
from typing import Dict, Optional
from fastapi import FastAPI, Request, WebSocket, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from loguru import logger

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.config.settings import get_settings, AgentSettings
from agent.runtime.runner import AgentRunner
from gateway.router import MessageRouter
from gateway.channels.base import BaseChannel, IncomingMessage
from gateway.channels.webchat import WebChatChannel


class GatewayServer:
    """Gateway 服务器"""

    def __init__(self, settings: Optional[AgentSettings] = None):
        self.settings = settings or get_settings()
        self.app = FastAPI(title="智慧大脑 Gateway", version="2.0.0")
        self.router = MessageRouter(self.settings)
        self.agent = AgentRunner(self.settings)
        self._channels: Dict[str, BaseChannel] = {}
        self._setup_routes()
        self._setup_api_routes()
        self._setup_web_routes()

    def _setup_routes(self):
        """设置 API 路由"""

        @self.app.on_event("startup")
        async def startup():
            await self.start()

        @self.app.on_event("shutdown")
        async def shutdown():
            await self.stop()

        @self.app.get("/api/status")
        async def status():
            return {
                "service": "TeamBrain Gateway",
                "status": "running",
                "version": "2.0.0",
                "channels": list(self._channels.keys()),
            }

        @self.app.get("/api/health")
        async def health():
            return {"status": "healthy"}

        # WebChat WebSocket
        @self.app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            channel = self._channels.get("webchat")
            if not channel:
                await websocket.close(code=1000, reason="WebChat 通道未启用")
                return
            await channel.handle_connection(websocket)

    def _setup_api_routes(self):
        """设置业务 API 路由"""
        try:
            from app.api_auth import router as auth_router
            self.app.include_router(auth_router)
            logger.info("认证 API 已加载")
        except Exception as e:
            logger.error(f"认证 API 加载失败: {e}")

        try:
            from app.api_tasks import router as tasks_router
            self.app.include_router(tasks_router)
            logger.info("任务 API 已加载")
        except Exception as e:
            logger.error(f"任务 API 加载失败: {e}")

        try:
            from app.api_knowledge import router as knowledge_router
            self.app.include_router(knowledge_router)
            logger.info("知识库 API 已加载")
        except Exception as e:
            logger.error(f"知识库 API 加载失败: {e}")

        try:
            from app.api_submissions import router as submissions_router
            self.app.include_router(submissions_router)
            logger.info("成果提交 API 已加载")
        except Exception as e:
            logger.error(f"成果提交 API 加载失败: {e}")

    def _setup_web_routes(self):
        """设置 Web 界面路由"""
        try:
            from web.routes import router as web_router
            self.app.include_router(web_router)
            logger.info("Web 界面路由已加载")
        except Exception as e:
            logger.warning(f"Web 界面路由加载失败: {e}")

    async def start(self):
        """启动服务器"""
        logger.info("=" * 50)
        logger.info("启动 Gateway 服务器...")
        logger.info("=" * 50)

        # 初始化数据库
        try:
            from app.db.database import init_db
            await init_db()
            logger.info("数据库初始化完成")
        except Exception as e:
            logger.error(f"数据库初始化失败: {e}")

        # 初始化默认管理员
        await self._init_admin()

        # 初始化 Agent
        await self.agent.initialize()

        # 初始化通道
        await self._init_channels()

        logger.info("=" * 50)
        logger.info("Gateway 服务器启动完成")
        logger.info(f"Web 界面: http://localhost:{self.settings.gateway.port if hasattr(self.settings, 'gateway') else 8080}")
        logger.info(f"WebSocket: ws://localhost:{self.settings.gateway.port if hasattr(self.settings, 'gateway') else 8080}/ws")
        logger.info("=" * 50)

    async def _init_admin(self):
        """初始化默认管理员账号"""
        try:
            from app.db.database import async_session
            from app.db.crud import get_user_by_username, create_user
            async with async_session() as session:
                admin = await get_user_by_username(session, "admin")
                if not admin:
                    await create_user(
                        session,
                        username="admin",
                        password="admin123",
                        display_name="管理员",
                        role="admin",
                    )
                    logger.info("已创建默认管理员账号: admin / admin123")
        except Exception as e:
            logger.warning(f"初始化管理员账号失败: {e}")

    async def stop(self):
        """停止服务器"""
        logger.info("停止 Gateway 服务器...")

        if hasattr(self, 'heartbeat'):
            await self.heartbeat.stop()

        for channel in self._channels.values():
            await channel.stop()

        logger.info("Gateway 服务器已停止")

    async def _init_channels(self):
        """初始化通道"""
        channels_config = self.settings.channels

        # WebChat 通道
        if channels_config.webchat.enabled:
            try:
                webchat_channel = WebChatChannel({})
                webchat_channel.on_message(self._handle_message)
                await webchat_channel.start()
                self._channels["webchat"] = webchat_channel
                logger.info("WebChat 通道已启用")
            except Exception as e:
                logger.error(f"WebChat 通道启用失败: {e}")

        # 飞书通道（可选）
        if channels_config.feishu.enabled and channels_config.feishu.app_id:
            try:
                from gateway.channels.feishu import FeishuChannel
                feishu_channel = FeishuChannel({
                    "app_id": channels_config.feishu.app_id,
                    "app_secret": channels_config.feishu.app_secret,
                    "verification_token": channels_config.feishu.verification_token,
                    "encrypt_key": channels_config.feishu.encrypt_key,
                })
                feishu_channel.on_message(self._handle_message)
                await feishu_channel.start()
                self._channels["feishu"] = feishu_channel
                logger.info("飞书通道已启用")
            except Exception as e:
                logger.error(f"飞书通道启用失败: {e}")

    async def _handle_message(self, message: IncomingMessage):
        """处理收到的消息"""
        logger.info(f"收到来自 {message.sender_name} 的消息: {message.content[:50]}...")

        try:
            response = await self.router.route(message)
            if response:
                channel = self._channels.get(message.channel)
                if channel:
                    from gateway.channels.base import OutgoingMessage
                    await channel.send(
                        message.sender_id,
                        OutgoingMessage(content=response)
                    )
        except Exception as e:
            logger.error(f"处理消息失败: {e}")
            channel = self._channels.get(message.channel)
            if channel:
                from gateway.channels.base import OutgoingMessage
                await channel.send(
                    message.sender_id,
                    OutgoingMessage(content="抱歉，处理消息时出现了错误，请稍后再试。")
                )


def create_app() -> FastAPI:
    """创建 FastAPI 应用"""
    server = GatewayServer()
    return server.app
