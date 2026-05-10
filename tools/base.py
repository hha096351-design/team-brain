"""
工具基类和装饰器

提供：
- @tool 装饰器，用于快速定义工具
- ToolBase 基类，用于面向对象方式定义工具
"""

import inspect
from typing import Dict, Any, Optional, Callable, Awaitable, List
from functools import wraps

from agent.runtime.tool_executor import Tool


def tool(
    name: str,
    description: str,
    parameters: Optional[Dict[str, Any]] = None
):
    """
    工具装饰器
    
    使用示例：
    
    @tool(
        name="task_create",
        description="创建新任务",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "任务标题"},
                "description": {"type": "string", "description": "任务描述"},
            },
            "required": ["title"]
        }
    )
    async def task_create(title: str, description: str = ""):
        # 实现逻辑
        return {"task_id": 1}
    """
    def decorator(func: Callable[..., Awaitable[Any]]):
        # 自动推导参数 schema（如果未提供）
        if parameters is None:
            params_schema = _infer_schema(func)
        else:
            params_schema = parameters
        
        # 保存元数据到函数对象
        func._tool_meta = {
            "name": name,
            "description": description,
            "parameters": params_schema,
        }
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await func(*args, **kwargs)
        
        wrapper._tool_meta = func._tool_meta
        return wrapper
    
    return decorator


def _infer_schema(func: Callable) -> Dict[str, Any]:
    """从函数签名推导 JSON Schema"""
    sig = inspect.signature(func)
    properties = {}
    required = []
    
    for param_name, param in sig.parameters.items():
        if param_name == "self":
            continue
        
        prop = {"type": "string"}  # 默认类型
        
        # 根据类型注解推导
        if param.annotation != inspect.Parameter.empty:
            type_map = {
                str: "string",
                int: "integer",
                float: "number",
                bool: "boolean",
                list: "array",
                dict: "object",
            }
            prop["type"] = type_map.get(param.annotation, "string")
        
        # 检查是否有默认值
        if param.default == inspect.Parameter.empty:
            required.append(param_name)
        else:
            prop["default"] = param.default
        
        properties[param_name] = prop
    
    return {
        "type": "object",
        "properties": properties,
        "required": required
    }


def create_tool_from_function(func: Callable) -> Tool:
    """从函数创建 Tool 对象"""
    meta = getattr(func, "_tool_meta", None)
    if not meta:
        raise ValueError(f"函数 {func.__name__} 没有 _tool_meta 属性")
    
    return Tool(
        name=meta["name"],
        description=meta["description"],
        parameters=meta["parameters"],
        handler=func
    )
