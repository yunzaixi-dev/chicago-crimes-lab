"""Generate charts from exported analysis results."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

from .config import DEFAULT_PLOTS_DIR, DEFAULT_REPORTS_DIR


def _to_number(value: str):
    try:
        if value is None or value == "":
            return None
        if "." in value:
            return float(value)
        return int(value)
    except (TypeError, ValueError):
        return value


def plot_csv(csv_path: Path, plots_dir: Path) -> Path | None:
    with csv_path.open("r", encoding="utf-8", newline="") as fp:
        reader = csv.reader(fp)
        try:
            headers = next(reader)
        except StopIteration:
            return None
        rows = list(reader)

    if not rows:
        return None

    if len(headers) == 1 and len(rows[0]) >= 1:
        label = headers[0].replace("_", " ").title()
        value = _to_number(rows[0][0])
        if not isinstance(value, (int, float)):
            return None

        plots_dir.mkdir(parents=True, exist_ok=True)
        out_path = plots_dir / f"{csv_path.stem}.png"

        plt.figure(figsize=(8, 5))
        bars = plt.bar([label], [value], width=0.55)
        bar = bars[0]
        plt.ylabel(label)
        plt.title(csv_path.stem.replace("_", " ").title())
        plt.ticklabel_format(style="plain", axis="y")
        plt.annotate(
            f"{int(value):,}",
            xy=(bar.get_x() + bar.get_width() / 2, value),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center",
            va="bottom",
        )
        plt.tight_layout()
        plt.savefig(out_path, dpi=150)
        plt.close()
        return out_path

    if len(headers) < 2:
        return None

    labels = [row[0] for row in rows[:20]]
    values = [_to_number(row[1]) for row in rows[:20]]
    if not values or not all(
        isinstance(v, (int, float)) for v in values if v is not None
    ):
        return None

    plots_dir.mkdir(parents=True, exist_ok=True)
    out_path = plots_dir / f"{csv_path.stem}.png"

    plt.figure(figsize=(12, 6))
    if (
        "trend" in csv_path.stem
        or "hourly" in csv_path.stem
        or "yearly" in csv_path.stem
        or "monthly" in csv_path.stem
    ):
        plt.plot(labels, values, marker="o")
    elif "share" in csv_path.stem or "ratio" in csv_path.stem:
        plt.pie(values, labels=labels, autopct="%1.1f%%")
    else:
        plt.bar(labels, values)
    plt.xticks(rotation=45, ha="right")
    plt.title(csv_path.stem.replace("_", " ").title())
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    return out_path


def make_plots(
    reports_dir: str | Path = DEFAULT_REPORTS_DIR,
    plots_dir: str | Path = DEFAULT_PLOTS_DIR,
) -> list[Path]:
    reports_dir = Path(reports_dir)
    plots_dir = Path(plots_dir)
    outputs: list[Path] = []
    for csv_path in sorted(reports_dir.glob("*.csv")):
        out_path = plot_csv(csv_path, plots_dir)
        if out_path is not None:
            outputs.append(out_path)
    return outputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate plots from exported CSV results"
    )
    parser.add_argument(
        "--reports-dir",
        default=str(DEFAULT_REPORTS_DIR),
        help="Directory containing CSV reports",
    )
    parser.add_argument(
        "--plots-dir", default=str(DEFAULT_PLOTS_DIR), help="Directory for plot outputs"
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    make_plots(args.reports_dir, args.plots_dir)


if __name__ == "__main__":
    main()
