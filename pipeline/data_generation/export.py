import json
from collections import Counter
from pathlib import Path

import pandas as pd

from dirty import INVENTORY_DIRT, INVENTORY_DIRT_LEVEL, SALES_DIRT, SALES_DIRT_LEVEL, dirty_data_enabled, make_dirty
from inventory import simulate_inventory
from sales import generate_month
from storage import DATA_DIR, save_jsonl


def in_month(timestamp: str, year: int, month: int) -> bool:
    """True if an ISO timestamp is in the given month."""
    return timestamp.startswith(f"{year}-{month:02d}")


def export_years(products: pd.DataFrame, start_year: int, end_year: int, folder: Path = DATA_DIR / "sales") -> None:
    """Create one JSON Lines file per month for sales and inventory, from start_year to end_year.

    Order of the steps:
    1. Generate all receipts (what customers want to buy)
    2. Simulate the stock, which removes or reduces lines when a product is out of stock
    3. Make a dirty copy of the kept receipts and the snapshots, and save them per month

    A summary of what was made dirty is saved to data/dirty_report.json (gitignored).
    """
    months = [(year, month) for year in range(start_year, end_year + 1) for month in range(1, 13)]
    dirty = dirty_data_enabled()
    sales_level = SALES_DIRT_LEVEL if dirty else 0
    inventory_level = INVENTORY_DIRT_LEVEL if dirty else 0
    print(f"Dirty data: {'on' if dirty else 'off'}")

    all_transactions = []
    for year, month in months:
        all_transactions.extend(generate_month(products, year, month))

    snapshots, transactions = simulate_inventory(products, all_transactions, start_year, end_year)

    sales_report = Counter()
    inventory_report = Counter()
    for year, month in months:
        seed = year * 100 + month

        month_sales = [t for t in transactions if in_month(t["transaction_timestamp"], year, month)]
        dirty_sales, report = make_dirty(month_sales, SALES_DIRT, sales_level, seed=seed)
        sales_report.update(report)
        save_jsonl(dirty_sales, f"sales_{year}_{month:02d}.jsonl", folder)

        month_snapshots = [s for s in snapshots if in_month(s["snapshot_timestamp"], year, month)]
        dirty_snapshots, report = make_dirty(month_snapshots, INVENTORY_DIRT, inventory_level, seed=seed + 50)
        inventory_report.update(report)
        save_jsonl(dirty_snapshots, f"inventory_{year}_{month:02d}.jsonl", DATA_DIR / "inventory")

    report = {"sales": dict(sales_report), "inventory": dict(inventory_report)}
    (DATA_DIR / "dirty_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
