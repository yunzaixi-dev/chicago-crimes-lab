"""Static metadata for analysis outputs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AnalysisDefinition:
    slug: str
    title: str
    summary: str
    chart_kind: str
    sql_file: str


ANALYSIS_DEFINITIONS: tuple[AnalysisDefinition, ...] = (
    AnalysisDefinition(
        slug="01_overall_crime_count",
        title="总体犯罪规模",
        summary="查看全数据集的总体记录量，为后续分析提供规模基线。",
        chart_kind="metric",
        sql_file="01_overall_crime_count.sql",
    ),
    AnalysisDefinition(
        slug="02_top_primary_types",
        title="主要犯罪类型 Top 10",
        summary="比较最常见的犯罪主类型，快速识别城市治安中的高频问题。",
        chart_kind="bar",
        sql_file="02_top_primary_types.sql",
    ),
    AnalysisDefinition(
        slug="03_yearly_trends",
        title="年度趋势",
        summary="观察 2001 年以来整体案件数量的年度波动。",
        chart_kind="line",
        sql_file="03_yearly_trends.sql",
    ),
    AnalysisDefinition(
        slug="04_monthly_trends",
        title="月度趋势",
        summary="观察全年月份维度的案件波动，判断季节性高发时段。",
        chart_kind="line",
        sql_file="04_monthly_trends.sql",
    ),
    AnalysisDefinition(
        slug="05_weekday_distribution",
        title="星期分布",
        summary="比较周一到周日的犯罪数量差异，判断周内节律。",
        chart_kind="bar",
        sql_file="05_weekday_distribution.sql",
    ),
    AnalysisDefinition(
        slug="06_hourly_distribution",
        title="24 小时分布",
        summary="按小时查看高发时间段，用于识别昼夜风险差异。",
        chart_kind="line",
        sql_file="06_hourly_distribution.sql",
    ),
    AnalysisDefinition(
        slug="07_arrest_rate_by_primary_type",
        title="按类型逮捕率",
        summary="比较不同犯罪类型的逮捕率，反映执法特征与事件类型差异。",
        chart_kind="bar",
        sql_file="07_arrest_rate_by_primary_type.sql",
    ),
    AnalysisDefinition(
        slug="08_domestic_share",
        title="家庭相关案件占比",
        summary="对比 domestic 与 non-domestic 案件规模。",
        chart_kind="pie",
        sql_file="08_domestic_share.sql",
    ),
    AnalysisDefinition(
        slug="09_top_community_areas",
        title="高发社区区域",
        summary="查看社区区域层面的高发分布，识别空间热点。",
        chart_kind="bar",
        sql_file="09_top_community_areas.sql",
    ),
    AnalysisDefinition(
        slug="10_top_beats",
        title="高发 Beat",
        summary="从 Beat 维度观察案件聚集，补充执法单元视角。",
        chart_kind="bar",
        sql_file="10_top_beats.sql",
    ),
    AnalysisDefinition(
        slug="11_top_location_descriptions",
        title="高发地点类型",
        summary="分析最常见的地点描述，比较街道、住宅、公寓等场景。",
        chart_kind="bar",
        sql_file="11_top_location_descriptions.sql",
    ),
    AnalysisDefinition(
        slug="12_fbi_code_summary",
        title="FBI 分类汇总",
        summary="从 FBI Code 角度观察案件分类结构。",
        chart_kind="bar",
        sql_file="12_fbi_code_summary.sql",
    ),
)


def list_analysis_definitions() -> list[AnalysisDefinition]:
    return list(ANALYSIS_DEFINITIONS)


def get_analysis_definition(slug: str) -> AnalysisDefinition | None:
    for definition in ANALYSIS_DEFINITIONS:
        if definition.slug == slug:
            return definition
    return None


def report_base_path(reports_dir: Path, slug: str) -> Path:
    return reports_dir / slug
