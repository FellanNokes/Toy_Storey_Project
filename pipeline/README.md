# Pipeline

Generates data for the Toy Storey store, loads it into Snowflake with dlt and builds the warehouse and marts with dbt.

```
data_generation  ──>  data/*.jsonl  ──>  ingestion (dlt)  ──>  Snowflake staging (raw)
                                                                      │
                                                     dbt_core: src ──> fct / dim ──> marts
                                                                                       │
                                                                          backend (FastAPI) ──> dashboard
```

| Folder / file | What |
|---|---|
| `data_generation/` | Fake register and inventory system, writes JSON Lines. See [data_generation/README.md](data_generation/README.md) |
| `ingestion/` | dlt pipeline that loads the JSON Lines into Snowflake |
| `dbt_core/` | dbt project: cleaning, warehouse and marts |
| `run_pipeline.py` | Runs everything in order: generate, load, `dbt deps`, `dbt build` |
| `cleaning_metrics.py` | Compares a clean and a dirty run (see [Testing the cleaning](#testing-the-cleaning)) |
| `check_data.py` | Row counts per layer |
| `Dockerfile` | Runs the pipeline in a container |
| `data/` | Generated files (gitignored) |

## Run

From the repo root:

```bash
uv run python pipeline/run_pipeline.py            # with dirty data, like a real source system
uv run python pipeline/run_pipeline.py --clean    # without dirty data
```

With Docker:

```bash
docker compose run --rm pipeline --clean
```
The container mounts `pipeline/ingestion/.dlt/secrets.toml` and `~/.dbt/profiles.yml` read-only, nothing secret is copied into the image.

### Requirements
- `uv sync --all-packages`
- `pipeline/ingestion/.dlt/secrets.toml` with the Snowflake credentials for dlt (see `secrets_example.toml`)
- `~/.dbt/profiles.yml` with a profile named `dbt_toy_storey` (see `dbt_core/profiles_examples.yaml`)

> ⚠️ Every run **replaces all raw data** in Snowflake (`refresh="drop_resources"` in dlt). The generator recreates all data
> each time, so a full reload keeps raw identical to the files. Tell the team before you run it, since everyone shares the same database.

## dbt layers

| Layer | Schema | Materialized | Purpose |
|---|---|---|---|
| sources | `staging` | (dlt tables) | Raw data exactly as loaded |
| `src` | (none) | ephemeral | Rename and clean the raw columns |
| `dim` / `fct` | `warehouse` | table | Star schema: joins, types, time zones, surrogate keys |
| `marts` | `marts` | view | One model per dashboard question. Only reads fct and dim |

The backend only reads `marts`, with a role that cannot see anything else.

In CI the schemas get a `ci_` prefix (`ci_warehouse`, `ci_marts`), so a pull request never touches the shared schemas.
See `macros/generate_schema_name.sql`.

## Cleaning

The generator can make a share of the data dirty, like a real register or inventory system would.
The `src` models clean it before it reaches the warehouse.

| Problem in the source | Where | How it is handled |
|---|---|---|
| Product ids written in different ways | `src_sales_item`, `src_inventory_item` | Normalised to `PRD-12345` |
| Product id that does not exist | `src_sales_item` | Set to `unknown`. The sale is kept (revenue is correct) but cannot be linked to a product |
| Prices and quantities as text (`349,00`, `12 st`) | `src_sales_item`, `src_inventory_item` | Parsed into numbers |
| Timestamps as text in another format | `src_sales` | Parsed as **Stockholm local time** (see below) |
| Payment method spelled in different ways | `src_sales` | Mapped to `card`, `cash`, `swish`. Missing → `unknown` |
| Currency spelled in different ways or missing | `src_sales` | Normalised to `SEK` |
| Missing employee or register | `src_sales` | Set to `unknown` |
| Stock status spelled in different ways | `src_inventory_item` | Normalised to `in_stock`, `low_stock`, `out_of_stock` |
| Missing reserved or on-order quantity | `src_inventory_item` | Calculated from the other quantities, or 0 |

Values that cannot be recovered are set to `unknown` instead of guessed, so they are easy to find and count.

### Columns that only exist with dirty data
When a value has the wrong type, dlt keeps the column and adds an extra `__v_text` column for the text values
(e.g. `quantity_on_hand__v_text`). With clean data those columns do not exist. The `optional_column` macro returns
the column when it exists and `null` otherwise, so the models work in both cases.

### Text timestamps and time zones
Text timestamps have no time zone. `try_to_timestamp_tz` would read them in the Snowflake session's time zone
(America/Los_Angeles), which moved afternoon receipts to the next day. `src_sales` parses them without a time zone
and builds the timestamp in `Europe/Stockholm` with `timestamp_tz_from_parts`.

## Testing the cleaning

`cleaning_metrics.py` runs `dbt_core/analyses/cleaning_metrics.sql` after a clean and a dirty run and compares the numbers.

```bash
uv run python pipeline/run_pipeline.py --clean
uv run python pipeline/cleaning_metrics.py save clean
uv run python pipeline/run_pipeline.py
uv run python pipeline/cleaning_metrics.py save dirty
uv run python pipeline/cleaning_metrics.py compare
```

Result:

| Metric | Clean vs dirty |
|---|---|
| Sales rows, receipts, revenue, sold quantity, all stock numbers | Equal |
| Receipts per date (fingerprint) | Equal |
| `unknown_products` | +146 (product id does not exist in the source) |
| `unknown_payment_method` | +207 (missing in the source) |
| `unknown_employee` | +171 (missing in the source) |

The cleaning gives the same result as clean data. The only differences are values that are missing in the source and are marked as `unknown` on purpose.

The comparison found the time zone bug above, which all dbt tests missed: the receipts got a valid date, just the wrong one.

## Troubleshooting

| Problem | Fix |
|---|---|
| `invalid identifier '..._V_TEXT'` | A model uses a `__v_text` column directly. Wrap it in `optional_column` |
| dlt cannot find credentials | `secrets.toml` must be in `pipeline/ingestion/.dlt/` |
| `Could not find profile named 'dbt_toy_storey'` | Check `~/.dbt/profiles.yml` |
| Dates one day off | Timestamps in Snowflake are in the session time zone. Use `convert_timezone('Europe/Stockholm', ...)` before `::date` |
