from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Szept"
    app_env: str = "development"

    database_url: str = "sqlite:///./szept.db"

    secret_key: str = "CHANGE_THIS_SECRET_KEY"
    session_expire_hours: int = 168

    model_config = SettingsConfigDict(
        env_file="backend/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
