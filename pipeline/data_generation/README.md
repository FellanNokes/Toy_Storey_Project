# Data generation

Generates fake sales and inventory data for the Toy Storey store. The generator acts as the store's register and inventory system and writes JSON Lines files that dlt loads into the warehouse.

## Run

From `pipeline/data_generation/`:

```bash
uv run create_data.py
uv run pytest -v
```

Output in `pipeline/data/`:

| File | Content |
|---|---|
| `products.csv` | Product catalogue |
| `sales/sales_YYYY_MM.jsonl` | One receipt per line, one file per month |
| `inventory/inventory_YYYY_MM.jsonl` | One inventory snapshot per day, one file per month |
| `dirty_report.json` | Summary of the dirty data step (gitignored) |

The same seed is used every time, so the output is identical on every run.

## Files

| File | Purpose |
|---|---|
| `create_data.py` | Entry point: imports and function calls only |
| `products.py` | Store details and product catalogue |
| `sales.py` | Generates receipts, with all sales patterns as constants at the top |
| `inventory.py` | Simulates stock day by day, only sells what is in stock, and creates daily snapshots |
| `dirty.py` | Makes a copy of the data dirty before it is saved |
| `export.py` | Generates all receipts, runs the stock simulation, applies the dirty step and saves the files |
| `storage.py` | Saves CSV and JSON Lines |

## Configuration

All settings are constants at the top of each file.

| What | File | Constant |
|---|---|---|
| Time period | `create_data.py` | `START_YEAR`, `END_YEAR` |
| Growth per year | `sales.py` | `YEARLY_FACTORS` |
| Busier and quieter months | `sales.py` | `MONTHLY_FACTORS` |
| Christmas | `sales.py` | `DECEMBER_START`, `DECEMBER_PEAK` |
| Black Friday and Black Week | `sales.py` | `BLACK_FRIDAY_FACTOR`, `BLACK_WEEK_FACTOR` |
| Easter and start of summer holiday | `sales.py` | `EASTER_*`, `SUMMER_BREAK_*` |
| Payday | `sales.py` | `PAYDAY`, `PAYDAY_DAYS`, `PAYDAY_FACTOR` |
| Weekdays and weekends | `sales.py` | `WEEKDAY_TRANSACTIONS`, `WEEKEND_TRANSACTIONS` |
| Days the store is closed | `sales.py` | `CLOSED_HOLIDAYS` |
| Seasonality per category | `sales.py` | `SEASONAL_FACTORS` |
| How popular each product is | `products.py` | `popularity_weight` |
| Stock levels and reordering | `products.py` | `start_stock`, `reorder_point`, `reorder_quantity` |
| Delivery time for orders (min, max days) | `inventory.py` | `LEAD_TIME_DAYS` |
| Suppliers that stop delivering | `inventory.py` | `SUPPLY_STOPS` |
| Amount of dirty data | `dirty.py` | `SALES_DIRT_LEVEL`, `INVENTORY_DIRT_LEVEL` (0 turns it off) |

### How the number of receipts per day is calculated

```
receipts = random number in the weekday or weekend range
         × yearly factor × monthly factor
         × Black Friday / Christmas / Easter / summer holiday / payday factors (when they apply)
```

Products on each receipt are picked by `popularity_weight`, adjusted by the category's seasonal factor for that month.

### Holidays

Holidays are read from `dbt_core/seeds/swedish_holidays_2022_2026.csv`, the same file `dim_date` uses, so the generator and the warehouse always agree. To extend the time period, add the new years to that file. Names in `CLOSED_HOLIDAYS` must match the `holiday_name` column exactly.

### Inventory

The generator first creates the receipts customers *want*, then `simulate_inventory` goes through them day by day in time order and only sells what is in stock:

- If a customer wants 3 and 1 is left, 1 is sold. If nothing is left, the line is removed.
- A receipt with no lines left is removed, so transaction ids can have gaps (like voided receipts).
- Totals and line numbers are recalculated with `calculate_totals` in `sales.py`.
- Returns always go back into stock.

Only the receipts that went through are saved, so sales and inventory always agree. Stock never goes below 0. All of this happens on the clean data, before the dirty step.

Stock carries over between years. When stock plus stock on order falls to `reorder_point`, an order of `reorder_quantity` is placed after closing (`ORDER_TIME`) and arrives early in the morning (`DELIVERY_TIME`) 2–5 days later (`LEAD_TIME_DAYS`, random per order).

Each snapshot has three timestamps per product:

| Field | Meaning |
|---|---|
| `last_ordered_at` | When the latest order was placed. Later than `last_restocked_at` while an order is on its way |
| `last_restocked_at` | When the latest delivery arrived |
| `last_sold_at` | When the product was last sold |

`SUPPLY_STOPS` lists products whose supplier stops delivering from a date. Orders already placed stay in `quantity_on_order` and never arrive, so the product sells out and stays out of stock.

If you increase sales (higher factors or weights), more products will sell out. Raise the stock levels in `products.py` if it gets too many.

## After changing a setting

1. `uv run pytest -v`
2. `uv run create_data.py`
3. Check the result in the EDA notebooks (sales per product, per day and per month, minimum stock)
4. Run the full pipeline from the project root: `uv run python pipeline/run_pipeline.py`
