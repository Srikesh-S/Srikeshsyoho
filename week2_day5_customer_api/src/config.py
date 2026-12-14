from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./customers.db"
    api_key: str = "local-development-key"
    webhook_secret: str = "local-development-webhook-secret"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
