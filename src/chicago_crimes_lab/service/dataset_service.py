"""Dataset-level metadata and health helpers."""

from __future__ import annotations

from typing import TypedDict

from psycopg import sql

from ..config import get_settings
from ..db import connect


class DatasetStatusPayload(TypedDict):
    archiveExists: bool
    tableName: str
    rowCount: int
    minYear: int | None
    maxYear: int | None


def _safe_table_identifier(name: str) -> sql.Identifier:
    if not name or "." in name:
        raise ValueError("Unsupported table name")
    return sql.Identifier(name)


def get_dataset_status() -> DatasetStatusPayload:
    settings = get_settings()
    archive_exists = settings.archive_path.exists()
    table_name = _safe_table_identifier(settings.table_name)
    with connect(settings.database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                sql.SQL("SELECT COUNT(*), MIN(year), MAX(year) FROM {} ").format(
                    table_name
                )
            )
            row = cur.fetchone()
            if row is None:
                raise RuntimeError("Dataset status query returned no rows")
            total_rows, min_year, max_year = row
    return {
        "archiveExists": archive_exists,
        "tableName": settings.table_name,
        "rowCount": total_rows,
        "minYear": min_year,
        "maxYear": max_year,
    }
