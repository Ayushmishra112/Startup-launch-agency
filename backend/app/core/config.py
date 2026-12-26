from typing import List, Literal, Optional

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Startup Launch Agency API"
    api_v1_prefix: str = "/api/v1"
    cors_origins: List[str] = ["http://localhost:3001", "http://127.0.0.1:3001"]
    demo_step_delay: float = 0.65
    sse_heartbeat_seconds: float = 15.0
    repository_backend: Literal["memory", "sqlite"] = "sqlite"
    database_path: str = "data/agency.db"
    llm_provider: str = "fake"
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: Optional[SecretStr] = None
    llm_model: str = ""
    llm_timeout_seconds: float = 60.0
    llm_validation_retries: int = 1

    model_config = SettingsConfigDict(env_file=".env", env_prefix="AGENCY_")


settings = Settings()
