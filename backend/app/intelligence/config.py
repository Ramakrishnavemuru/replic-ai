import shutil
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    app_env: Literal["development", "production"] = "development"
    database_url: str = "sqlite:///./data/replicai.db"
    storage_root: Path = Path("./data/storage")
    auth_secret: SecretStr = SecretStr("")
    session_hours: int = Field(168, ge=1, le=720)
    allowed_origins: str = "http://127.0.0.1:5173,http://localhost:5173"
    max_upload_mb: int = Field(50, ge=1, le=100)
    dataset_mb: int = Field(12, ge=1, le=50)
    dataset_rows: int = Field(30000, ge=10, le=100000)
    dataset_columns: int = Field(100, ge=2, le=300)
    dataset_cells: int = Field(600000, ge=10, le=2000000)
    dataset_seconds: int = Field(35, ge=1, le=120)
    lab_image_id: str = ""
    agent_scheduler: bool = True
    lab_extended: bool = False
    podman_scratch_directory: Path = Path("./data/sandbox")
    lab_timeout: int = Field(90, ge=1, le=600)
    lab_memory_mb: int = Field(768, ge=256, le=4096)
    max_pdf_pages: int = Field(200, ge=1, le=500)
    max_batch: int = Field(5, ge=1, le=10)
    ocr_enabled: bool = True
    ocr_workers: int = Field(1, ge=1, le=4)
    ingest_workers: int = Field(2, ge=1, le=8)
    max_pending_jobs: int = Field(40, ge=1, le=500)
    process_timeout: int = Field(300, ge=5, le=1800)
    llm_max_chunks: int = Field(12, ge=1, le=100)

    @property
    def origins(self):
        return [o.strip() for o in self.allowed_origins.split(",")]

    @property
    def limit(self):
        return self.max_upload_mb * 1_000_000

    @property
    def ocr(self):
        return self.ocr_enabled and bool(shutil.which("tesseract"))

    @model_validator(mode="after")
    def check(self):
        if self.app_env == "production" and len(self.auth_secret.get_secret_value()) < 32:
            raise ValueError("Set AUTH_SECRET to at least 32 random characters in production")
        for origin in self.origins:
            parsed = urlsplit(origin)
            if (
                (self.app_env == "production" and parsed.scheme != "https")
                or not parsed.hostname
                or parsed.scheme not in ("http", "https")
                or parsed.path
                or parsed.username
                or parsed.fragment
                or parsed.query
                or "*" in origin
            ):
                raise ValueError(
                    "ALLOWED_ORIGINS requires origins without paths and HTTPS in production"
                )
        return self
