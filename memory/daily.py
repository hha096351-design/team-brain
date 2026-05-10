"""
每日记忆日志

自动记录每天的重要事件和对话
"""

from datetime import datetime
from pathlib import Path
from typing import Optional
from loguru import logger


class DailyLogger:
    """每日记忆日志"""
    
    def __init__(self, log_dir: Path = None):
        if log_dir is None:
            log_dir = Path(__file__).parent.parent / "data" / "memory" / "daily"
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_today_file(self) -> Path:
        """获取今天的日志文件"""
        today = datetime.now().strftime("%Y-%m-%d")
        return self.log_dir / f"{today}.md"
    
    def log_event(self, event_type: str, content: str):
        """记录事件"""
        file_path = self._get_today_file()
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        entry = f"\n### [{timestamp}] {event_type}\n\n{content}\n"
        
        try:
            with open(file_path, "a", encoding="utf-8") as f:
                f.write(entry)
            logger.debug(f"已记录事件: {event_type}")
        except Exception as e:
            logger.error(f"记录事件失败: {e}")
    
    def log_conversation(self, sender: str, content: str, response: str):
        """记录对话"""
        self.log_event(
            "对话",
            f"**{sender}**: {content}\n\n**我**: {response}"
        )
    
    def log_task_action(self, action: str, task_title: str, details: str = ""):
        """记录任务操作"""
        self.log_event(
            "任务",
            f"**{action}**: {task_title}\n\n{details}"
        )
    
    def log_memory_update(self, key: str, value: str):
        """记录记忆更新"""
        self.log_event(
            "记忆",
            f"更新 **{key}**: {value}"
        )
    
    def log_skill_used(self, skill_name: str, trigger: str):
        """记录技能使用"""
        self.log_event(
            "技能",
            f"使用技能 **{skill_name}** (触发: {trigger})"
        )
    
    def read_today(self) -> str:
        """读取今天的日志"""
        file_path = self._get_today_file()
        if file_path.exists():
            return file_path.read_text(encoding="utf-8")
        return ""
    
    def read_date(self, date: str) -> str:
        """读取指定日期的日志"""
        file_path = self.log_dir / f"{date}.md"
        if file_path.exists():
            return file_path.read_text(encoding="utf-8")
        return ""
    
    def list_dates(self) -> list:
        """列出所有有日志的日期"""
        dates = []
        for file in sorted(self.log_dir.glob("*.md"), reverse=True):
            dates.append(file.stem)
        return dates
