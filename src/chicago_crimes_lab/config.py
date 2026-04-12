"""Project-wide configuration defaults."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ARCHIVE = ROOT / "archive.zip"
DEFAULT_REPORTS_DIR = ROOT / "reports"
DEFAULT_PLOTS_DIR = ROOT / "plots"
DEFAULT_SQL_DIR = ROOT / "sql"
DEFAULT_ANALYSIS_DIR = ROOT / "analysis"
DEFAULT_DSN = "postgresql://postgres:postgres@localhost:5432/app"
DEFAULT_TABLE = "chicago_crimes"
DEFAULT_ANALYSIS_SUMMARY = DEFAULT_ANALYSIS_DIR / "analysis_summary.md"
