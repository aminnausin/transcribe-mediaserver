from pydantic_settings import BaseSettings, SettingsConfigDict
from app.services.transcriber import ModelName

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    app_name: str = "transcribe-mediaserver"
    environment: str = "development"

    redis_url: str | None = None

    data_dir: str = "data"
    uploads_dir: str = "cache/uploads"
    transcripts_dir: str = "data/transcripts"
    huggingface_dir: str = "cache/huggingface"

    default_model: ModelName = ModelName.LARGE_V3


settings = Settings()
