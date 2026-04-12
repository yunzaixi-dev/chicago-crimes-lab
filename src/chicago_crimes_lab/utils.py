"""Shared helpers."""

from __future__ import annotations

from pathlib import Path
import re


def quote_ident(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'


def slugify_filename(name: str) -> str:
    safe = name.lower().replace(" ", "_")
    for char in ["/", "\\", ":", "*", "?", '"', "<", ">", "|"]:
        safe = safe.replace(char, "_")
    return safe


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def snake_case(name: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip().lower())
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    if normalized and normalized[0].isdigit():
        normalized = f"col_{normalized}"
    return normalized or "unnamed_column"
