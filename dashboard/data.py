import pandas as pd
import streamlit as st

from api_client import get_stocklevel, get_storeworker, get_supply


@st.cache_data(ttl=300)
def load_stocklevel() -> pd.DataFrame:
    """Stock level per product, cached for five minutes."""
    return get_stocklevel()


@st.cache_data(ttl=300)
def load_supply():
    """Supply and returns per product, cached for five minutes."""
    return get_supply()


@st.cache_data(ttl=300)
def load_storeworker() -> pd.DataFrame:
    """Storeworker inventory lookup data, cached for five minutes."""
    return get_storeworker()
