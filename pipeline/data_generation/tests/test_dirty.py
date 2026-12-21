import copy

import pytest

from dirty import INVENTORY_DIRT, SALES_DIRT, make_dirty
from inventory import simulate_inventory
from products import get_products
from sales import generate_month

YEAR = 2025
MONTH = 3
SEED = YEAR * 100 + MONTH


@pytest.fixture(scope="module")
def transactions() -> list[dict]:
    return generate_month(get_products(), YEAR, MONTH)


@pytest.fixture(scope="module")
def snapshots(transactions) -> list[dict]:
    snapshots, _ = simulate_inventory(get_products(), transactions, YEAR)
    return snapshots[:31]


@pytest.mark.parametrize("dirt", [SALES_DIRT, INVENTORY_DIRT])
def test_same_seed_gives_same_dirty_data(dirt, transactions, snapshots):
    records = transactions if dirt is SALES_DIRT else snapshots
    first, _ = make_dirty(records, dirt, level=0.1, seed=SEED)
    second, _ = make_dirty(records, dirt, level=0.1, seed=SEED)
    assert first == second


def test_level_zero_changes_nothing(transactions):
    dirty, report = make_dirty(transactions, SALES_DIRT, level=0, seed=SEED)
    assert dirty == transactions
    assert not report


def test_input_is_not_changed(transactions):
    before = copy.deepcopy(transactions)
    make_dirty(transactions, SALES_DIRT, level=0.5, seed=SEED)
    assert transactions == before
