"""
上下文构建器

负责：
- 加载工作区文件
- 构建系统提示词
- 管理对话历史
"""

from pathlib import Path
from typing import Dict, Optional, List
from loguru import logger


class ContextBuilder:
    """上下文构建器"""
    
    # 工作区文件及其用途
    WORKSPACE_FILES = {
        "SOUL.md": "人格定义",
        "AGENTS.md": "操作指令",
        "IDENTITY.md": "身份信息",
        "USER.md": "用户资料",
        "MEMORY.md": "长期记忆",
        "TOOLS.md": "工具笔记",
    }
    
    def __init__(self, workspace_path: Path):
        self.workspace_path = Path(workspace_path)
    
    async def load_workspace(self) -> Dict[str, str]:
        """加载所有工作区文件"""
        result = {}
        
        for filename, description in self.WORKSPACE_FILES.items():
            file_path = self.workspace_path / filename
            if file_path.exists():
                try:
                    content = file_path.read_text(encoding="utf-8")
                    result[filename] = content
                    logger.debug(f"已加载工作区文件: {filename}")
                except Exception as e:
                    logger.error(f"加载工作区文件失败 {filename}: {e}")
            else:
                logger.warning(f"工作区文件不存在: {filename}")
        
        return result
    
    def build_system_prompt(
        self, 
        workspace: Dict[str, str],
        skills: Optional[List[Dict]] = None,
        tools: Optional[List[Dict]] = None
    ) -> str:
        """构建系统提示词"""
        parts = []
        
        # 1. 身份信息
        if "IDENTITY.md" in workspace:
            parts.append(f"# 身份信息\n\n{workspace['IDENTITY.md']}")
        
        # 2. 人格定义
        if "SOUL.md" in workspace:
            parts.append(f"# 人格定义\n\n{workspace['SOUL.md']}")
        
        # 3. 操作指令
        if "AGENTS.md" in workspace:
            parts.append(f"# 操作指令\n\n{workspace['AGENTS.md']}")
        
        # 4. 用户资料
        if "USER.md" in workspace:
            parts.append(f"# 用户资料\n\n{workspace['USER.md']}")
        
        # 5. 长期记忆
        if "MEMORY.md" in workspace:
            parts.append(f"# 长期记忆\n\n{workspace['MEMORY.md']}")
        
        # 6. 工具笔记
        if "TOOLS.md" in workspace:
            parts.append(f"# 工具使用笔记\n\n{workspace['TOOLS.md']}")
        
        # 7. 技能列表
        if skills:
            skills_text = self._format_skills(skills)
            parts.append(f"# 可用技能\n\n{skills_text}")
        
        # 8. 工具列表
        if tools:
            tools_text = self._format_tools(tools)
            parts.append(f"# 可用工具\n\n{tools_text}")
        
        return "\n\n---\n\n".join(parts)
    
    def _format_skills(self, skills: List[Dict]) -> str:
        """格式化技能列表"""
        lines = []
        for skill in skills:
            name = skill.get("name", "未知")
            description = skill.get("description", "无描述")
            triggers = skill.get("triggers", [])
            
            lines.append(f"## {name}")
            lines.append(f"{description}")
            
            if triggers:
                lines.append(f"触发词: {', '.join(triggers)}")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def _format_tools(self, tools: List[Dict]) -> str:
        """格式化工具列表"""
        lines = []
        for tool in tools:
            name = tool.get("name", "未知")
            description = tool.get("description", "无描述")
            
            lines.append(f"- **{name}**: {description}")
        
        return "\n".join(lines)
    
    async def update_memory(self, key: str, value: str):
        """更新记忆文件"""
        memory_path = self.workspace_path / "MEMORY.md"
        if not memory_path.exists():
            return
        
        try:
            content = memory_path.read_text(encoding="utf-8")
            
            # 简单追加到文件末尾
            timestamp = self._get_timestamp()
            new_entry = f"\n\n## [{timestamp}] {key}\n\n{value}"
            content += new_entry
            
            memory_path.write_text(content, encoding="utf-8")
            logger.info(f"已更新记忆: {key}")
        except Exception as e:
            logger.error(f"更新记忆失败: {e}")
    
    async def add_daily_log(self, content: str, category: str = "general"):
        """添加每日日志"""
        from datetime import datetime
        
        log_dir = self.workspace_path.parent.parent / "data" / "memory" / "daily"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = log_dir / f"{today}.md"
        
        timestamp = datetime.now().strftime("%H:%M")
        entry = f"\n## [{timestamp}] {category}\n\n{content}\n"
        
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(entry)
            logger.debug(f"已添加每日日志: {category}")
        except Exception as e:
            logger.error(f"添加每日日志失败: {e}")
    
    def _get_timestamp(self) -> str:
        """获取时间戳"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M")
