import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class FeishuConfig(BaseSettings):
    app_id: str = Field(default="", alias="FEISHU_APP_ID")
    app_secret: str = Field(default="", alias="FEISHU_APP_SECRET")
    verification_token: str = Field(default="", alias="FEISHU_VERIFICATION_TOKEN")
    encrypt_key: str = Field(default="", alias="FEISHU_ENCRYPT_KEY")

    class Config:
        populate_by_name = True


class LLMConfig(BaseSettings):
    provider: str = "deepseek"
    model: str = "deepseek-chat"
    temperature: float = 0.7
    max_tokens: int = 4096
    dashscope_api_key: str = Field(default="", alias="DASHSCOPE_API_KEY")
    deepseek_api_key: str = Field(default="", alias="DEEPSEEK_API_KEY")

    class Config:
        populate_by_name = True

    @property
    def api_key(self) -> str:
        if self.provider == "qwen":
            return self.dashscope_api_key
        return self.deepseek_api_key

    @property
    def base_url(self) -> str:
        if self.provider == "qwen":
            return "https://dashscope.aliyuncs.com/compatible-mode/v1"
        return "https://api.deepseek.com"


class TeamConfig(BaseSettings):
    captain_feishu_id: str = Field(default="", alias="CAPTAIN_FEISHU_ID")

    class Config:
        populate_by_name = True


class AppConfig(BaseSettings):
    host: str = "0.0.0.0"
    port: int = 8080
    log_level: str = Field(default="info", alias="LOG_LEVEL")

    class Config:
        populate_by_name = True


class ConversationConfig(BaseSettings):
    max_history: int = 20
    summary_threshold: int = 30


class Settings:
    def __init__(self):
        self.feishu = FeishuConfig()
        self.llm = LLMConfig()
        self.team = TeamConfig()
        self.app = AppConfig()
        self.conversation = ConversationConfig()
        self.db_path = BASE_DIR / "data" / "teambrain.db"


settings = Settings()
