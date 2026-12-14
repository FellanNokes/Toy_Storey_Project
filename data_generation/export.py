import json
from collections import Counter
from pathlib import Path

import pandas as pd

from dirty import INVENTORY_DIRT, INVENTORY_DIRT_LEVEL, SALES_DIRT, SALES_DIRT_LEVEL, dirty_data_enabled, make_dirty
from inventory import simulate_inventory
from sales import generate_month
from storage import DATA_DIR, save_jsonl


def export_years(products: pd.DataFrame, start_year: int, end_year: int, folder: Path = DATA_DIR / "sales") -> None:
    """Create one JSON Lines file per month for sales and inventory, from start_year to end_year.

    The files get a dirty copy of the data. Inventory is simulated from the clean sales,
    with stock carried over between years.
    A summary of what was made dirty is saved to data/dirty_report.json (gitignored).
    """
    months = [(year, month) for year in range(start_year, end_year + 1) for month in range(1, 13)]
    dirty = dirty_data_enabled()
    sales_level = SALES_DIRT_LEVEL if dirty else 0
    inventory_level = INVENTORY_DIRT_LEVEL if dirty else 0
    print(f"Dirty data: {'on' if dirty else 'off'}")
    sales_report = Counter()
    inventory_report = Counter()

    all_transactions = []
    for year, month in months:
        transactions = generate_month(products, year, month)
        all_transactions.extend(transactions)

        dirty_records, report = make_dirty(transactions, SALES_DIRT, sales_level, seed=year * 100 + month)
        sales_report.update(report)
        save_jsonl(dirty_records, f"sales_{year}_{month:02d}.jsonl", folder)

    snapshots = simulate_inventory(products, all_transactions, start_year, end_year)
    for year, month in months:
        prefix = f"{year}-{month:02d}"
        month_snapshots = [s for s in snapshots if s["snapshot_timestamp"].startswith(prefix)]

        dirty_records, report = make_dirty(month_snapshots, INVENTORY_DIRT, inventory_level, seed=year * 100 + month + 50)
        inventory_report.update(report)
        save_jsonl(dirty_records, f"inventory_{year}_{month:02d}.jsonl", DATA_DIR / "inventory")

    report = {"sales": dict(sales_report), "inventory": dict(inventory_report)}
    (DATA_DIR / "dirty_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")