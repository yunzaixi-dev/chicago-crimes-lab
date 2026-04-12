"""Import the Chicago crimes CSV from archive.zip into PostgreSQL."""

from __future__ import annotations

import argparse
import csv
import io
from datetime import datetime
from pathlib import Path
import zipfile

from .config import DEFAULT_ARCHIVE, DEFAULT_DSN, DEFAULT_TABLE
from .db import connect
from .utils import quote_ident, snake_case


STRUCTURED_COLUMN_TYPES = {
    "crime_id": "BIGINT",
    "case_number": "TEXT",
    "incident_timestamp": "TIMESTAMP",
    "block": "TEXT",
    "iucr": "TEXT",
    "primary_type": "TEXT",
    "crime_description": "TEXT",
    "location_description": "TEXT",
    "arrest": "BOOLEAN",
    "domestic": "BOOLEAN",
    "beat": "INTEGER",
    "district": "INTEGER",
    "ward": "INTEGER",
    "community_area": "INTEGER",
    "fbi_code": "TEXT",
    "x_coordinate": "INTEGER",
    "y_coordinate": "INTEGER",
    "year": "INTEGER",
    "updated_on": "TIMESTAMP",
    "latitude": "DOUBLE PRECISION",
    "longitude": "DOUBLE PRECISION",
    "location_text": "TEXT",
}


def _raw_column_name(header: str) -> str:
    return f"raw_{snake_case(header)}"


def _find_csv_name(archive_path: Path) -> str:
    with zipfile.ZipFile(archive_path) as zf:
        candidates = [
            info.filename
            for info in zf.infolist()
            if info.filename.lower().endswith(".csv")
        ]
    if not candidates:
        raise FileNotFoundError(f"No CSV file found in {archive_path}")
    return candidates[0]


def _read_headers(archive_path: Path, csv_name: str) -> list[str]:
    with zipfile.ZipFile(archive_path) as zf:
        with zf.open(csv_name, "r") as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8", newline="")
            reader = csv.reader(text)
            try:
                return next(reader)
            except StopIteration as exc:
                raise ValueError("CSV file is empty") from exc


def _ensure_table(conn, table_name: str, headers: list[str]) -> None:
    table_ident = quote_ident(table_name)
    column_defs = [
        f"{quote_ident(column)} {column_type}"
        for column, column_type in STRUCTURED_COLUMN_TYPES.items()
    ]
    column_defs.extend(
        f"{quote_ident(_raw_column_name(header))} TEXT" for header in headers
    )

    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = %s
            """,
            (table_name,),
        )
        existing = {row[0] for row in cur.fetchall()}

        if not existing:
            columns_sql = ", ".join(column_defs)
            cur.execute(f"CREATE TABLE IF NOT EXISTS {table_ident} ({columns_sql})")
            cur.execute(
                f"CREATE INDEX IF NOT EXISTS idx_{table_name}_year ON {table_ident} (year)"
            )
            cur.execute(
                f"CREATE INDEX IF NOT EXISTS idx_{table_name}_primary_type ON {table_ident} (primary_type)"
            )
            cur.execute(
                f"CREATE INDEX IF NOT EXISTS idx_{table_name}_district ON {table_ident} (district)"
            )
            return

        required_columns = list(STRUCTURED_COLUMN_TYPES.items()) + [
            (_raw_column_name(header), "TEXT") for header in headers
        ]
        for column, column_type in required_columns:
            if column not in existing:
                cur.execute(
                    f"ALTER TABLE {table_ident} ADD COLUMN {quote_ident(column)} {column_type}"
                )


def _normalize_value(value: str) -> str | None:
    value = value.strip()
    return value if value else None


def _to_int(value: str | None) -> int | None:
    if not value:
        return None
    return int(value)


def _to_float(value: str | None) -> float | None:
    if not value:
        return None
    return float(value)


def _to_bool(value: str | None) -> bool | None:
    if not value:
        return None
    return value.lower() == "true"


def _to_timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.strptime(value, "%m/%d/%Y %I:%M:%S %p")


def _transform_row(headers: list[str], row: list[str]) -> dict[str, object]:
    raw = {
        _raw_column_name(header): _normalize_value(value)
        for header, value in zip(headers, row)
    }
    return {
        "crime_id": _to_int(raw.get("raw_id")),
        "case_number": raw.get("raw_case_number"),
        "incident_timestamp": _to_timestamp(raw.get("raw_date")),
        "block": raw.get("raw_block"),
        "iucr": raw.get("raw_iucr"),
        "primary_type": raw.get("raw_primary_type"),
        "crime_description": raw.get("raw_description"),
        "location_description": raw.get("raw_location_description"),
        "arrest": _to_bool(raw.get("raw_arrest")),
        "domestic": _to_bool(raw.get("raw_domestic")),
        "beat": _to_int(raw.get("raw_beat")),
        "district": _to_int(raw.get("raw_district")),
        "ward": _to_int(raw.get("raw_ward")),
        "community_area": _to_int(raw.get("raw_community_area")),
        "fbi_code": raw.get("raw_fbi_code"),
        "x_coordinate": _to_int(raw.get("raw_x_coordinate")),
        "y_coordinate": _to_int(raw.get("raw_y_coordinate")),
        "year": _to_int(raw.get("raw_year")),
        "updated_on": _to_timestamp(raw.get("raw_updated_on")),
        "latitude": _to_float(raw.get("raw_latitude")),
        "longitude": _to_float(raw.get("raw_longitude")),
        "location_text": raw.get("raw_location"),
        **raw,
    }


def _insert_rows(
    conn, table_name: str, headers: list[str], rows: list[dict[str, object]]
) -> None:
    if not rows:
        return

    columns = list(STRUCTURED_COLUMN_TYPES.keys()) + [
        _raw_column_name(header) for header in headers
    ]
    column_list = ", ".join(quote_ident(column) for column in columns)
    values = [[row.get(column) for column in columns] for row in rows]

    with conn.cursor() as cur:
        with cur.copy(
            f"COPY {quote_ident(table_name)} ({column_list}) FROM STDIN"
        ) as copy:
            for value_row in values:
                copy.write_row(value_row)


def load_archive_to_postgres(
    archive_path: str | Path = DEFAULT_ARCHIVE,
    dsn: str = DEFAULT_DSN,
    table_name: str = DEFAULT_TABLE,
) -> None:
    archive_path = Path(archive_path)
    csv_name = _find_csv_name(archive_path)
    headers = _read_headers(archive_path, csv_name)

    with connect(dsn) as conn:
        with conn.cursor() as cur:
            _ensure_table(conn, table_name, headers)
            cur.execute(f"TRUNCATE TABLE {quote_ident(table_name)}")

        with zipfile.ZipFile(archive_path) as zf:
            with zf.open(csv_name, "r") as raw:
                text = io.TextIOWrapper(raw, encoding="utf-8", newline="")
                reader = csv.reader(text)
                next(reader)
                batch: list[dict[str, object]] = []
                for row in reader:
                    batch.append(_transform_row(headers, row))
                    if len(batch) >= 20000:
                        _insert_rows(conn, table_name, headers, batch)
                        batch.clear()
                if batch:
                    _insert_rows(conn, table_name, headers, batch)
        conn.commit()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import archive.zip into PostgreSQL")
    parser.add_argument(
        "--archive", default=str(DEFAULT_ARCHIVE), help="Path to archive.zip"
    )
    parser.add_argument("--dsn", default=DEFAULT_DSN, help="PostgreSQL DSN")
    parser.add_argument("--table", default=DEFAULT_TABLE, help="Target table name")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    load_archive_to_postgres(args.archive, args.dsn, args.table)


if __name__ == "__main__":
    main()
