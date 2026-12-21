# Toy Storey 🧸

An end-to-end data platform for a fictional toy store in Stockholm. Register and inventory data flows from a simulated source system,
through a cleaned and tested data warehouse in Snowflake, to a dashboard where store staff can see what is selling, what is running out and what is on its way.

Built as a degree project (examensarbete) in Data Engineering at STI, 2026.

## Why

Most course projects start with a clean CSV. Real data does not look like that. A store's register system sends receipts with
prices typed as text, product ids written three different ways and timestamps in whatever format the till happens to use.
Inventory runs out the week before Christmas, suppliers miss deliveries, and the people who need the numbers are not analysts:
they are a store manager, a supply manager and the staff on the floor.

We wanted to build the whole chain the way it would be built at a real company:

- **A source we do not control.** A generator acts as the store's register and inventory system, including dirty data, seasons, holidays and stock that sells out
- **A warehouse we can trust.** Cleaning happens in one place, every model is tested, and we can prove the cleaning works by comparing a clean and a dirty run
- **Answers for real roles.** Each dashboard page answers one question for one person, served through an API so the dashboard never touches the database
- **Production habits.** Containers, infrastructure as code, CI on every pull request, automatic deploys and least-privilege access everywhere

## Architecture

```mermaid
flowchart LR
    gen["Data generator<br/>(register + inventory)"] -->|JSON Lines| dlt["dlt<br/>ingestion"]
    dlt -->|raw| sf[("Snowflake")]
    sf --> dbt["dbt<br/>src → fct/dim → marts"]
    dbt --> sf
    sf -->|marts only| api["FastAPI<br/>backend"]
    api --> dash["Streamlit<br/>dashboard"]
```

| Layer | Tool | Why this tool |
|---|---|---|
| Source | Python, Faker | Full control over seasons, holidays, stock and dirty data, and the same output every run |
| Ingestion | dlt | Schema inference, nested JSON to tables, and it keeps wrongly typed values instead of failing |
| Warehouse | Snowflake | Separate compute and storage, role-based access, what many Swedish companies use |
| Transformation | dbt | SQL in version control, tests next to the models, lineage between layers |
| API | FastAPI + Pydantic | Typed contract between data and frontend, the dashboard never sees credentials |
| Dashboard | Streamlit | Fast to build, Python all the way |
| Packaging | uv workspaces, Docker | One lock file for the whole repo, one image per service |
| Infrastructure | Terraform, Azure Container Apps | Everything reproducible from code, scales to zero when nobody uses it |
| CI/CD | GitHub Actions, pre-commit | Lint, tests, dbt and Docker builds on every PR, automatic deploy on merge |

## The dashboard

| Page | For | Answers |
|---|---|---|
| Stock level | Store manager | What is out of stock, low or overstocked right now? |
| Incoming deliveries | Store manager | What is ordered, how much and what does it cost? |
| Supply | Supply manager | What sells, what is returned, and how does it compare to last month? |
| Revenue / cost / profit | Owner | How is the store doing per year, quarter and month? |
| Store worker | Staff on the floor | Where is a product, what does it cost and how many are left? |

## Repository

| Folder | What | Read more |
|---|---|---|
| `pipeline/` | Data generator, dlt ingestion and the dbt project | [pipeline/README.md](pipeline/README.md) |
| `pipeline/data_generation/` | How the data is generated and how to change it | [data_generation/README.md](pipeline/data_generation/README.md) |
| `backend/` | FastAPI, one endpoint per mart | |
| `dashboard/` | Streamlit, one page per role | |
| `infra/` | Terraform for Azure and how to deploy | [infra/README.md](infra/README.md) |
| `infra/bootstrap/` | Long-lived identity for GitHub Actions | [infra/bootstrap/README.md](infra/bootstrap/README.md) |
| `snowflake/` | Database, warehouse and role setup | |
| `docs/` | Data model and how to build a new mart | [docs/how_to_build_marts.md](docs/how_to_build_marts.md) |
| `EDA/` | Exploratory notebooks | |

## Quick start

Requires [uv](https://docs.astral.sh/uv/), Docker and access to the Snowflake account.

```bash
uv sync --all-packages
uv run pre-commit install      # ruff, gitleaks and whitespace checks on every commit
cp .env_example .env           # Snowflake credentials for the backend
```

Build the data (see [pipeline/README.md](pipeline/README.md) for the dlt and dbt setup):
```bash
uv run python pipeline/run_pipeline.py --clean
```

Run the app:
```bash
docker compose up --build
```
- Dashboard: http://localhost:8501
- API docs: http://localhost:8000/docs

Deploying to Azure: [infra/README.md](infra/README.md).

## How we work

- **Branches and pull requests.** `main` is protected, every change goes through a PR with review
- **CI on every PR.** Ruff, pytest, `dbt build` in separate `ci_*` schemas, Docker builds, Terraform validate and secret scanning
- **CD on merge.** Changed services are built, pushed to ACR and rolled out, and the workflow waits for a healthy revision
- **Least privilege.** Separate Snowflake users for loading, CI and the backend (read `marts` only). Azure uses managed identities and OIDC, no passwords in GitHub

## Data quality

The source can produce dirty data on purpose. The `src` layer cleans it, dbt tests check the result, and a comparison between
a clean and a dirty run shows the cleaning gives the same numbers. Values that cannot be recovered are marked `unknown` instead of guessed.
Details and results: [pipeline/README.md#cleaning](pipeline/README.md#cleaning).

## From this project to a real store

Everything except the source is built the way it would be in production. To use it for a real retailer:

| Here | In a real company |
|---|---|
| Generator writes JSON Lines | Exports or an API from the POS and ERP system (dlt has sources for REST APIs and databases) |
| Full reload of all data every run | Incremental loading with `merge` on new receipts and snapshots |
| Run by hand or with Docker | Scheduled with an orchestrator (e.g. Dagster or Airflow), or a Container Apps Job |
| One store | `store_id` already exists in every table, so more stores are more rows, not a new model |
| Supplier stops simulated in the generator | Real supplier and delivery data joined on product id |
| Dirty data from a generator | Same cleaning layer, plus alerts when the share of `unknown` grows |

The patterns are the same for any business with transactions and stock: e-commerce, pharmacies, grocery stores or spare parts.

## Limitations and next steps

- The pipeline runs on demand, not on a schedule
- Data is fully reloaded each run, which does not scale to years of real transactions
- The Container Apps environment is created with the Azure CLI, since Terraform creates an express environment in our subscription (see [infra/README.md](infra/README.md))
- Everyone shares one Snowflake database for development. Separate dev schemas per person would avoid overwriting each other

## How the project was built

The project was built in four sprints, with every change as a pull request (120+ merged).

| Phase | What was built |
|---|---|
| **Foundation** (October) | Repo structure, data generator for receipts, dlt ingestion, first dbt setup, first dashboard on DuckDB |
| **Warehouse** (early November) | Data model, sources, dims and facts, FastAPI backend, `run_pipeline.py`, generator tests, how-to for building marts |
| **Snowflake and realism** (late November) | Move to Snowflake with roles per tool, inventory simulation, seasons and Swedish holidays, five years of data, dirty data that can be turned off |
| **Product** (December) | Marts and dashboard pages per role, data cleaning and tests, 104 products with stock-limited sales and supplier stops, Docker, Terraform, CI, pre-commit, CD and deployment to Azure |

## Team

| | Main contributions |
|---|---|
| [Anja Scherwall](https://github.com/Anja-Sche) | Scrum master. Repo structure, dbt setup, data model, source and dim models, Snowflake target, EDA, the **Incoming deliveries** and **Supply** (sales trends) pages, deployment to Azure. |
| [Rikard Oledal](https://github.com/RikardOledal) | Snowflake setup with roles for dlt, CI and reporting, data cleaning in the source models and the expanded dbt tests, the **Store worker** and **Supply** (returns) pages and their marts |
| [Felix Kjellberg](https://github.com/FellanNokes) | Product owner and repo owner. Data generator (sales, inventory, seasons, dirty data), dlt ingestion, FastAPI backend, the **Stock level** page, pipeline structure, Docker, Terraform, CI/CD and pre-commit |
