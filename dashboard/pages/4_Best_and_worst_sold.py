import streamlit as st

from api_client import get_best_worst_sold
from assets.functions.best_worst_sold import (
    add_trend,
    apply_filters,
    product_table,
    show_header,
    show_kpis,
    worst_sold_filter,
)
from style_path import style_path


@st.cache_data
def get_data():
    return get_best_worst_sold()


df = get_data()

st.set_page_config(layout="wide")


def layout_result():
    show_header()

    kpi_area = st.container()

    categories = st.multiselect("Category", sorted(df["category"].dropna().unique()))
    filters = {"categories": categories}

    df_filtered = apply_filters(df, filters)
    df_filtered = worst_sold_filter(df_filtered)
    df_filtered = add_trend(df_filtered)

    show_kpis(df, kpi_area)
    product_table(df_filtered)

    style_path()


if __name__ == "__main__":
    layout_result()
