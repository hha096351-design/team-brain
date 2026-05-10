"""
记忆管理器

负责：
- 短期记忆（对话历史）
- 长期记忆（MEMORY.md）
- 每日记忆（每日日志）
- 记忆搜索
"""

from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from loguru import logger


class MemoryManager:
    """记忆管理器"""
    
    def __init__(self, workspace_path: Path, data_path: Path = None):
        self.workspace_path = Path(workspace_path)
        self.data_path = Path(data_path) if data_path else self.workspace_path.parent.parent / "data"
        self.memory_path = self.workspace_path / "MEMORY.md"
        self.daily_path = self.data_path / "memory" / "daily"
        
        # 确保目录存在
        self.daily_path.mkdir(parents=True, exist_ok=True)
    
    async def save_daily(self, content: str, category: str = "general"):
        """保存每日记忆"""
        today = datetime.now().strftime("%Y-%m-%d")
        file_path = self.daily_path / f"{today}.md"
        
        # 追加内容
        timestamp = datetime.now().strftime("%H:%M")
        entry = f"\n## [{timestamp}] {category}\n\n{content}\n"
        
        try:
            with open(file_path, "a", encoding="utf-8") as f:
                f.write(entry)
            logger.debug(f"已保存每日记忆: {category}")
        except Exception as e:
            logger.error(f"保存每日记忆失败: {e}")
    
    async def get_daily(self, date: Optional[str] = None) -> str:
        """获取每日记忆"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        file_path = self.daily_path / f"{date}.md"
        
        if file_path.exists():
            return file_path.read_text(encoding="utf-8")
        return ""
    
    async def update_long_term(self, section: str, content: str):
        """更新长期记忆"""
        if not self.memory_path.exists():
            return
        
        try:
            memory_content = self.memory_path.read_text(encoding="utf-8")
            
            # 查找章节并更新
            section_header = f"## {section}"
            if section_header in memory_content:
                # 找到章节位置
                start_idx = memory_content.index(section_header)
                # 找到下一个章节或文件结尾
                next_section_idx = memory_content.find("\n## ", start_idx + len(section_header))
                
                if next_section_idx == -1:
                    # 到文件结尾
                    new_content = memory_content[:start_idx + len(section_header)] + f"\n\n{content}\n"
                else:
                    # 到下一个章节
                    new_content = (
                        memory_content[:start_idx + len(section_header)] +
                        f"\n\n{content}\n" +
                        memory_content[next_section_idx:]
                    )
                
                self.memory_path.write_text(new_content, encoding="utf-8")
                logger.info(f"已更新长期记忆: {section}")
            else:
                # 追加新章节
                new_section = f"\n\n## {section}\n\n{content}\n"
                memory_content += new_section
                self.memory_path.write_text(memory_content, encoding="utf-8")
                logger.info(f"已添加长期记忆章节: {section}")
        except Exception as e:
            logger.error(f"更新长期记忆失败: {e}")
    
    async def search(self, query: str, limit: int = 10) -> List[Dict]:
        """搜索记忆"""
        results = []
        
        # 搜索长期记忆
        if self.memory_path.exists():
            try:
                content = self.memory_path.read_text(encoding="utf-8")
                if query.lower() in content.lower():
                    # 找到匹配的段落
                    paragraphs = content.split("\n\n")
                    for para in paragraphs:
                        if query.lower() in para.lower():
                            results.append({
                                "source": "MEMORY.md",
                                "content": para[:500],
                                "relevance": 1.0
                            })
                            if len(results) >= limit:
                                break
            except Exception as e:
                logger.error(f"搜索长期记忆失败: {e}")
        
        # 搜索每日记忆
        if len(results) < limit:
            try:
                for daily_file in sorted(self.daily_path.glob("*.md"), reverse=True):
                    content = daily_file.read_text(encoding="utf-8")
                    if query.lower() in content.lower():
                        # 找到匹配的段落
                        paragraphs = content.split("\n\n")
                        for para in paragraphs:
                            if query.lower() in para.lower():
                                results.append({
                                    "source": daily_file.name,
                                    "content": para[:500],
                                    "relevance": 0.8
                                })
                                if len(results) >= limit:
                                    break
                    
                    if len(results) >= limit:
                        break
            except Exception as e:
                logger.error(f"搜索每日记忆失败: {e}")
        
        return results
    
    async def get_context_summary(self) -> str:
        """获取记忆上下文摘要"""
        summary_parts = []
        
        # 读取长期记忆
        if self.memory_path.exists():
            try:
                memory_content = self.memory_path.read_text(encoding="utf-8")
                summary_parts.append(f"# 长期记忆\n\n{memory_content}")
            except Exception as e:
                logger.error(f"读取长期记忆失败: {e}")
        
        # 读取今天的每日记忆
        today_memory = await self.get_daily()
        if today_memory:
            summary_parts.append(f"# 今日记忆\n\n{today_memory}")
        
        return "\n\n---\n\n".join(summary_parts)
