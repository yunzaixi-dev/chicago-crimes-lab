"""Meilisearch-backed Chinese record search helpers."""

from __future__ import annotations

from typing import Any, TypedDict

from meilisearch_python_sdk import Client
from meilisearch_python_sdk.models.settings import MeilisearchSettings
from psycopg.rows import dict_row

from ..config import get_settings
from ..db import connect
from .translation_service import rebuild_translated_table


class SearchResultItem(TypedDict):
    id: str
    crimeId: int | None
    caseNumber: str | None
    incidentTimestamp: str | None
    block: str | None
    primaryType: str | None
    crimeDescription: str | None
    locationDescription: str | None
    arrest: bool | None
    domestic: bool | None
    beat: int | None
    district: int | None
    ward: int | None
    communityArea: int | None
    summary: str
    formattedSummary: str
    matchedFields: list[str]


class RecordDetailPayload(SearchResultItem):
    iucr: str | None
    fbiCode: str | None
    year: int | None
    updatedOn: str | None
    latitude: float | None
    longitude: float | None
    blockEn: str | None
    primaryTypeEn: str | None
    crimeDescriptionEn: str | None
    locationDescriptionEn: str | None


class SearchResponsePayload(TypedDict):
    query: str
    limit: int
    offset: int
    hasMore: bool
    hits: list[SearchResultItem]


class SearchSuggestionPayload(TypedDict):
    query: str
    suggestions: list[dict[str, object]]


class SearchSuggestionItem(TypedDict):
    type: str
    label: str
    query: str
    crimeId: int | None
    primaryType: str | None
    block: str | None
    locationDescription: str | None


def _meili_client() -> Client:
    settings = get_settings()
    return Client(settings.meili_host, settings.meili_master_key)


def _summary_for_row(row: dict[str, object]) -> str:
    parts = [
        f"类型：{row.get('primary_type') or '—'}",
        f"描述：{row.get('crime_description') or '—'}",
        f"地点：{row.get('location_description') or '—'}",
        f"街段：{row.get('block') or '—'}",
    ]
    return " · ".join(parts)


def _to_result_item(row: dict[str, object]) -> SearchResultItem:
    summary = _summary_for_row(row)
    incident_timestamp = row.get("incident_timestamp")
    return {
        "id": str(row.get("crime_id") or row.get("case_number") or ""),
        "crimeId": row.get("crime_id")
        if isinstance(row.get("crime_id"), int)
        else None,
        "caseNumber": row.get("case_number")
        if isinstance(row.get("case_number"), str)
        else None,
        "incidentTimestamp": str(incident_timestamp)
        if incident_timestamp is not None
        else None,
        "block": row.get("block") if isinstance(row.get("block"), str) else None,
        "primaryType": row.get("primary_type")
        if isinstance(row.get("primary_type"), str)
        else None,
        "crimeDescription": row.get("crime_description")
        if isinstance(row.get("crime_description"), str)
        else None,
        "locationDescription": row.get("location_description")
        if isinstance(row.get("location_description"), str)
        else None,
        "arrest": row.get("arrest") if isinstance(row.get("arrest"), bool) else None,
        "domestic": row.get("domestic")
        if isinstance(row.get("domestic"), bool)
        else None,
        "beat": row.get("beat") if isinstance(row.get("beat"), int) else None,
        "district": row.get("district")
        if isinstance(row.get("district"), int)
        else None,
        "ward": row.get("ward") if isinstance(row.get("ward"), int) else None,
        "communityArea": row.get("community_area")
        if isinstance(row.get("community_area"), int)
        else None,
        "summary": summary,
        "formattedSummary": summary,
    }


def _to_record_detail(row: dict[str, object]) -> RecordDetailPayload:
    item = _to_result_item(row)
    updated_on = row.get("updated_on")
    detail: RecordDetailPayload = {
        **item,
        "iucr": row.get("iucr") if isinstance(row.get("iucr"), str) else None,
        "fbiCode": row.get("fbi_code")
        if isinstance(row.get("fbi_code"), str)
        else None,
        "year": row.get("year") if isinstance(row.get("year"), int) else None,
        "updatedOn": str(updated_on) if updated_on is not None else None,
        "latitude": row.get("latitude")
        if isinstance(row.get("latitude"), float)
        else None,
        "longitude": row.get("longitude")
        if isinstance(row.get("longitude"), float)
        else None,
        "blockEn": row.get("block_en")
        if isinstance(row.get("block_en"), str)
        else None,
        "primaryTypeEn": row.get("primary_type_en")
        if isinstance(row.get("primary_type_en"), str)
        else None,
        "crimeDescriptionEn": row.get("crime_description_en")
        if isinstance(row.get("crime_description_en"), str)
        else None,
        "locationDescriptionEn": row.get("location_description_en")
        if isinstance(row.get("location_description_en"), str)
        else None,
    }
    return detail


def _record_document(row: dict[str, object]) -> dict[str, Any]:
    result = _to_result_item(row)
    search_text = " ".join(
        str(value)
        for value in [
            row.get("primary_type"),
            row.get("crime_description"),
            row.get("location_description"),
            row.get("block"),
            row.get("case_number"),
            row.get("iucr"),
            row.get("fbi_code"),
            row.get("year"),
            row.get("beat"),
            row.get("district"),
            row.get("ward"),
            row.get("community_area"),
            row.get("primary_type_en"),
            row.get("crime_description_en"),
            row.get("location_description_en"),
            row.get("block_en"),
        ]
        if value is not None and str(value).strip()
    )
    return {
        **result,
        "searchText": search_text,
    }


def _wait_for_tasks(client: Client, tasks: list[Any]) -> None:
    for task in tasks:
        task_uid = getattr(task, "task_uid", None)
        if task_uid is None:
            continue
        client.wait_for_task(task_uid, timeout_in_ms=1_200_000, raise_for_status=True)


def _fetch_documents(batch_size: int = 5_000):
    settings = get_settings()
    with connect(settings.database_url) as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                f"""
                SELECT crime_id,
                       case_number,
                       incident_timestamp,
                       block,
                       primary_type,
                       crime_description,
                       location_description,
                       arrest,
                       domestic,
                       beat,
                       district,
                       ward,
                       community_area,
                       iucr,
                       fbi_code,
                       year,
                       primary_type_en,
                       crime_description_en,
                       location_description_en,
                       block_en
                FROM {settings.translated_table_name}
                ORDER BY crime_id
                """
            )
            while True:
                rows = cur.fetchmany(batch_size)
                if not rows:
                    break
                yield [_record_document(row) for row in rows]


def index_search_documents() -> dict[str, object]:
    settings = get_settings()
    rebuild_translated_table()

    client = _meili_client()
    client.delete_index_if_exists(settings.meili_index)
    index = client.get_or_create_index(settings.meili_index, primary_key="id")

    settings_task = index.update_settings(
        MeilisearchSettings(
            searchableAttributes=[
                "searchText",
                "primaryType",
                "crimeDescription",
                "locationDescription",
                "block",
                "caseNumber",
            ],
            displayedAttributes=[
                "id",
                "crimeId",
                "caseNumber",
                "incidentTimestamp",
                "block",
                "primaryType",
                "crimeDescription",
                "locationDescription",
                "arrest",
                "domestic",
                "beat",
                "district",
                "ward",
                "communityArea",
                "summary",
                "formattedSummary",
            ],
            sortableAttributes=["crimeId", "incidentTimestamp"],
            filterableAttributes=[
                "primaryType",
                "locationDescription",
                "arrest",
                "domestic",
                "district",
                "communityArea",
            ],
            typoTolerance=None,
            faceting=None,
            pagination=None,
            prefixSearch="indexingTime",
        )
    )
    client.wait_for_task(
        settings_task.task_uid, timeout_in_ms=1_200_000, raise_for_status=True
    )

    task_infos: list[Any] = []
    total_documents = 0
    for batch in _fetch_documents():
        total_documents += len(batch)
        task_infos.append(index.add_documents(batch, primary_key="id"))

    _wait_for_tasks(client, task_infos)

    return {
        "status": "ok",
        "table": settings.translated_table_name,
        "index": settings.meili_index,
        "documents": total_documents,
    }


def _hit_to_result_item(hit: dict[str, Any]) -> SearchResultItem:
    matched_fields = _matched_fields(hit)
    return {
        "id": str(hit.get("id") or ""),
        "crimeId": hit.get("crimeId") if isinstance(hit.get("crimeId"), int) else None,
        "caseNumber": hit.get("caseNumber")
        if isinstance(hit.get("caseNumber"), str)
        else None,
        "incidentTimestamp": hit.get("incidentTimestamp")
        if isinstance(hit.get("incidentTimestamp"), str)
        else None,
        "block": hit.get("block") if isinstance(hit.get("block"), str) else None,
        "primaryType": hit.get("primaryType")
        if isinstance(hit.get("primaryType"), str)
        else None,
        "crimeDescription": hit.get("crimeDescription")
        if isinstance(hit.get("crimeDescription"), str)
        else None,
        "locationDescription": hit.get("locationDescription")
        if isinstance(hit.get("locationDescription"), str)
        else None,
        "arrest": hit.get("arrest") if isinstance(hit.get("arrest"), bool) else None,
        "domestic": hit.get("domestic")
        if isinstance(hit.get("domestic"), bool)
        else None,
        "beat": hit.get("beat") if isinstance(hit.get("beat"), int) else None,
        "district": hit.get("district")
        if isinstance(hit.get("district"), int)
        else None,
        "ward": hit.get("ward") if isinstance(hit.get("ward"), int) else None,
        "communityArea": hit.get("communityArea")
        if isinstance(hit.get("communityArea"), int)
        else None,
        "summary": hit.get("summary") if isinstance(hit.get("summary"), str) else "",
        "formattedSummary": hit.get("formattedSummary")
        if isinstance(hit.get("formattedSummary"), str)
        else (hit.get("summary") if isinstance(hit.get("summary"), str) else ""),
        "matchedFields": matched_fields,
    }


def _matched_fields(hit: dict[str, Any]) -> list[str]:
    raw_matches = hit.get("_matchesPosition")
    if not isinstance(raw_matches, dict):
        return []

    label_map = {
        "primaryType": "类型",
        "crimeDescription": "描述",
        "locationDescription": "地点",
        "block": "街段",
        "caseNumber": "案号",
        "incidentTimestamp": "时间",
        "summary": "摘要",
        "formattedSummary": "摘要",
        "searchText": "搜索文本",
    }

    matched_fields: list[str] = []
    seen: set[str] = set()
    for key in raw_matches:
        label = label_map.get(key)
        if not label or label in seen:
            continue
        seen.add(label)
        matched_fields.append(label)
    return matched_fields


def search_documents(
    query: str, limit: int = 20, offset: int = 0
) -> SearchResponsePayload:
    normalized_query = " ".join(query.split())
    if not normalized_query:
        return {
            "query": "",
            "limit": limit,
            "offset": offset,
            "hasMore": False,
            "hits": [],
        }

    settings = get_settings()
    client = _meili_client()
    index = client.index(settings.meili_index)
    result = index.search(
        normalized_query,
        limit=limit,
        offset=offset,
        attributes_to_retrieve=[
            "id",
            "crimeId",
            "caseNumber",
            "incidentTimestamp",
            "block",
            "primaryType",
            "crimeDescription",
            "locationDescription",
            "arrest",
            "domestic",
            "beat",
            "district",
            "ward",
            "communityArea",
            "summary",
            "formattedSummary",
        ],
        matching_strategy="last",
        show_matches_position=True,
    )
    total_hits = result.estimated_total_hits or result.total_hits or 0
    hits = [_hit_to_result_item(hit) for hit in result.hits]

    return {
        "query": normalized_query,
        "limit": limit,
        "offset": offset,
        "hasMore": offset + len(hits) < total_hits,
        "hits": hits,
    }


def get_record_detail(crime_id: int) -> RecordDetailPayload | None:
    settings = get_settings()

    with connect(settings.database_url) as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                f"""
                SELECT crime_id,
                       case_number,
                       incident_timestamp,
                       block,
                       primary_type,
                       crime_description,
                       location_description,
                       arrest,
                       domestic,
                       beat,
                       district,
                       ward,
                       community_area,
                       iucr,
                       fbi_code,
                       year,
                       updated_on,
                       latitude,
                       longitude,
                       block_en,
                       primary_type_en,
                       crime_description_en,
                       location_description_en
                FROM {settings.translated_table_name}
                WHERE crime_id = %s
                LIMIT 1
                """,
                (crime_id,),
            )
            row = cur.fetchone()

    if row is None:
        return None

    return _to_record_detail(row)


def suggest_queries(query: str, limit: int = 8) -> SearchSuggestionPayload:
    normalized_query = " ".join(query.split())
    if not normalized_query:
        return {"query": "", "suggestions": []}

    settings = get_settings()
    client = _meili_client()
    index = client.index(settings.meili_index)
    result = index.search(
        normalized_query,
        limit=max(limit * 4, 16),
        offset=0,
        attributes_to_retrieve=[
            "crimeId",
            "primaryType",
            "crimeDescription",
            "locationDescription",
            "block",
            "summary",
            "formattedSummary",
        ],
        matching_strategy="last",
    )

    suggestions: list[SearchSuggestionItem] = []
    seen_categories: set[str] = set()
    seen_records: set[int] = set()

    for hit in result.hits:
        primary_type = hit.get("primaryType")
        if not isinstance(primary_type, str):
            continue
        category = " ".join(primary_type.split())
        if not category or category in seen_categories:
            continue
        if (
            normalized_query not in category
            and normalized_query.lower() not in category.lower()
        ):
            continue
        seen_categories.add(category)
        suggestions.append(
            {
                "type": "category",
                "label": category,
                "query": category,
                "crimeId": None,
                "primaryType": category,
                "block": None,
                "locationDescription": None,
            }
        )
        break

    for hit in result.hits:
        crime_id = hit.get("crimeId")
        if not isinstance(crime_id, int) or crime_id in seen_records:
            continue

        primary_type = hit.get("primaryType")
        crime_description = hit.get("crimeDescription")
        block = hit.get("block")
        location_description = hit.get("locationDescription")
        summary = hit.get("formattedSummary") or hit.get("summary")

        parts = []
        if isinstance(primary_type, str) and primary_type.strip():
            parts.append(" ".join(primary_type.split()))
        if isinstance(crime_description, str) and crime_description.strip():
            parts.append(" ".join(crime_description.split()))
        if isinstance(block, str) and block.strip():
            parts.append(" ".join(block.split()))
        elif isinstance(location_description, str) and location_description.strip():
            parts.append(" ".join(location_description.split()))

        label = " · ".join(parts[:3]).strip()
        if not label and isinstance(summary, str):
            label = " ".join(summary.split())[:80]
        if not label:
            continue

        seen_records.add(crime_id)
        suggestions.append(
            {
                "type": "record",
                "label": label,
                "query": normalized_query,
                "crimeId": crime_id,
                "primaryType": primary_type if isinstance(primary_type, str) else None,
                "block": block if isinstance(block, str) else None,
                "locationDescription": location_description
                if isinstance(location_description, str)
                else None,
            }
        )
        if len(suggestions) >= limit:
            return {"query": normalized_query, "suggestions": suggestions}

    return {"query": normalized_query, "suggestions": suggestions}
