from fastapi import FastAPI

from backend.routers import inventory, result, storeworker, supply

app = FastAPI(title="Toy Storey API")
app.include_router(storeworker.router)
app.include_router(inventory.router)
app.include_router(result.router)
app.include_router(supply.router)


@app.get("/health")
def health() -> dict:
    """Liveness check for the platform. Does not touch the database."""
    return {"status": "ok"}
