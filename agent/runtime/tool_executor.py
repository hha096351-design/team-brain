"""
工具执行器

负责：
- 注册工具
- 执行工具调用
- 返回执行结果
"""

import json
from typing import Dict, Any, List, Callable, Optional, Awaitable
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class ToolResult:
    """工具执行结果"""
    success: bool
    data: Any = None
    error: Optional[str] = None


@dataclass
class Tool:
    """工具定义"""
    
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable[..., Awaitable[Any]]
    
    def to_schema(self) -> Dict:
        """转换为 JSON Schema 格式"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }


class ToolExecutor:
    """工具执行器"""
    
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        self._skills: List[Dict] = []
    
    def register_tool(self, tool: Tool):
        """注册工具"""
        self._tools[tool.name] = tool
        logger.debug(f"已注册工具: {tool.name}")
    
    def register_skill(self, skill_config: Dict):
        """注册技能"""
        self._skills.append(skill_config)
        logger.debug(f"已注册技能: {skill_config.get('name')}")
    
    async def execute(self, name: str, params: Dict[str, Any]) -> ToolResult:
        """执行单个工具"""
        tool = self._tools.get(name)
        if not tool:
            return ToolResult(
                success=False,
                error=f"工具 '{name}' 不存在"
            )
        
        try:
            logger.info(f"执行工具: {name}")
            logger.debug(f"工具参数: {json.dumps(params, ensure_ascii=False)}")
            
            result = await tool.handler(**params)
            
            logger.info(f"工具执行成功: {name}")
            return ToolResult(success=True, data=result)
        except Exception as e:
            logger.error(f"工具执行失败 {name}: {e}")
            return ToolResult(success=False, error=str(e))
    
    async def execute_batch(
        self, 
        tool_calls: List[Dict]
    ) -> List[ToolResult]:
        """批量执行工具"""
        results = []
        for call in tool_calls:
            name = call.get("name")
            params = call.get("params", {})
            result = await self.execute(name, params)
            results.append(result)
        return results
    
    def get_tool_schemas(self) -> List[Dict]:
        """获取所有工具的 JSON Schema"""
        return [tool.to_schema() for tool in self._tools.values()]
    
    def get_skills(self) -> List[Dict]:
        """获取所有技能"""
        return self._skills
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """获取工具"""
        return self._tools.get(name)
    
    def list_tools(self) -> List[str]:
        """列出所有工具名称"""
        return list(self._tools.keys())
