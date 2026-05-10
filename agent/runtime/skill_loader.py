"""
技能加载器

负责：
- 解析 SKILL.md 文件
- 加载技能配置
- 注册技能到系统
"""

import yaml
from pathlib import Path
from typing import Dict, Optional, List
from loguru import logger


class SkillConfig:
    """技能配置"""
    
    def __init__(
        self,
        name: str,
        description: str,
        version: str = "1.0.0",
        author: str = "",
        triggers: List[str] = None,
        tools: List[str] = None,
        body: str = "",
        path: str = ""
    ):
        self.name = name
        self.description = description
        self.version = version
        self.author = author
        self.triggers = triggers or []
        self.tools = tools or []
        self.body = body
        self.path = path
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "author": self.author,
            "triggers": self.triggers,
            "tools": self.tools,
            "body": self.body,
            "path": self.path
        }


class SkillLoader:
    """技能加载器"""
    
    def __init__(self, skills_dir: Path):
        self.skills_dir = Path(skills_dir)
        self._skills: Dict[str, SkillConfig] = {}
    
    async def load_all(self) -> Dict[str, SkillConfig]:
        """加载所有技能"""
        if not self.skills_dir.exists():
            logger.warning(f"技能目录不存在: {self.skills_dir}")
            return {}
        
        for skill_dir in self.skills_dir.iterdir():
            if not skill_dir.is_dir():
                continue
            
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.exists():
                continue
            
            skill_config = self._parse_skill_md(skill_md)
            if skill_config:
                self._skills[skill_config.name] = skill_config
                logger.info(f"已加载技能: {skill_config.name}")
        
        return self._skills
    
    def _parse_skill_md(self, path: Path) -> Optional[SkillConfig]:
        """解析 SKILL.md 文件"""
        try:
            content = path.read_text(encoding="utf-8")
            
            # 分离 frontmatter 和正文
            parts = content.split("---", 2)
            if len(parts) < 3:
                logger.warning(f"SKILL.md 格式错误: {path}")
                return None
            
            # 解析 YAML frontmatter
            try:
                frontmatter = yaml.safe_load(parts[1])
            except yaml.YAMLError as e:
                logger.error(f"YAML 解析失败 {path}: {e}")
                return None
            
            if not frontmatter:
                return None
            
            # 提取正文
            body = parts[2].strip()
            
            # 创建配置对象
            return SkillConfig(
                name=frontmatter.get("name", path.parent.name),
                description=frontmatter.get("description", ""),
                version=frontmatter.get("version", "1.0.0"),
                author=frontmatter.get("author", ""),
                triggers=frontmatter.get("triggers", []),
                tools=frontmatter.get("tools", []),
                body=body,
                path=str(path.parent)
            )
        except Exception as e:
            logger.error(f"解析技能文件失败 {path}: {e}")
            return None
    
    def get_skill(self, name: str) -> Optional[SkillConfig]:
        """获取技能"""
        return self._skills.get(name)
    
    def get_all_skills(self) -> List[SkillConfig]:
        """获取所有技能"""
        return list(self._skills.values())
    
    def find_skill_by_trigger(self, text: str) -> Optional[SkillConfig]:
        """根据触发词查找技能"""
        text_lower = text.lower()
        
        for skill in self._skills.values():
            for trigger in skill.triggers:
                if trigger.lower() in text_lower:
                    return skill
        
        return None
