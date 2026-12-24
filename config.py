from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./sentinelmesh.db"
    api_key: str = "local-demo-key-change-me"
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-3-5-haiku-latest"
    allow_demo_identity: bool = True
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
