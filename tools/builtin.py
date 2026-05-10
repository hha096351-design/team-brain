"""
内置工具注册

统一注册所有内置工具到 ToolExecutor
"""

from loguru import logger

from agent.runtime.tool_executor import ToolExecutor
from .db_tools import register_db_tools
from .message_tools import register_message_tools


async def register_all_tools(executor: ToolExecutor):
    """注册所有内置工具"""
    logger.info("开始注册内置工具...")
    
    # 注册数据库工具
    await register_db_tools(executor)
    logger.info("数据库工具已注册")
    
    # 注册消息工具
    await register_message_tools(executor)
    logger.info("消息工具已注册")
    
    logger.info(f"内置工具注册完成，共 {len(executor.list_tools())} 个工具")
