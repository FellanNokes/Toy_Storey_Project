"""Make a copy of the generated data dirty, like data from a real source system.

How it works:
- Each kind of dirt is a small function: (record, rng) -> list of records.
  It gets a copy of one record, changes it and returns it in a list
  (a list, so a function can also return two records, e.g. a duplicate).
- SALES_DIRT and INVENTORY_DIRT register which functions to use and how
  often each one is picked relative to the others (weight).
- make_dirty() picks LEVEL share of the records and applies one dirt
  function to each of them. Same seed gives the same dirty data.

To tweak: change the levels, change the weights (0 turns a kind off),
or add a new function and register it.
"""

import copy
import os
import random
from collections import Counter
from collections.abc import Callable
from datetime import datetime

DirtFunction = Callable[[dict, random.Random], list[dict]]

# Turn the whole dirty step off with the environment variable DIRTY_DATA=off
# (or run the pipeline with: uv run python pipeline/run_pipeline.py --clean)
DIRTY_DATA_ENV = "DIRTY_DATA"

# Share of records that get dirty (0 turns it off)
SALES_DIRT_LEVEL = 0.03
INVENTORY_DIRT_LEVEL = 0.02

# Added to the seed so the dirt does not follow the same random sequence as the generator
DIRT_SEED_OFFSET = 7_000

UNKNOWN_PRODUCT_ID = "PRD-99999"


# ---------- Helpers ----------

def random_item(record: dict, rng: random.Random) -> dict | None:
    """Return a random line in the record's items, or None if it has none."""
    items = record.get("items") or []
    return rng.choice(items) if items else None


def messy_product_id(product_id: str, rng: random.Random) -> str:
    """Return the same product id written in another way."""
    variants = [
        product_id.lower(),
        f" {product_id} ",
        product_id.replace("-", ""),
        product_id.replace("-", "_"),
    ]
    return rng.choice(variants)


def price_as_text(value: float, rng: random.Random) -> str:
    """Return a price as text in a format a person might type."""
    formats = [
        lambda v: f"{v:.2f}".replace(".", ","),   # 349,00
        lambda v: f"{v:.2f} kr",                  # 349.00 kr
        lambda v: f"{v:.0f}:-",                   # 349:-
        lambda v: f"SEK {v:.2f}",                 # SEK 349.00
    ]
    return rng.choice(formats)(value)


# ---------- Sales dirt ----------

def timestamp_format(record: dict, rng: random.Random) -> list[dict]:
    ts = datetime.fromisoformat(record["transaction_timestamp"])
    formats = ["%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "%Y%m%dT%H%M%S", "%Y-%m-%dT%H:%M:%S"]
    record["transaction_timestamp"] = ts.strftime(rng.choice(formats))
    return [record]


def payment_method_variant(record: dict, rng: random.Random) -> list[dict]:
    variants = {
        "card": ["Card", "CARD", "kort", "Kort", "credit card"],
        "swish": ["Swish", "SWISH", "swish "],
        "cash": ["Cash", "kontant", "KONTANT"],
    }
    method = record.get("payment_method")
    if method in variants:
        record["payment_method"] = rng.choice(variants[method])
    return [record]


def unit_price_as_text(record: dict, rng: random.Random) -> list[dict]:
    item = random_item(record, rng)
    if item is not None:
        item["unit_price"] = price_as_text(item["unit_price"], rng)
    return [record]


def sales_product_id_format(record: dict, rng: random.Random) -> list[dict]:
    item = random_item(record, rng)
    if item is not None:
        item["product_id"] = messy_product_id(item["product_id"], rng)
    return [record]


def unknown_product(record: dict, rng: random.Random) -> list[dict]:
    item = random_item(record, rng)
    if item is not None:
        item["product_id"] = UNKNOWN_PRODUCT_ID
    return [record]


def currency_variant(record: dict, rng: random.Random) -> list[dict]:
    record["currency"] = rng.choice(["sek", "kr", "SEK ", "Kr"])
    return [record]


def total_mismatch(record: dict, rng: random.Random) -> list[dict]:
    record["total_amount"] = round(record["total_amount"] + rng.choice([-50, -10, -1, 1, 10, 50]), 2)
    return [record]


def missing_value(record: dict, rng: random.Random) -> list[dict]:
    field = rng.choice(["payment_method", "employee_id", "register_id", "currency"])
    record[field] = None
    return [record]


def duplicate_receipt(record: dict, rng: random.Random) -> list[dict]:
    return [record, copy.deepcopy(record)]


# name -> (function, weight). Weight is relative: 2 is picked twice as often as 1.
SALES_DIRT: dict[str, tuple[DirtFunction, float]] = {
    "timestamp_format": (timestamp_format, 2),
    "payment_method_variant": (payment_method_variant, 3),
    "unit_price_as_text": (unit_price_as_text, 2),
    "product_id_format": (sales_product_id_format, 2),
    "unknown_product": (unknown_product, 1),
    "currency_variant": (currency_variant, 2),
    "total_mismatch": (total_mismatch, 1),
    "missing_value": (missing_value, 2),
    # Off: dlt merges on transaction_id, so a duplicate never reaches raw.
    # Turn on only if the pipeline loads sales with append.
    "duplicate_receipt": (duplicate_receipt, 0),
}


# ---------- Inventory dirt ----------

def inventory_product_id_format(record: dict, rng: random.Random) -> list[dict]:
    item = random_item(record, rng)
    if item is not None:
        item["product_id"] = messy_product_id(item["product_id"], rng)
    return [record]


def stock_status_variant(record: dict, rng: random.Random) -> list[dict]:
    item = random_item(record, rng)
    if item is not None:
        status = item["stock_status"]
        item["stock_status"] = rng.choice([
            status.upper(),
            status.replace("_", " ").title(),
            status.replace("_", "-"),
        ])
    return [record]


def quantity_as_text(record: dict, rng: random.Random) -> list[dict]:
    item = random_item(record, rng)
    if item is not None:
        field = rng.choice(["quantity_on_hand", "quantity_available"])
        item[field] = rng.choice([f"{item[field]} st", f" {item[field]}", str(item[field])])
    return [record]


def missing_quantity(record: dict, rng: random.Random) -> list[dict]:
    item = random_item(record, rng)
    if item is not None:
        item[rng.choice(["quantity_reserved", "quantity_on_order"])] = None
    return [record]


INVENTORY_DIRT: dict[str, tuple[DirtFunction, float]] = {
    "product_id_format": (inventory_product_id_format, 2),
    "stock_status_variant": (stock_status_variant, 2),
    "quantity_as_text": (quantity_as_text, 1),
    "missing_quantity": (missing_quantity, 1),
}


# ---------- Main function ----------

def dirty_data_enabled() -> bool:
    """False when DIRTY_DATA is set to off, false or 0."""
    return os.getenv(DIRTY_DATA_ENV, "on").strip().lower() not in {"off", "false", "0", "no"}


def make_dirty(
    records: list[dict],
    dirt: dict[str, tuple[DirtFunction, float]],
    level: float,
    seed: int,
) -> tuple[list[dict], Counter]:
    """Return a dirty copy of the records and a count of what was made dirty.

    The input records are never changed.
    """
    active = {name: (func, weight) for name, (func, weight) in dirt.items() if weight > 0}
    if level <= 0 or not active:
        return list(records), Counter()

    rng = random.Random(seed + DIRT_SEED_OFFSET)
    names = list(active)
    weights = [active[name][1] for name in names]

    dirty_records = []
    report = Counter()
    for record in records:
        if rng.random() < level:
            name = rng.choices(names, weights=weights)[0]
            func = active[name][0]
            dirty_records.extend(func(copy.deepcopy(record), rng))
            report[name] += 1
        else:
            dirty_records.append(record)
    return dirty_records, report