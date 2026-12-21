"""Save key numbers from the warehouse and compare a clean run with a dirty run.

Usage (from the repo root):
    uv run python pipeline/run_pipeline.py --clean
    uv run python pipeline/cleaning_metrics.py save clean
    uv run python pipeline/run_pipeline.py
    uv run python pipeline/cleaning_metrics.py save dirty
    uv run python pipeline/cleaning_metrics.py compare
"""

import argparse
import csv
import json
import subprocess
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
DBT_DIR = PIPELINE_DIR / "dbt_core"
QUERY_FILE = DBT_DIR / "analyses" / "cleaning_metrics.sql"
OUTPUT_DIR = PIPELINE_DIR / "data"  # gitignored

# Metrics that are hashes: only equal or not equal is meaningful, not the size of the difference
FINGERPRINT_METRICS = {"receipts_per_date_fingerprint"}


def output_file(label: str) -> Path:
    return OUTPUT_DIR / f"metrics_{label}.csv"


def run_query() -> dict[str, str]:
    """Run the metrics query with dbt show and return {metric: value}."""
    result = subprocess.run(
        [
            "uv",
            "run",
            "dbt",
            "show",
            "--inline",
            QUERY_FILE.read_text(encoding="utf-8"),
            "--limit",
            "100",
            "--output",
            "json",
            "--quiet",
        ],
        cwd=DBT_DIR,
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(result.stdout[result.stdout.index("{") :])
    rows = [{key.lower(): value for key, value in row.items()} for row in data["show"]]
    return {row["metric"]: row["value"] for row in rows}


def save(label: str) -> None:
    metrics = run_query()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(output_file(label), "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["metric", "value"])
        writer.writerows(metrics.items())
    print(f"Saved {len(metrics)} metrics to {output_file(label)}")


def load(label: str) -> dict[str, float]:
    with open(output_file(label), encoding="utf-8") as f:
        return {row["metric"]: float(row["value"]) for row in csv.DictReader(f)}


def format_row(metric: str, clean_value: float, dirty_value: float) -> str:
    """One line of the comparison table."""
    diff = dirty_value - clean_value
    flag = "" if diff == 0 else "  <--"

    if metric in FINGERPRINT_METRICS:
        result = "same" if diff == 0 else "differs"
        return f"{metric:<32}{'':>16}{'':>16}{result:>14}{'':>9}{flag}"

    pct = f"{diff / clean_value * 100:.2f}%" if clean_value else "n/a"
    return f"{metric:<32}{clean_value:>16,.2f}{dirty_value:>16,.2f}{diff:>14,.2f}{pct:>9}{flag}"


def compare() -> None:
    clean, dirty = load("clean"), load("dirty")
    print(f"{'metric':<32}{'clean':>16}{'dirty':>16}{'diff':>14}{'diff %':>9}")
    for metric, clean_value in clean.items():
        print(format_row(metric, clean_value, dirty.get(metric, 0.0)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    save_parser = sub.add_parser("save", help="save the current numbers")
    save_parser.add_argument("label", choices=["clean", "dirty"])
    sub.add_parser("compare", help="compare the clean and dirty numbers")
    args = parser.parse_args()

    if args.command == "save":
        save(args.label)
    else:
        compare()
