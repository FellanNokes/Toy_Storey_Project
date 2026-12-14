import json
from collections import Counter
from pathlib import Path

import pandas as pd

from dirty import INVENTORY_DIRT, INVENTORY_DIRT_LEVEL, SALES_DIRT, SALES_DIRT_LEVEL, make_dirty
from inventory import simulate_inventory
from sales import generate_month
from storage import DATA_DIR, save_jsonl


def export_year(products: pd.DataFrame, year: int, folder: Path = DATA_DIR / "sales") -> None:
    """Create one JSON Lines file per month for sales, plus daily inventory snapshots.

    The files get a dirty copy of the data. Inventory is simulated from the clean sales.
    A summary of what was made dirty is saved to data/dirty_report.json (gitignored).
    """
    sales_report = Counter()
    inventory_report = Counter()

    all_transactions = []
    for month in range(1, 13):
        transactions = generate_month(products, year, month)
        all_transactions.extend(transactions)

        dirty, report = make_dirty(transactions, SALES_DIRT, SALES_DIRT_LEVEL, seed=year * 100 + month)
        sales_report.update(report)
        save_jsonl(dirty, f"sales_{year}_{month:02d}.jsonl", folder)

    snapshots = simulate_inventory(products, all_transactions, year)
    for month in range(1, 13):
        month_snapshots = [s for s in snapshots if s["snapshot_timestamp"][5:7] == f"{month:02d}"]

        dirty, report = make_dirty(month_snapshots, INVENTORY_DIRT, INVENTORY_DIRT_LEVEL, seed=year * 100 + month + 50)
        inventory_report.update(report)
        save_jsonl(dirty, f"inventory_{year}_{month:02d}.jsonl", DATA_DIR / "inventory")

    report = {"sales": dict(sales_report), "inventory": dict(inventory_report)}
    (DATA_DIR / "dirty_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")