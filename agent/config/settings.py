"""
Agent 配置管理

负责加载和管理 Agent 的所有配置
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class LLMProviderConfig:
    """LLM 提供商配置"""
    base_url: str
    api_key: str
    api_type: str = "openai"


@dataclass
class LLMConfig:
    """LLM 配置"""
    provider: str = "deepseek"
    model: str = "deepseek-chat"
    temperature: float = 0.7
    max_tokens: int = 4096
    providers: Dict[str, LLMProviderConfig] = field(default_factory=dict)


@dataclass
class FeishuConfig:
    """飞书配置"""
    enabled: bool = False
    app_id: str = ""
    app_secret: str = ""
    verification_token: str = ""
    encrypt_key: str = ""


@dataclass
class WeComConfig:
    """企业微信配置"""
    enabled: bool = False
    corp_id: str = ""
    agent_id: str = ""
    secret: str = ""


@dataclass
class WebChatConfig:
    """Web Chat 配置"""
    enabled: bool = True
    path: str = "/chat"


@dataclass
class ChannelsConfig:
    """通道配置"""
    feishu: FeishuConfig = field(default_factory=FeishuConfig)
    wecom: WeComConfig = field(default_factory=WeComConfig)
    webchat: WebChatConfig = field(default_factory=WebChatConfig)


@dataclass
class TeamConfig:
    """团队配置"""
    captain_id: str = ""
    captain_wecom_id: str = ""


@dataclass
class HeartbeatConfig:
    """心跳配置"""
    enabled: bool = True
    check_interval: int = 3600
    quiet_start: str = "23:00"
    quiet_end: str = "08:00"


@dataclass
class DatabaseConfig:
    """数据库配置"""
    url: str = "sqlite+aiosqlite:///data/teambrain.db"


@dataclass
class GatewayConfig:
    """网关配置"""
    host: str = "0.0.0.0"
    port: int = 8080


@dataclass
class AgentSettings:
    """Agent 完整配置"""
    workspace: str = "./agent/workspace"
    name: str = "智慧大脑"
    id: str = "teambrain"
    llm: LLMConfig = field(default_factory=LLMConfig)
    channels: ChannelsConfig = field(default_factory=ChannelsConfig)
    team: TeamConfig = field(default_factory=TeamConfig)
    heartbeat: HeartbeatConfig = field(default_factory=HeartbeatConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    gateway: GatewayConfig = field(default_factory=GatewayConfig)


def _replace_env_vars(value: str) -> str:
    """替换字符串中的环境变量"""
    if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
        env_key = value[2:-1]
        default = None
        if ":-" in env_key:
            env_key, default = env_key.split(":-", 1)
        return os.environ.get(env_key, default if default else value)
    return value


def _process_config_dict(config: Dict[str, Any]) -> Dict[str, Any]:
    """递归处理配置字典，替换环境变量"""
    result = {}
    for key, value in config.items():
        if isinstance(value, dict):
            result[key] = _process_config_dict(value)
        elif isinstance(value, str):
            result[key] = _replace_env_vars(value)
        else:
            result[key] = value
    return result


def load_settings(config_path: Optional[str] = None) -> AgentSettings:
    """
    加载配置

    优先级：环境变量 > config.yaml > 默认值
    """
    settings = AgentSettings()

    if config_path is None:
        config_path = os.environ.get(
            "TEAMBRAIN_CONFIG",
            str(Path(__file__).parent.parent.parent / "config.yaml")
        )

    config_file = Path(config_path)
    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            yaml_config = yaml.safe_load(f) or {}

        yaml_config = _process_config_dict(yaml_config)

        if "agent" in yaml_config:
            agent = yaml_config["agent"]
            settings.workspace = agent.get("workspace", settings.workspace)
            settings.name = agent.get("name", settings.name)
            settings.id = agent.get("id", settings.id)

        if "llm" in yaml_config:
            llm = yaml_config["llm"]
            settings.llm.provider = llm.get("provider", settings.llm.provider)
            settings.llm.model = llm.get("model", settings.llm.model)
            settings.llm.temperature = llm.get("temperature", settings.llm.temperature)
            settings.llm.max_tokens = llm.get("max_tokens", settings.llm.max_tokens)

            if "providers" in llm:
                for name, provider in llm["providers"].items():
                    settings.llm.providers[name] = LLMProviderConfig(
                        base_url=provider.get("base_url", ""),
                        api_key=provider.get("api_key", ""),
                        api_type=provider.get("api_type", "openai")
                    )

        if "channels" in yaml_config:
            channels = yaml_config["channels"]

            if "feishu" in channels:
                feishu = channels["feishu"]
                settings.channels.feishu.enabled = feishu.get("enabled", False)
                settings.channels.feishu.app_id = feishu.get("app_id", "")
                settings.channels.feishu.app_secret = feishu.get("app_secret", "")
                settings.channels.feishu.verification_token = feishu.get("verification_token", "")
                settings.channels.feishu.encrypt_key = feishu.get("encrypt_key", "")

            if "wecom" in channels:
                wecom = channels["wecom"]
                settings.channels.wecom.enabled = wecom.get("enabled", False)
                settings.channels.wecom.corp_id = wecom.get("corp_id", "")
                settings.channels.wecom.agent_id = wecom.get("agent_id", "")
                settings.channels.wecom.secret = wecom.get("secret", "")

            if "webchat" in channels:
                webchat = channels["webchat"]
                settings.channels.webchat.enabled = webchat.get("enabled", True)
                settings.channels.webchat.path = webchat.get("path", "/chat")

        if "team" in yaml_config:
            team = yaml_config["team"]
            settings.team.captain_id = team.get("captain_id", "")
            settings.team.captain_wecom_id = team.get("captain_wecom_id", "")

        if "heartbeat" in yaml_config:
            heartbeat = yaml_config["heartbeat"]
            settings.heartbeat.enabled = heartbeat.get("enabled", True)
            settings.heartbeat.check_interval = heartbeat.get("check_interval", 3600)

            quiet_hours = heartbeat.get("quiet_hours", {})
            settings.heartbeat.quiet_start = quiet_hours.get("start", "23:00")
            settings.heartbeat.quiet_end = quiet_hours.get("end", "08:00")

        if "database" in yaml_config:
            database = yaml_config["database"]
            settings.database.url = database.get("url", settings.database.url)

        if "gateway" in yaml_config:
            gateway = yaml_config["gateway"]
            settings.gateway.host = gateway.get("host", settings.gateway.host)
            settings.gateway.port = gateway.get("port", settings.gateway.port)

    return settings


_settings: Optional[AgentSettings] = None


def get_settings() -> AgentSettings:
    """获取全局配置"""
    global _settings
    if _settings is None:
        _settings = load_settings()
    return _settings


def reload_settings(config_path: Optional[str] = None) -> AgentSettings:
    """重新加载配置"""
    global _settings
    _settings = load_settings(config_path)
    return _settings
