from fastapi import FastAPI

from backend.routers import products, revenue, sales, storeworker, inventory
from backend.routers import products, revenue, sales, storeworker, result

app = FastAPI(title="Toy Storey API")
app.include_router(sales.router)
app.include_router(storeworker.router)
app.include_router(inventory.router)
app.include_router(result.router)
#app.include_router(revenue.router)
#app.include_router(products.router)


@app.get("/health")
def health() -> dict:
    """Liveness check for the platform. Does not touch the database."""
    return {"status": "ok"}