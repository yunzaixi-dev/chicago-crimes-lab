"""Database helpers."""

from __future__ import annotations

from contextlib import contextmanager

import psycopg

from .config import DEFAULT_DSN


@contextmanager
def connect(dsn: str = DEFAULT_DSN):
    conn = psycopg.connect(dsn)
    try:
        yield conn
    finally:
        conn.close()
