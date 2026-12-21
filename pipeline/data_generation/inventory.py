import random
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

from products import get_store
from sales import calculate_totals

TIMEZONE = ZoneInfo("Europe/Stockholm")
LEAD_TIME_DAYS = (2, 5)  # an order arrives 2-5 days after it is placed (random per order)
ORDER_TIME = time(19, 30)  # orders are placed after closing
DELIVERY_TIME = time(5, 30)
SNAPSHOT_TIME = time(6, 0)
RESERVATION_SHARE = 0.2  # share of products with a customer reservation on a given day

# Supplier stops: product_id -> first day the supplier no longer delivers.
# Orders already placed stay "on order" and never arrive, so the product sells out.
SUPPLY_STOPS = {
    "PRD-10001": date(2026, 12, 1),  # Brandstation
    "PRD-10014": date(2026, 12, 5),  # Barbie Docka
}


def to_timestamp(day: date, at: time) -> str:
    """Return an ISO timestamp in Stockholm time, e.g. 2025-03-14T06:00:00+01:00."""
    return datetime.combine(day, at, tzinfo=TIMEZONE).isoformat()


def stock_status(on_hand: int, reorder_point: int) -> str:
    """Classify the stock level of one product."""
    if on_hand <= 0:
        return "out_of_stock"
    if on_hand <= reorder_point:
        return "low_stock"
    return "in_stock"


def is_supply_stopped(product_id: str, day: date) -> bool:
    """True if the supplier of this product no longer delivers on this day."""
    stop = SUPPLY_STOPS.get(product_id)
    return stop is not None and day >= stop


def group_by_day(transactions: list[dict]) -> dict[date, list[dict]]:
    """Group transactions per date, sorted by time within each day."""
    per_day = defaultdict(list)
    for transaction in transactions:
        day = datetime.fromisoformat(transaction["transaction_timestamp"]).date()
        per_day[day].append(transaction)
    for day_transactions in per_day.values():
        day_transactions.sort(key=lambda t: t["transaction_timestamp"])
    return per_day


def resize_line(item: dict, quantity: int) -> dict:
    """Return a copy of a receipt line with a new quantity."""
    if quantity == item["quantity"]:
        return dict(item)
    discount = round(item["discount_amount"] * quantity / item["quantity"], 2) + 0.0  # avoid -0.0
    return {
        **item,
        "quantity": quantity,
        "discount_amount": discount,
        "line_total": round(item["unit_price"] * quantity - discount, 2),
    }


def apply_transaction(transaction: dict, state: dict) -> dict | None:
    """Apply one receipt to the stock.

    A sale only takes what is in stock: if 3 are wanted and 1 is left, 1 is sold.
    Returns (negative quantity) always go back into stock.
    Returns a copy of the receipt with the lines that went through, or None if no line is left.
    The input receipt is never changed.
    """
    is_sale = transaction["transaction_type"] == "sale"
    kept_items = []
    for item in transaction["items"]:
        product_state = state[item["product_id"]]
        quantity = item["quantity"]
        if is_sale:
            quantity = min(quantity, product_state["on_hand"])
            if quantity <= 0:
                continue
            product_state["last_sold_at"] = transaction["transaction_timestamp"]
        product_state["on_hand"] -= quantity  # a return has negative quantity and adds stock
        kept_items.append(resize_line(item, quantity))

    if not kept_items:
        return None
    for number, item in enumerate(kept_items, start=1):
        item["line_number"] = number
    return {**transaction, "items": kept_items, **calculate_totals(kept_items)}


def build_snapshot(day: date, state: dict, products: list[dict], rng: random.Random) -> dict:
    """Build the inventory snapshot for one morning."""
    store = get_store()
    items = []
    for product in products:
        product_state = state[product["product_id"]]
        on_hand = product_state["on_hand"]

        reserved = 0
        if on_hand > 0 and rng.random() < RESERVATION_SHARE:
            reserved = min(rng.randint(1, 2), on_hand)

        items.append(
            {
                "product_id": product["product_id"],
                "quantity_on_hand": on_hand,
                "quantity_reserved": reserved,
                "quantity_available": on_hand - reserved,
                "quantity_on_order": sum(order["quantity"] for order in product_state["on_order"]),
                "reorder_point": product["reorder_point"],
                "reorder_quantity": product["reorder_quantity"],
                "stock_status": stock_status(on_hand, product["reorder_point"]),
                "location": product["location"],
                "unit_cost": float(product["unit_cost"]),
                "unit_price": float(product["price_sek"]),
                "last_ordered_at": product_state["last_ordered_at"],
                "last_restocked_at": product_state["last_restocked_at"],
                "last_sold_at": product_state["last_sold_at"],
            }
        )

    return {
        "snapshot_id": f"SNAP-{day:%Y-%m-%d}-{store['store_id']}",
        "snapshot_timestamp": to_timestamp(day, SNAPSHOT_TIME),
        "store": store,
        "items": items,
    }


def simulate_inventory(
    products: pd.DataFrame,
    transactions: list[dict],
    start_year: int,
    end_year: int | None = None,
) -> tuple[list[dict], list[dict]]:
    """Simulate the stock day by day and only sell what is in stock.

    Returns (snapshots, kept_transactions):
    - one inventory snapshot per morning, from 1 January start_year to 31 December end_year
    - the receipts that went through, with lines removed or reduced when stock ran out

    Stock carries over from one year to the next. The input transactions are never changed.
    """
    end_year = end_year or start_year
    rng = random.Random(start_year)
    order_rng = random.Random(start_year + 1)  # own sequence, so lead times do not change the snapshots
    product_list = products.to_dict("records")
    transactions_per_day = group_by_day(transactions)

    state = {
        p["product_id"]: {
            "on_hand": int(p["start_stock"]),
            "on_order": [],  # list of {"ordered_at", "arrival", "quantity"}
            "last_ordered_at": None,
            "last_restocked_at": None,
            "last_sold_at": None,
        }
        for p in product_list
    }

    snapshots = []
    kept_transactions = []
    day = date(start_year, 1, 1)
    while day.year <= end_year:
        # 1. Deliver orders that have arrived, unless the supplier has stopped delivering
        for product_id, product_state in state.items():
            if is_supply_stopped(product_id, day):
                continue
            arriving = [order for order in product_state["on_order"] if order["arrival"] <= day]
            if arriving:
                product_state["on_hand"] += sum(order["quantity"] for order in arriving)
                product_state["on_order"] = [order for order in product_state["on_order"] if order["arrival"] > day]
                product_state["last_restocked_at"] = to_timestamp(day, DELIVERY_TIME)

        # 2. Morning snapshot, before today's sales
        snapshots.append(build_snapshot(day, state, product_list, rng))

        # 3. Apply today's receipts in time order, only selling what is in stock
        for transaction in transactions_per_day.get(day, []):
            kept = apply_transaction(transaction, state)
            if kept is not None:
                kept_transactions.append(kept)

        # 4. Place orders for products that are running low
        for product in product_list:
            product_state = state[product["product_id"]]
            on_order = sum(order["quantity"] for order in product_state["on_order"])
            if product_state["on_hand"] + on_order <= product["reorder_point"]:
                ordered_at = to_timestamp(day, ORDER_TIME)
                product_state["on_order"].append(
                    {
                        "ordered_at": ordered_at,
                        "arrival": day + timedelta(days=order_rng.randint(*LEAD_TIME_DAYS)),
                        "quantity": int(product["reorder_quantity"]),
                    }
                )
                product_state["last_ordered_at"] = ordered_at

        day += timedelta(days=1)

    return snapshots, kept_transactions
