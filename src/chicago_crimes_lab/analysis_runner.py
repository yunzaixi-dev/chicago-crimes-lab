"""Execute analysis SQL files and export CSV/JSON results."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import re

from .config import (
    DEFAULT_ANALYSIS_SUMMARY,
    DEFAULT_DSN,
    DEFAULT_REPORTS_DIR,
    DEFAULT_SQL_DIR,
    get_settings,
)
from .db import connect
from .utils import ensure_parent, slugify_filename


def read_sql(path: Path) -> str:
    settings = get_settings()
    content = path.read_text(encoding="utf-8")
    return re.sub(r"\bchicago_crimes\b", settings.translated_table_name, content)


def run_sql_file(conn, sql_path: Path):
    with conn.cursor() as cur:
        cur.execute(read_sql(sql_path))
        if cur.description is None:
            return [], []
        columns = [col.name for col in cur.description]
        rows = cur.fetchall()
        return columns, rows


def export_result(columns, rows, output_base: Path) -> None:
    csv_path = output_base.with_suffix(".csv")
    json_path = output_base.with_suffix(".json")
    ensure_parent(csv_path)
    ensure_parent(json_path)

    with csv_path.open("w", encoding="utf-8", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(columns)
        writer.writerows(rows)

    payload = [dict(zip(columns, row)) for row in rows]
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )


def export_all(
    sql_dir: str | Path = DEFAULT_SQL_DIR,
    reports_dir: str | Path = DEFAULT_REPORTS_DIR,
    dsn: str = DEFAULT_DSN,
    analysis_summary_path: str | Path | None = None,
) -> None:
    sql_dir = Path(sql_dir)
    reports_dir = Path(reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    sql_files = sorted(sql_dir.glob("*.sql"))
    if not sql_files:
        raise FileNotFoundError(f"No SQL files found in {sql_dir}")

    with connect(dsn) as conn:
        summary_lines = ["# Chicago Crimes 分析结论", ""]
        for sql_file in sql_files:
            columns, rows = run_sql_file(conn, sql_file)
            output_base = reports_dir / slugify_filename(sql_file.stem)
            export_result(columns, rows, output_base)
            summary_lines.append(f"## {sql_file.stem}")
            summary_lines.append("")
            summary_lines.append(f"- 结果行数：{len(rows)}")
            if columns and rows:
                preview = ", ".join(
                    f"{col}={rows[0][idx]}" for idx, col in enumerate(columns[:4])
                )
                summary_lines.append(f"- 首行样例：{preview}")
            summary_lines.append("")
        conn.commit()

    summary_path = Path(analysis_summary_path or get_settings().analysis_summary_path)
    ensure_parent(summary_path)
    summary_path.write_text("\n".join(summary_lines), encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run analysis SQL files and export CSV/JSON results"
    )
    parser.add_argument(
        "--sql-dir",
        default=str(DEFAULT_SQL_DIR),
        help="Directory containing .sql files",
    )
    parser.add_argument(
        "--reports-dir",
        default=str(DEFAULT_REPORTS_DIR),
        help="Directory for exported results",
    )
    parser.add_argument(
        "--analysis-summary",
        default=str(DEFAULT_ANALYSIS_SUMMARY),
        help="Path for the generated markdown summary",
    )
    parser.add_argument("--dsn", default=DEFAULT_DSN, help="PostgreSQL DSN")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    export_all(args.sql_dir, args.reports_dir, args.dsn, args.analysis_summary)


if __name__ == "__main__":
    main()
