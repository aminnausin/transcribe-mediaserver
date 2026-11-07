from pydantic_settings import BaseSettings, SettingsConfigDict
from app.services.whisper import ModelName

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "transcribe-mediaserver"
    environment: str = "development"

    redis_host: str = "127.0.0.1"
    redis_password: str | None = None
    redis_port: int = 6379
    
    data_dir: str = "data"
    uploads_dir: str = "cache/uploads"
    transcripts_dir: str = "data/transcripts"
    huggingface_dir: str = "cache/huggingface"

    default_model: ModelName = ModelName.LARGE_V3
    
    idle_timeout: int = 30
    
    mediaserver_api_key: str|None = None
    download_username: str = ""
    download_password: str = ""


settings = Settings()
