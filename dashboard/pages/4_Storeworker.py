import streamlit as st

from assets.functions.storeworker import (
    apply_filters,
    show_filters,
    show_header,
    show_inventory_table,
    show_kpis,
)
from data import load_storeworker
from style_path import style_path

show_header()

try:
    df = load_storeworker()
except Exception as e:
    st.error(f"Could not connect to the API: {e}")
    st.stop()

if df.empty:
    st.warning("No inventory data available.")
    st.stop()

filters = show_filters(df)
filtered_df = apply_filters(df, filters)

show_kpis(filtered_df)
show_inventory_table(filtered_df)

style_path()
