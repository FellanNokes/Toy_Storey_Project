import json
from pathlib import Path

import dlt
import pandas as pd

PIPELINE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PIPELINE_DIR / "data"
SALES_DIR = DATA_DIR / "sales"
PRODUCTS_FILE = DATA_DIR / "products.csv"
INVENTORY_DIR = DATA_DIR / "inventory"


@dlt.resource(
    name="sales",
    write_disposition="merge",
    primary_key="transaction_id",
    # Keep the raw text: some source timestamps have no time zone offset,
    # and dlt would silently read those as UTC. dbt parses them instead.
    columns={"transaction_timestamp": {"data_type": "text"}},
)
def sales():
    for file in sorted(SALES_DIR.glob("sales_*.jsonl")):
        with open(file, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)


@dlt.resource(name="inventory", write_disposition="merge", primary_key="snapshot_id")
def inventory():
    """Yield one inventory snapshot per line from all monthly JSONL files."""
    for file in sorted(INVENTORY_DIR.glob("inventory_*.jsonl")):
        with open(file, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)


@dlt.resource(name="products", write_disposition="replace")
def products():
    yield pd.read_csv(PRODUCTS_FILE).to_dict("records")


def main():
    pipeline = dlt.pipeline(
        pipeline_name="toystore",
        destination="snowflake",  # for duckdb change snowflake -> raw
        dataset_name="staging",
    )
    # Full reload on every run: the generator recreates all data each time,
    # and merge would otherwise keep rows from earlier runs (e.g. dirty data
    # or runs from another environment)
    load_info = pipeline.run([products(), sales(), inventory()], refresh="drop_resources")
    print(load_info)


if __name__ == "__main__":
    main()
