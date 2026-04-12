"""Read structured analysis artifacts for API consumers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TypedDict

from ..config import get_settings
from .analysis_catalog import (
    get_analysis_definition,
    list_analysis_definitions,
    report_base_path,
)


class AnalysisListItem(TypedDict):
    slug: str
    title: str
    summary: str
    chartKind: str
    rowCount: int
    chartPath: str | None
    chartUrl: str | None


class AnalysisDetailPayload(AnalysisListItem):
    sqlFile: str
    rows: list[dict[str, str | int | float | bool | None]]


class SummaryPayload(TypedDict):
    summaryMarkdown: str
    analyses: list[AnalysisListItem]


def _read_json(path: Path) -> list[dict[str, str | int | float | bool | None]]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def _read_markdown(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def _chart_path(slug: str) -> Path:
    settings = get_settings()
    return settings.plots_dir / f"{slug}.png"


def _artifact_urls(slug: str) -> dict[str, str | None]:
    chart_path = _chart_path(slug)
    return {
        "chartPath": str(chart_path) if chart_path.exists() else None,
        "chartUrl": f"/api/v1/assets/plots/{slug}.png" if chart_path.exists() else None,
    }


def list_analyses_payload() -> list[AnalysisListItem]:
    settings = get_settings()
    payload: list[AnalysisListItem] = []
    for definition in list_analysis_definitions():
        result_rows = _read_json(
            report_base_path(settings.reports_dir, definition.slug).with_suffix(".json")
        )
        payload.append(
            {
                "slug": definition.slug,
                "title": definition.title,
                "summary": definition.summary,
                "chartKind": definition.chart_kind,
                "rowCount": len(result_rows),
                **_artifact_urls(definition.slug),
            }
        )
    return payload


def get_analysis_payload(slug: str) -> AnalysisDetailPayload | None:
    settings = get_settings()
    definition = get_analysis_definition(slug)
    if definition is None:
        return None
    rows = _read_json(report_base_path(settings.reports_dir, slug).with_suffix(".json"))
    return {
        "slug": definition.slug,
        "title": definition.title,
        "summary": definition.summary,
        "chartKind": definition.chart_kind,
        "sqlFile": definition.sql_file,
        "rowCount": len(rows),
        "rows": rows,
        **_artifact_urls(slug),
    }


def get_summary_payload() -> SummaryPayload:
    settings = get_settings()
    return {
        "summaryMarkdown": _read_markdown(settings.analysis_summary_path),
        "analyses": list_analyses_payload(),
    }
