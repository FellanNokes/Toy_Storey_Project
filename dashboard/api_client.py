import os

import httpx
import pandas as pd

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


def get_daily_revenue() -> pd.DataFrame:
    """Fetch revenue per day from the API."""
    response = httpx.get(f"{API_URL}/revenue/daily", timeout=10)
    response.raise_for_status()
    df = pd.DataFrame(response.json())
    df["date"] = pd.to_datetime(df["date"])
    return df


def get_product_performance() -> pd.DataFrame:
    """Fetch sales per product from the API."""
    response = httpx.get(f"{API_URL}/products/performance", timeout=10)
    response.raise_for_status()
    return pd.DataFrame(response.json())


def get_sales() -> pd.DataFrame:
    """Fetch all transactions from the API."""
    response = httpx.get(f"{API_URL}/sales", timeout=30)
    response.raise_for_status()
    df = pd.DataFrame(response.json())
    df["date"] = pd.to_datetime(df["date"])
    df["transaction_timestamp"] = pd.to_datetime(df["transaction_timestamp"], utc=True).dt.tz_convert(
        "Europe/Stockholm"
    )
    return df


def get_storeworker() -> pd.DataFrame:
    """Fetch inventory data for storeworker from the API."""
    response = httpx.get(f"{API_URL}/storeworker/", timeout=10)
    response.raise_for_status()
    return pd.DataFrame(response.json())


def get_stocklevel() -> pd.DataFrame:
    """Fetch the latest stock level per product from the API."""
    response = httpx.get(f"{API_URL}/inventory/stocklevel", timeout=10)
    response.raise_for_status()
    df = pd.DataFrame(response.json())
    for column in ["last_sold_at", "last_restocked_at"]:
        df[column] = pd.to_datetime(df[column], utc=True).dt.tz_convert("Europe/Stockholm")
    df["snapshot_date"] = pd.to_datetime(df["snapshot_date"])
    return df


def get_result() -> pd.DataFrame:
    """Fetch result data from the API."""
    response = httpx.get(f"{API_URL}/result", timeout=10)
    response.raise_for_status()
    return pd.DataFrame(response.json())


def get_supply() -> pd.DataFrame:
    """Fetch supply and returns data from the API."""
    response = httpx.get(f"{API_URL}/supply", timeout=10)
    response.raise_for_status()
    df = pd.DataFrame(response.json())
    for col in ("last_sold_at", "last_restocked_at"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def get_incoming() -> pd.DataFrame:
    response = httpx.get(f"{API_URL}/inventory/incoming", timeout=10, follow_redirects=True)
    response.raise_for_status()
    return pd.DataFrame(response.json())


def get_best_worst_sold() -> pd.DataFrame:
    response = httpx.get(f"{API_URL}/supply/best_worst_sold", timeout=10, follow_redirects=True)
    response.raise_for_status()
    return pd.DataFrame(response.json())
