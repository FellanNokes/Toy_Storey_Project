import copy
from collections import defaultdict
from datetime import date
from itertools import pairwise

import pytest

from inventory import SUPPLY_STOPS, simulate_inventory
from products import get_products
from sales import generate_month

YEAR = 2026


@pytest.fixture(scope="module")
def generated() -> list[dict]:
    """One year of receipts, before the stock is applied."""
    products = get_products()
    return [t for month in range(1, 13) for t in generate_month(products, YEAR, month)]


@pytest.fixture(scope="module")
def simulated(generated) -> tuple[list[dict], list[dict]]:
    return simulate_inventory(get_products(), generated, YEAR)


def test_stock_never_negative(simulated):
    snapshots, _ = simulated
    for snapshot in snapshots:
        for item in snapshot["items"]:
            assert item["quantity_on_hand"] >= 0, (snapshot["snapshot_id"], item["product_id"])
            assert item["quantity_available"] >= 0, (snapshot["snapshot_id"], item["product_id"])


def test_no_more_sold_than_in_stock(simulated):
    """Per day and product: sold <= morning stock + returned that day."""
    snapshots, transactions = simulated
    morning = {
        (s["snapshot_timestamp"][:10], i["product_id"]): i["quantity_on_hand"] for s in snapshots for i in s["items"]
    }
    sold = defaultdict(int)
    returned = defaultdict(int)
    for t in transactions:
        for item in t["items"]:
            key = (t["transaction_timestamp"][:10], item["product_id"])
            if t["transaction_type"] == "sale":
                sold[key] += item["quantity"]
            else:
                returned[key] -= item["quantity"]
    for key, quantity in sold.items():
        assert quantity <= morning[key] + returned[key], key


def test_kept_receipts_are_consistent(simulated):
    _, transactions = simulated
    for t in transactions:
        assert t["items"], t["transaction_id"]
        assert [i["line_number"] for i in t["items"]] == list(range(1, len(t["items"]) + 1))
        line_sum = sum(i["line_total"] for i in t["items"])
        assert t["total_amount"] == pytest.approx(line_sum, abs=0.01), t["transaction_id"]


def test_some_lines_are_removed_when_out_of_stock(generated, simulated):
    _, transactions = simulated
    lines_before = sum(len(t["items"]) for t in generated)
    lines_after = sum(len(t["items"]) for t in transactions)
    assert lines_after < lines_before


def test_input_is_not_changed(generated):
    before = copy.deepcopy(generated[:500])
    simulate_inventory(get_products(), generated[:500], YEAR)
    assert generated[:500] == before


@pytest.mark.parametrize("product_id", SUPPLY_STOPS)
def test_supply_stop(product_id, simulated):
    snapshots, _ = simulated
    stop = SUPPLY_STOPS[product_id]
    for snapshot in snapshots:
        day = date.fromisoformat(snapshot["snapshot_timestamp"][:10])
        item = next(i for i in snapshot["items"] if i["product_id"] == product_id)
        if day >= stop and item["last_restocked_at"]:
            restocked = date.fromisoformat(item["last_restocked_at"][:10])
            assert restocked < stop, (snapshot["snapshot_id"], product_id)

    last = next(i for i in snapshots[-1]["items"] if i["product_id"] == product_id)
    assert last["stock_status"] == "out_of_stock"
    assert last["quantity_on_order"] > 0


def test_order_placed_2_to_5_days_before_restock(simulated):
    """When a product is restocked, the order it came from was placed 2-5 days earlier."""
    snapshots, _ = simulated
    for before, after in pairwise(snapshots):
        previous = {i["product_id"]: i for i in before["items"]}
        for item in after["items"]:
            restocked = item["last_restocked_at"]
            if restocked is None or restocked == previous[item["product_id"]]["last_restocked_at"]:
                continue
            ordered = previous[item["product_id"]]["last_ordered_at"]
            days = (date.fromisoformat(restocked[:10]) - date.fromisoformat(ordered[:10])).days
            assert 2 <= days <= 5, (after["snapshot_id"], item["product_id"], ordered, restocked)


def test_last_ordered_at_is_set_when_something_is_on_order(simulated):
    snapshots, _ = simulated
    for snapshot in snapshots:
        for item in snapshot["items"]:
            if item["quantity_on_order"] > 0:
                assert item["last_ordered_at"] is not None, (snapshot["snapshot_id"], item["product_id"])
