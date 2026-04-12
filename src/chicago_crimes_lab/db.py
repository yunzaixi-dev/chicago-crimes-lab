"""Database helpers."""

from __future__ import annotations

from contextlib import contextmanager

import psycopg

from .config import DEFAULT_DSN, get_settings


@contextmanager
def connect(dsn: str = DEFAULT_DSN):
    conn = psycopg.connect(dsn)
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def connect_default():
    settings = get_settings()
    with connect(settings.database_url) as conn:
        yield conn
