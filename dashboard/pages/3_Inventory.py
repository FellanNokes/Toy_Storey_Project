import streamlit as st

from api_client import get_incoming
from assets.functions.incoming_deliveries import apply_filters as apply_inc_filters
from assets.functions.incoming_deliveries import product_table as inc_product_table
from assets.functions.incoming_deliveries import show_header as show_inc_header
from assets.functions.incoming_deliveries import show_kpis as show_inc_kpis
from assets.functions.stocklevel import apply_filters as apply_stock_filters
from assets.functions.stocklevel import show_filters as show_stock_filters
from assets.functions.stocklevel import show_header as show_stock_header
from assets.functions.stocklevel import (
    show_low_stock_warning,
    show_stock_level_chart,
    show_stock_table,
)
from data import load_stocklevel
from style_path import style_path


@st.cache_data(ttl=300)
def get_incoming_data():
    return get_incoming()


tab_stock, tab_incoming = st.tabs(["Stock level", "Incoming Deliveries"])

with tab_stock:
    stocklevel = load_stocklevel()

    show_stock_header()
    stock_filters = show_stock_filters(stocklevel)
    stock_filtered = apply_stock_filters(stocklevel, stock_filters)

    show_stock_table(stock_filtered)
    show_low_stock_warning(stock_filtered)
    show_stock_level_chart(stock_filtered)

with tab_incoming:
    df_inc = get_incoming_data()

    show_inc_header()
    inc_kpi_area = st.container()

    col1, col2 = st.columns(2)
    with col1:
        categories = st.multiselect(
            "Category",
            sorted(df_inc["category"].dropna().unique()),
            key="inc_categories",
        )
    with col2:
        brands = st.multiselect(
            "Brand",
            sorted(df_inc["brand"].dropna().unique()),
            key="inc_brands",
        )

    inc_filters = {"categories": categories, "brands": brands}
    df_inc_filtered = apply_inc_filters(df_inc, inc_filters)

    show_inc_kpis(df_inc, inc_kpi_area)
    inc_product_table(df_inc_filtered)

    style_path()
