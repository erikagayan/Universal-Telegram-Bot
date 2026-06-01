from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: SecretStr
    groq_api_key: SecretStr
    groq_model: str = "llama-3.1-8b-instant"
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


settings = Settings()
