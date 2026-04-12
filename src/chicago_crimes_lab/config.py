"""Project-wide configuration defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _env(name: str, default: str) -> str:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value


def _env_optional(name: str) -> str | None:
    value = os.getenv(name)
    if value is None or value == "":
        return None
    return value


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ARCHIVE = ROOT / "archive.zip"
DEFAULT_REPORTS_DIR = ROOT / "reports"
DEFAULT_PLOTS_DIR = ROOT / "plots"
DEFAULT_RECORD_IMAGES_DIR = ROOT / "cache" / "record-images"
DEFAULT_RECORD_IMAGE_MANIFEST = DEFAULT_RECORD_IMAGES_DIR / "manifest.json"
DEFAULT_SQL_DIR = ROOT / "sql"
DEFAULT_ANALYSIS_DIR = ROOT / "analysis"
DEFAULT_ANALYSIS_SUMMARY = DEFAULT_ANALYSIS_DIR / "analysis_summary.md"
DEFAULT_TABLE = "chicago_crimes"
DEFAULT_TRANSLATED_TABLE = "chicago_crimes_zh"
DEFAULT_DSN = "postgresql://postgres:postgres@localhost:5432/app"
DEFAULT_MEILI_MASTER_KEY = "change-me-meili-master-key"
DEFAULT_GEOAPIFY_API_KEY = "ee8b570f104a45f4895fff45037b19e7"
DEFAULT_GEOAPIFY_BASE_URL = "https://maps.geoapify.com/v1/staticmap"


@dataclass(frozen=True)
class Settings:
    root: Path
    archive_path: Path
    reports_dir: Path
    plots_dir: Path
    record_images_dir: Path
    record_image_manifest_path: Path
    sql_dir: Path
    analysis_dir: Path
    analysis_summary_path: Path
    database_url: str
    table_name: str
    translated_table_name: str
    api_host: str
    api_port: int
    api_base_url: str
    web_port: int
    meili_host: str
    meili_master_key: str | None
    meili_index: str
    geoapify_api_key: str | None
    geoapify_base_url: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    root = ROOT
    archive_path = Path(_env("CHICAGO_CRIMES_DATA_ARCHIVE", str(DEFAULT_ARCHIVE)))
    reports_dir = Path(_env("CHICAGO_CRIMES_REPORTS_DIR", str(DEFAULT_REPORTS_DIR)))
    plots_dir = Path(_env("CHICAGO_CRIMES_PLOTS_DIR", str(DEFAULT_PLOTS_DIR)))
    record_images_dir = Path(
        _env("CHICAGO_CRIMES_RECORD_IMAGES_DIR", str(DEFAULT_RECORD_IMAGES_DIR))
    )
    record_image_manifest_path = Path(
        _env(
            "CHICAGO_CRIMES_RECORD_IMAGE_MANIFEST",
            str(DEFAULT_RECORD_IMAGE_MANIFEST),
        )
    )
    sql_dir = Path(_env("CHICAGO_CRIMES_SQL_DIR", str(DEFAULT_SQL_DIR)))
    analysis_dir = Path(_env("CHICAGO_CRIMES_ANALYSIS_DIR", str(DEFAULT_ANALYSIS_DIR)))
    analysis_summary_path = Path(
        _env("CHICAGO_CRIMES_ANALYSIS_SUMMARY", str(DEFAULT_ANALYSIS_SUMMARY))
    )
    database_url = _env("CHICAGO_CRIMES_DATABASE_URL", DEFAULT_DSN)
    table_name = _env("CHICAGO_CRIMES_TABLE_NAME", DEFAULT_TABLE)
    translated_table_name = _env(
        "CHICAGO_CRIMES_TRANSLATED_TABLE_NAME", DEFAULT_TRANSLATED_TABLE
    )
    api_host = _env("CHICAGO_CRIMES_API_HOST", "0.0.0.0")
    api_port = int(_env("CHICAGO_CRIMES_API_PORT", "8100"))
    api_base_url = _env(
        "CHICAGO_CRIMES_API_PUBLIC_BASE_URL",
        f"http://127.0.0.1:{api_port}",
    )
    web_port = int(_env("CHICAGO_CRIMES_WEB_PORT", "3001"))
    meili_host = _env("CHICAGO_CRIMES_MEILI_HOST", "http://127.0.0.1:7700")
    meili_master_key = _env_optional("CHICAGO_CRIMES_MEILI_MASTER_KEY")
    if meili_master_key is None:
        meili_master_key = DEFAULT_MEILI_MASTER_KEY
    meili_index = _env("CHICAGO_CRIMES_MEILI_INDEX", "chicago-crimes-analyses")
    geoapify_api_key = _env_optional("CHICAGO_CRIMES_GEOAPIFY_API_KEY")
    if geoapify_api_key is None:
        geoapify_api_key = DEFAULT_GEOAPIFY_API_KEY
    geoapify_base_url = _env(
        "CHICAGO_CRIMES_GEOAPIFY_BASE_URL", DEFAULT_GEOAPIFY_BASE_URL
    )
    return Settings(
        root=root,
        archive_path=archive_path,
        reports_dir=reports_dir,
        plots_dir=plots_dir,
        record_images_dir=record_images_dir,
        record_image_manifest_path=record_image_manifest_path,
        sql_dir=sql_dir,
        analysis_dir=analysis_dir,
        analysis_summary_path=analysis_summary_path,
        database_url=database_url,
        table_name=table_name,
        translated_table_name=translated_table_name,
        api_host=api_host,
        api_port=api_port,
        api_base_url=api_base_url,
        web_port=web_port,
        meili_host=meili_host,
        meili_master_key=meili_master_key,
        meili_index=meili_index,
        geoapify_api_key=geoapify_api_key,
        geoapify_base_url=geoapify_base_url,
    )
