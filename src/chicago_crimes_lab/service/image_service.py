"""Record image enrichment using Geoapify-backed Chicago map snapshots."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict
from urllib.parse import unquote
from urllib.error import URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from psycopg.rows import dict_row

from ..config import get_settings
from ..db import connect


class RecordImageItem(TypedDict):
    imageUrl: str
    sourceUrl: str | None
    sourceName: str
    sourceType: str
    title: str
    caption: str
    fetchedAt: str
    isFallback: bool


class RecordImagePayload(TypedDict):
    crimeId: int
    status: str
    images: list[RecordImageItem]


class RecordImageRecord(TypedDict):
    crimeId: int
    caseNumber: str | None
    block: str | None
    blockEn: str | None
    primaryType: str | None
    primaryTypeEn: str | None
    crimeDescription: str | None
    crimeDescriptionEn: str | None
    locationDescription: str | None
    locationDescriptionEn: str | None
    district: int | None
    year: int | None
    latitude: float | None
    longitude: float | None


CHICAGO_CENTER_LATITUDE = 41.8781
CHICAGO_CENTER_LONGITUDE = -87.6298
CHICAGO_MIN_LATITUDE = 41.6445
CHICAGO_MAX_LATITUDE = 42.0230
CHICAGO_MIN_LONGITUDE = -87.9401
CHICAGO_MAX_LONGITUDE = -87.5237


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _manifest_path() -> Path:
    settings = get_settings()
    settings.record_images_dir.mkdir(parents=True, exist_ok=True)
    return settings.record_image_manifest_path


def _load_manifest() -> dict[str, RecordImagePayload]:
    path = _manifest_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _save_manifest(manifest: dict[str, RecordImagePayload]) -> None:
    path = _manifest_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def _map_fallback(record: RecordImageRecord) -> list[RecordImageItem]:
    latitude = record.get("latitude")
    longitude = record.get("longitude")
    has_coordinates = isinstance(latitude, float) and isinstance(longitude, float)
    block = record.get("block") or record.get("locationDescription") or "案件位置"
    settings = get_settings()
    image_url = (
        f"{settings.api_base_url}/api/v1/records/{record['crimeId']}/map"
        if settings.api_base_url
        else f"/api/v1/records/{record['crimeId']}/map"
    )
    return [
        {
            "imageUrl": image_url,
            "sourceUrl": _geoapify_map_source_url(
                latitude if has_coordinates else None,
                longitude if has_coordinates else None,
            ),
            "sourceName": "Geoapify Static Map",
            "sourceType": "map",
            "title": str(block),
            "caption": (
                "根据案件坐标生成的芝加哥定位地图。"
                if has_coordinates
                else "该案件缺少坐标，当前展示芝加哥中心区域地图作为近似回退。"
            ),
            "fetchedAt": _iso_now(),
            "isFallback": not has_coordinates,
        }
    ]


def fetch_record_map_image(crime_id: int) -> tuple[bytes, str] | None:
    record = _fetch_record(crime_id)
    if record is None:
        return None

    latitude = record.get("latitude")
    longitude = record.get("longitude")
    has_coordinates = isinstance(latitude, float) and isinstance(longitude, float)
    map_url = _geoapify_map_source_url(
        latitude if has_coordinates else None,
        longitude if has_coordinates else None,
    )

    try:
        request = Request(
            map_url,
            headers={
                "User-Agent": "ChicagoCrimesLab/0.1 (+https://localhost)",
                "Accept": "image/png,image/*;q=0.9,*/*;q=0.1",
            },
        )
        with urlopen(request, timeout=20) as response:
            content_type = response.headers.get_content_type() or "image/png"
            return response.read(), content_type
    except URLError:
        block = record.get("block") or record.get("locationDescription") or "案件位置"
        svg = _generated_map_svg(
            title=str(block),
            subtitle=str(record.get("primaryType") or "芝加哥案件定位"),
            latitude=latitude if has_coordinates else None,
            longitude=longitude if has_coordinates else None,
        )
        return svg.encode("utf-8"), "image/svg+xml"


def _geoapify_map_source_url(
    latitude: float | None,
    longitude: float | None,
) -> str:
    settings = get_settings()
    center_lat = latitude if latitude is not None else CHICAGO_CENTER_LATITUDE
    center_lon = longitude if longitude is not None else CHICAGO_CENTER_LONGITUDE
    has_coordinates = latitude is not None and longitude is not None
    params = {
        "style": "dark-matter-brown",
        "width": "1280",
        "height": "720",
        "center": f"lonlat:{center_lon},{center_lat}",
        "zoom": "15.8" if has_coordinates else "11.8",
        "apiKey": settings.geoapify_api_key or "",
    }
    if has_coordinates:
        params["marker"] = (
            f"lonlat:{center_lon},{center_lat};type:material;color:#ff6b3d;size:x-large;icon:circle"
        )
    return f"{settings.geoapify_base_url}?{urlencode(params)}"


def _generated_map_data_url(
    title: str,
    subtitle: str,
    latitude: float | None,
    longitude: float | None,
) -> str:
    width = 1200
    height = 675
    margin = 92
    map_x = margin
    map_y = 118
    map_width = width - margin * 2
    map_height = 390
    has_coordinates = latitude is not None and longitude is not None

    if has_coordinates:
        x_ratio = (longitude - CHICAGO_MIN_LONGITUDE) / (
            CHICAGO_MAX_LONGITUDE - CHICAGO_MIN_LONGITUDE
        )
        y_ratio = (CHICAGO_MAX_LATITUDE - latitude) / (
            CHICAGO_MAX_LATITUDE - CHICAGO_MIN_LATITUDE
        )
        marker_x = map_x + max(0.08, min(0.92, x_ratio)) * map_width
        marker_y = map_y + max(0.08, min(0.92, y_ratio)) * map_height
    else:
        marker_x = map_x + map_width * 0.54
        marker_y = map_y + map_height * 0.46

    safe_title = _escape_xml(title)
    safe_subtitle = _escape_xml(subtitle)
    footer = (
        f"坐标 {latitude:.5f}, {longitude:.5f}"
        if has_coordinates and latitude is not None and longitude is not None
        else "未提供坐标，使用芝加哥中心区域示意"
    )
    safe_footer = _escape_xml(footer)
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
      <defs>
        <linearGradient id="bg" x1="0" x2="1" y1="0" y2="1">
          <stop offset="0%" stop-color="#f8fafc"/>
          <stop offset="100%" stop-color="#eef2f7"/>
        </linearGradient>
        <linearGradient id="lake" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stop-color="#d9ecff"/>
          <stop offset="100%" stop-color="#c7e0fb"/>
        </linearGradient>
      </defs>
      <rect width="{width}" height="{height}" rx="34" fill="url(#bg)"/>
      <rect x="{map_x}" y="{map_y}" width="{map_width}" height="{map_height}" rx="28" fill="#f4f1ec" stroke="#d8d2c8"/>
      <path d="M {map_x + map_width * 0.73:.1f} {map_y + 14:.1f} C {map_x + map_width * 0.83:.1f} {map_y + map_height * 0.18:.1f}, {map_x + map_width * 0.88:.1f} {map_y + map_height * 0.36:.1f}, {map_x + map_width * 0.83:.1f} {map_y + map_height * 0.58:.1f} C {map_x + map_width * 0.78:.1f} {map_y + map_height * 0.76:.1f}, {map_x + map_width * 0.84:.1f} {map_y + map_height * 0.92:.1f}, {map_x + map_width * 0.79:.1f} {map_y + map_height - 14:.1f} L {map_x + map_width - 18:.1f} {map_y + map_height - 14:.1f} L {map_x + map_width - 18:.1f} {map_y + 14:.1f} Z" fill="url(#lake)" opacity="0.9"/>
      <g stroke="#d7d0c5" stroke-width="1.5" opacity="0.95">
        <path d="M {map_x + 36} {map_y + 72} C {map_x + 246} {map_y + 24}, {map_x + 394} {map_y + 116}, {map_x + 616} {map_y + 88}" fill="none"/>
        <path d="M {map_x + 82} {map_y + 154} C {map_x + 248} {map_y + 220}, {map_x + 412} {map_y + 168}, {map_x + 664} {map_y + 202}" fill="none"/>
        <path d="M {map_x + 44} {map_y + 252} C {map_x + 186} {map_y + 208}, {map_x + 344} {map_y + 286}, {map_x + 598} {map_y + 266}" fill="none"/>
        <path d="M {map_x + 74} {map_y + 332} C {map_x + 248} {map_y + 366}, {map_x + 362} {map_y + 316}, {map_x + 614} {map_y + 348}" fill="none"/>
        <path d="M {map_x + 148} {map_y + 42} L {map_x + 188} {map_y + map_height - 38}"/>
        <path d="M {map_x + 282} {map_y + 36} L {map_x + 324} {map_y + map_height - 44}"/>
        <path d="M {map_x + 418} {map_y + 42} L {map_x + 444} {map_y + map_height - 36}"/>
        <path d="M {map_x + 566} {map_y + 40} L {map_x + 584} {map_y + map_height - 42}"/>
      </g>
      <g>
        <circle cx="{marker_x:.1f}" cy="{marker_y:.1f}" r="17" fill="#0075de" opacity="0.18"/>
        <circle cx="{marker_x:.1f}" cy="{marker_y:.1f}" r="10" fill="#0075de"/>
        <circle cx="{marker_x:.1f}" cy="{marker_y:.1f}" r="4" fill="#ffffff"/>
      </g>
      <text x="{margin}" y="70" fill="#111827" font-size="44" font-family="Inter, Arial, sans-serif" font-weight="700">{safe_title}</text>
      <text x="{margin}" y="102" fill="#4b5563" font-size="24" font-family="Inter, Arial, sans-serif">{safe_subtitle}</text>
      <text x="{margin}" y="560" fill="#5b6470" font-size="22" font-family="Inter, Arial, sans-serif">{safe_footer}</text>
      <text x="{margin}" y="596" fill="#7b8491" font-size="20" font-family="Inter, Arial, sans-serif">Chicago Crimes Lab · Generated Chicago Map</text>
    </svg>
    """
    compact = " ".join(svg.split())
    return f"data:image/svg+xml;charset=utf-8,{quote(compact)}"


def _generated_map_svg(
    title: str,
    subtitle: str,
    latitude: float | None,
    longitude: float | None,
) -> str:
    encoded = _generated_map_data_url(
        title, subtitle, latitude, longitude
    ).removeprefix("data:image/svg+xml;charset=utf-8,")
    return unquote(encoded)


def _escape_xml(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _fetch_record(crime_id: int) -> RecordImageRecord | None:
    settings = get_settings()
    with connect(settings.database_url) as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                f"""
                SELECT crime_id,
                       case_number,
                       block,
                       block_en,
                       primary_type,
                       primary_type_en,
                       crime_description,
                       crime_description_en,
                       location_description,
                       location_description_en,
                       district,
                       year,
                       latitude,
                       longitude
                FROM {settings.translated_table_name}
                WHERE crime_id = %s
                LIMIT 1
                """,
                (crime_id,),
            )
            row = cur.fetchone()
    if row is None:
        return None
    return {
        "crimeId": row.get("crime_id"),
        "caseNumber": row.get("case_number"),
        "block": row.get("block"),
        "blockEn": row.get("block_en"),
        "primaryType": row.get("primary_type"),
        "primaryTypeEn": row.get("primary_type_en"),
        "crimeDescription": row.get("crime_description"),
        "crimeDescriptionEn": row.get("crime_description_en"),
        "locationDescription": row.get("location_description"),
        "locationDescriptionEn": row.get("location_description_en"),
        "district": row.get("district"),
        "year": row.get("year"),
        "latitude": row.get("latitude"),
        "longitude": row.get("longitude"),
    }


def build_record_images(crime_id: int) -> RecordImagePayload | None:
    record = _fetch_record(crime_id)
    if record is None:
        return None
    images = _map_fallback(record)
    status = "ok" if images and not images[0]["isFallback"] else "fallback"
    payload: RecordImagePayload = {
        "crimeId": crime_id,
        "status": status if images else "empty",
        "images": images,
    }
    manifest = _load_manifest()
    manifest[str(crime_id)] = payload
    _save_manifest(manifest)
    return payload


def get_record_images(
    crime_id: int, refresh: bool = False
) -> RecordImagePayload | None:
    manifest = _load_manifest()
    cached = manifest.get(str(crime_id))
    if cached is not None and not refresh:
        return cached
    return build_record_images(crime_id)
