from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    APP_NAME: str = "Compte-Rendu Audio"
    DEBUG: bool = False
    SECRET_KEY: str = "changez-moi"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8
    DATABASE_URL: str = "sqlite:////app/storage_files/compte_rendu.db"
    STORAGE_DIR: Path = Path("/app/storage_files")
    MAX_AUDIO_SIZE_MB: int = 500
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "mistral"
    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 25
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "compterendu@monentreprise.local"
    SMTP_TLS: bool = False

    class Config:
        env_file = ".env"

settings = Settings()
settings.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
(settings.STORAGE_DIR / "audio").mkdir(exist_ok=True)
(settings.STORAGE_DIR / "transcriptions").mkdir(exist_ok=True)
(settings.STORAGE_DIR / "exports").mkdir(exist_ok=True)
