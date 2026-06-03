from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: SecretStr
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_api_key: SecretStr
    llm_model: str = "llama-3.1-8b-instant"
    manager_ids: list[int] = []
    boss_ids: list[int] = []
    redis_url: str = "redis://localhost:6379/0"
    webhook_url: str
    webhook_path: str = "/webhook"
    webhook_secret: SecretStr | None = None
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("manager_ids", "boss_ids", mode="before")
    @classmethod
    def parse_manager_ids(cls, value: object) -> list[int]:
        if isinstance(value, list):
            return value
        if not value:
            return []
        return [int(item.strip()) for item in str(value).split(",") if item.strip()]


settings = Settings()
