"""Local filesystem storage."""

from pathlib import Path

from app.config import RAW_PAGES_DIR, REPORTS_DIR, ensure_data_dirs


class LocalStorage:
    def __init__(self) -> None:
        ensure_data_dirs()

    def analysis_raw_dir(self, analysis_id: str) -> Path:
        path = RAW_PAGES_DIR / analysis_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    def analysis_report_dir(self, analysis_id: str) -> Path:
        path = REPORTS_DIR / analysis_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    def save_raw_page(self, analysis_id: str, slug: str, html: str) -> Path:
        directory = self.analysis_raw_dir(analysis_id)
        path = directory / f"{slug}.html"
        path.write_text(html, encoding="utf-8")
        return path

    def save_clean_text(self, analysis_id: str, slug: str, text: str) -> Path:
        directory = self.analysis_raw_dir(analysis_id)
        path = directory / f"{slug}.txt"
        path.write_text(text, encoding="utf-8")
        return path

    def save_report_json(self, analysis_id: str, content: str) -> Path:
        directory = self.analysis_report_dir(analysis_id)
        path = directory / "report.json"
        path.write_text(content, encoding="utf-8")
        return path
