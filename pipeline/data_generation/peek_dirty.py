"""Private check: show what make_dirty changed. Do not commit.

Run from pipeline/data_generation/:  uv run peek_dirty.py
"""

from dirty import INVENTORY_DIRT, INVENTORY_DIRT_LEVEL, SALES_DIRT, SALES_DIRT_LEVEL, make_dirty
from inventory import simulate_inventory
from products import get_products
from sales import generate_month

YEAR = 2025
MONTH = 3
EXAMPLES = 15


def differences(clean, dirty, path=""):
    """Yield (path, clean value, dirty value) for every field that differs."""
    if isinstance(clean, dict) and isinstance(dirty, dict):
        for key in clean.keys() | dirty.keys():
            yield from differences(clean.get(key), dirty.get(key), f"{path}.{key}" if path else key)
    elif isinstance(clean, list) and isinstance(dirty, list) and len(clean) == len(dirty):
        for i, (c, d) in enumerate(zip(clean, dirty, strict=True)):
            yield from differences(c, d, f"{path}[{i}]")
    elif clean != dirty:
        yield path, clean, dirty


def show(title, clean_records, dirty_records, report, id_field):
    print(f"\n=== {title} ===")
    print("Report:", dict(report))
    if len(clean_records) != len(dirty_records):
        print(f"Row count changed: {len(clean_records)} -> {len(dirty_records)} (duplicates)")
        return

    shown = 0
    for clean, dirty in zip(clean_records, dirty_records, strict=True):
        diffs = list(differences(clean, dirty))
        if diffs and shown < EXAMPLES:
            for path, before, after in diffs:
                print(f"{clean[id_field]}  {path}: {before!r} -> {after!r}")
            shown += 1


if __name__ == "__main__":
    products = get_products()
    seed = YEAR * 100 + MONTH

    transactions = generate_month(products, YEAR, MONTH)
    dirty_sales, sales_report = make_dirty(transactions, SALES_DIRT, SALES_DIRT_LEVEL, seed=seed)
    show("Sales", transactions, dirty_sales, sales_report, "transaction_id")

    snapshots, _ = simulate_inventory(products, transactions, YEAR)
    dirty_inventory, inventory_report = make_dirty(snapshots, INVENTORY_DIRT, INVENTORY_DIRT_LEVEL, seed=seed + 50)
    show("Inventory", snapshots, dirty_inventory, inventory_report, "snapshot_id")
