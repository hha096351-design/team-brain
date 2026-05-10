"""
Agent 执行引擎

负责：
- 加载工作区配置
- 构建对话上下文
- 调用 LLM
- 解析和执行工具调用
- 生成最终响应
"""

import json
import re
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from loguru import logger

from ..config.settings import AgentSettings, get_settings
from .context import ContextBuilder
from .tool_executor import ToolExecutor, ToolResult


@dataclass
class Message:
    """消息数据结构"""
    id: str
    sender_id: str
    sender_name: str
    content: str
    channel: str  # feishu / wecom / web
    timestamp: float
    reply_to: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Response:
    """响应数据结构"""
    content: str
    tool_calls: Optional[List[Dict]] = None
    metadata: Optional[Dict] = None


class AgentRunner:
    """Agent 执行引擎"""
    
    def __init__(self, settings: Optional[AgentSettings] = None):
        self.settings = settings or get_settings()
        self.workspace_path = Path(self.settings.workspace)
        self.context_builder = ContextBuilder(self.workspace_path)
        self.tool_executor = ToolExecutor()
        self._workspace_cache: Optional[Dict[str, str]] = None
        self._initialized = False
    
    async def initialize(self):
        """初始化 Agent"""
        if self._initialized:
            return
        
        logger.info(f"初始化 Agent: {self.settings.name}")
        
        # 加载工作区文件
        self._workspace_cache = await self.context_builder.load_workspace()
        logger.info(f"工作区已加载: {list(self._workspace_cache.keys())}")
        
        # 注册内置工具
        await self._register_builtin_tools()
        
        # 加载技能
        await self._load_skills()
        
        self._initialized = True
        logger.info("Agent 初始化完成")
    
    async def process_message(self, message: Message) -> Response:
        """
        处理消息
        
        流程：
        1. 构建上下文（工作区 + 技能 + 历史）
        2. 调用 LLM
        3. 解析工具调用
        4. 执行工具（如有）
        5. 生成最终响应
        """
        if not self._initialized:
            await self.initialize()
        
        logger.info(f"处理消息: {message.content[:50]}...")
        
        # 1. 构建上下文
        context = await self._build_context(message)
        
        # 2. 调用 LLM
        llm_response = await self._call_llm(context, message.content)
        
        # 3. 解析工具调用
        tool_calls = self._parse_tool_calls(llm_response)
        
        if tool_calls:
            logger.info(f"检测到工具调用: {[tc['name'] for tc in tool_calls]}")
            
            # 4. 执行工具
            tool_results = await self.tool_executor.execute_batch(tool_calls)
            
            # 5. 将工具结果反馈给 LLM
            final_response = await self._call_llm_with_tools(
                context, message.content, tool_calls, tool_results
            )
            return Response(
                content=final_response,
                tool_calls=tool_calls,
                metadata={"tool_results": [r.__dict__ for r in tool_results]}
            )
        
        return Response(content=llm_response)
    
    async def _build_context(self, message: Message) -> Dict[str, Any]:
        """构建完整上下文"""
        return {
            "system": self._workspace_cache or {},
            "message": {
                "sender_id": message.sender_id,
                "sender_name": message.sender_name,
                "channel": message.channel,
            },
            "skills": await self._get_available_skills(),
            "tools": self.tool_executor.get_tool_schemas(),
        }
    
    async def _call_llm(self, context: Dict, user_message: str) -> str:
        """调用 LLM"""
        import httpx
        
        # 构建系统提示词
        system_prompt = self.context_builder.build_system_prompt(
            context["system"],
            skills=context.get("skills"),
            tools=context.get("tools")
        )
        
        # 构建消息列表
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        # 获取 LLM 配置
        llm_config = self.settings.llm
        provider_config = llm_config.providers.get(llm_config.provider)
        
        if not provider_config:
            raise ValueError(f"未找到 LLM 提供商配置: {llm_config.provider}")
        
        # 调用 API
        url = f"{provider_config.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {provider_config.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": llm_config.model,
            "messages": messages,
            "temperature": llm_config.temperature,
            "max_tokens": llm_config.max_tokens
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            return data["choices"][0]["message"]["content"]
    
    async def _call_llm_with_tools(
        self, 
        context: Dict, 
        user_message: str,
        tool_calls: List[Dict],
        tool_results: List[ToolResult]
    ) -> str:
        """带工具结果的 LLM 调用"""
        import httpx
        
        # 构建系统提示词
        system_prompt = self.context_builder.build_system_prompt(
            context["system"],
            skills=context.get("skills"),
            tools=context.get("tools")
        )
        
        # 构建工具调用和结果的消息
        tool_message = "工具调用结果：\n\n"
        for call, result in zip(tool_calls, tool_results):
            tool_message += f"工具: {call['name']}\n"
            tool_message += f"参数: {json.dumps(call['params'], ensure_ascii=False)}\n"
            if result.success:
                tool_message += f"结果: {json.dumps(result.data, ensure_ascii=False)}\n"
            else:
                tool_message += f"错误: {result.error}\n"
            tool_message += "\n"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": f"我需要调用工具来处理这个请求。\n\n{tool_message}"},
            {"role": "user", "content": "请根据工具结果生成最终回复。"}
        ]
        
        # 获取 LLM 配置
        llm_config = self.settings.llm
        provider_config = llm_config.providers.get(llm_config.provider)
        
        if not provider_config:
            raise ValueError(f"未找到 LLM 提供商配置: {llm_config.provider}")
        
        # 调用 API
        url = f"{provider_config.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {provider_config.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": llm_config.model,
            "messages": messages,
            "temperature": llm_config.temperature,
            "max_tokens": llm_config.max_tokens
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            return data["choices"][0]["message"]["content"]
    
    def _parse_tool_calls(self, llm_response: str) -> Optional[List[Dict]]:
        """
        解析 LLM 响应中的工具调用
        
        支持两种格式：
        1. JSON 格式: [{"name": "xxx", "params": {...}}]
        2. Markdown 代码块格式: ```tool_call\n...\n```
        """
        # 尝试解析 JSON 数组
        json_match = re.search(r'\[[\s\S]*\]', llm_response)
        if json_match:
            try:
                calls = json.loads(json_match.group())
                if isinstance(calls, list) and all(
                    isinstance(c, dict) and "name" in c for c in calls
                ):
                    return calls
            except json.JSONDecodeError:
                pass
        
        # 尝试解析 Markdown 代码块
        code_block_match = re.search(
            r'```tool_call\s*\n([\s\S]*?)\n```', llm_response
        )
        if code_block_match:
            try:
                calls = json.loads(code_block_match.group(1))
                if isinstance(calls, list):
                    return calls
            except json.JSONDecodeError:
                pass
        
        # 尝试解析单个工具调用
        single_call_match = re.search(
            r'调用工具[：:]\s*(\w+)\s*\n参数[：:]\s*(\{[\s\S]*?\})', llm_response
        )
        if single_call_match:
            try:
                name = single_call_match.group(1)
                params = json.loads(single_call_match.group(2))
                return [{"name": name, "params": params}]
            except (json.JSONDecodeError, IndexError):
                pass
        
        return None
    
    async def _load_skills(self):
        """加载技能"""
        skills_path = self.workspace_path / "skills"
        if not skills_path.exists():
            logger.warning(f"技能目录不存在: {skills_path}")
            return
        
        for skill_dir in skills_path.iterdir():
            if not skill_dir.is_dir():
                continue
            
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.exists():
                continue
            
            # 解析 SKILL.md
            skill_config = self._parse_skill_md(skill_md)
            
            if skill_config:
                self.tool_executor.register_skill(skill_config)
                logger.info(f"已加载技能: {skill_config.get('name')}")
    
    def _parse_skill_md(self, path: Path) -> Optional[Dict]:
        """解析 SKILL.md 文件"""
        try:
            content = path.read_text(encoding="utf-8")
            
            # 分离 frontmatter 和正文
            parts = content.split("---", 2)
            if len(parts) < 3:
                return None
            
            # 解析 YAML frontmatter
            import yaml
            frontmatter = yaml.safe_load(parts[1])
            if not frontmatter:
                return None
            
            # 提取正文
            body = parts[2].strip()
            
            return {
                **frontmatter,
                "body": body,
                "path": str(path.parent)
            }
        except Exception as e:
            logger.error(f"解析技能文件失败 {path}: {e}")
            return None
    
    async def _get_available_skills(self) -> List[Dict]:
        """获取可用技能列表"""
        return [
            {
                "name": s.get("name"),
                "description": s.get("description"),
                "triggers": s.get("triggers", [])
            }
            for s in self.tool_executor.get_skills()
        ]
    
    async def _register_builtin_tools(self):
        """注册内置工具"""
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
        from tools.builtin import register_all_tools
        await register_all_tools(self.tool_executor)
