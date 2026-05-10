"""
工具注册表

集中管理所有工具的注册和查找
"""

from typing import Dict, List, Optional
from loguru import logger

from .base import Tool


class ToolRegistry:
    """工具注册表"""
    
    _instance: Optional['ToolRegistry'] = None
    
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
    
    @classmethod
    def get_instance(cls) -> 'ToolRegistry':
        """获取单例实例"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def register(self, tool: Tool):
        """注册工具"""
        self._tools[tool.name] = tool
        logger.debug(f"已注册工具: {tool.name}")
    
    def get(self, name: str) -> Optional[Tool]:
        """获取工具"""
        return self._tools.get(name)
    
    def list_all(self) -> List[Tool]:
        """列出所有工具"""
        return list(self._tools.values())
    
    def get_schemas(self) -> List[Dict]:
        """获取所有工具的 JSON Schema"""
        return [tool.to_schema() for tool in self._tools.values()]
    
    def has(self, name: str) -> bool:
        """检查工具是否存在"""
        return name in self._tools
