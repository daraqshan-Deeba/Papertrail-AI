from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr


class Settings(BaseSettings):
    database_url: str = "sqlite:///./papertrail.db"
    frontend_origin: str = "http://localhost:5173"
    upload_dir: str = "uploads"
    max_upload_mb: int = 10
    tesseract_cmd: str | None = None
    ocr_language: str = "eng"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-6-luna"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
