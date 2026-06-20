"""Application configuration."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_ROOT / "data"
RAW_PAGES_DIR = DATA_DIR / "raw_pages"
REPORTS_DIR = DATA_DIR / "reports"
SQLITE_DIR = DATA_DIR / "sqlite"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = ""
    tavily_api_key: str = ""
    serper_api_key: str = ""

    backend_host: str = "localhost"
    backend_port: int = 8000
    frontend_url: str = "http://localhost:3000"

    database_url: str = f"sqlite+aiosqlite:///{SQLITE_DIR / 'company_intelligence.db'}"

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "company_intelligence_docs"

    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    max_crawl_pages_quick: int = 20
    max_crawl_pages_deep: int = 50

    @property
    def has_openai(self) -> bool:
        return bool(self.openai_api_key.strip())

    @property
    def has_tavily(self) -> bool:
        return bool(self.tavily_api_key.strip())

    @property
    def has_serper(self) -> bool:
        return bool(self.serper_api_key.strip())

    @property
    def has_external_search(self) -> bool:
        return self.has_tavily or self.has_serper


@lru_cache
def get_settings() -> Settings:
    return Settings()


def ensure_data_dirs() -> None:
    for directory in (RAW_PAGES_DIR, REPORTS_DIR, SQLITE_DIR):
        directory.mkdir(parents=True, exist_ok=True)
