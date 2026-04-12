"""Helpers for controlled pipeline refresh operations."""

from __future__ import annotations

from typing import TypedDict

from ..analysis_runner import export_all
from ..config import get_settings
from ..plotter import make_plots


class PipelineRefreshPayload(TypedDict):
    status: str
    plotsGenerated: int


def refresh_analysis_outputs() -> PipelineRefreshPayload:
    settings = get_settings()
    export_all(
        settings.sql_dir,
        settings.reports_dir,
        settings.database_url,
        settings.analysis_summary_path,
    )
    plot_paths = make_plots(settings.reports_dir, settings.plots_dir)
    return {
        "status": "ok",
        "plotsGenerated": len(plot_paths),
    }
