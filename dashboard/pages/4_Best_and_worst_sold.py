import streamlit as st

from api_client import get_best_worst_sold
from assets.functions.best_worst_sold import (
    add_trend,
    aggregate_products,
    apply_filters,
    product_table,
    show_filters,
    show_header,
    show_kpis,
    worst_sold_filter,
)


@st.cache_data
def get_data():
    return get_best_worst_sold()


df = get_data()

st.set_page_config(layout="wide")


def layout_result():
    show_header()

    kpi_area = st.container()

    filters = show_filters(df)
    df_filtered = apply_filters(df, filters)
    df_grouped = aggregate_products(df_filtered)
    df_grouped = worst_sold_filter(df_grouped)
    df_grouped = add_trend(df_grouped)

    show_kpis(df_filtered, kpi_area)
    product_table(df_grouped)


if __name__ == "__main__":
    layout_result()
