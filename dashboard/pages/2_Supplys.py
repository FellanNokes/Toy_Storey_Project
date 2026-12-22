import streamlit as st

from api_client import get_best_worst_sold
from assets.functions.best_worst_sold import (
    add_trend,
    aggregate_products,
    worst_sold_filter,
)
from assets.functions.best_worst_sold import apply_filters as apply_bw_filters
from assets.functions.best_worst_sold import product_table as bw_product_table
from assets.functions.best_worst_sold import show_filters as show_bw_filters
from assets.functions.best_worst_sold import show_header as show_bw_header
from assets.functions.best_worst_sold import show_kpis as show_bw_kpis
from assets.functions.supply import apply_filters as apply_supply_filters
from assets.functions.supply import show_filters as show_supply_filters
from assets.functions.supply import show_header as show_supply_header
from assets.functions.supply import show_kpis as show_supply_kpis
from assets.functions.supply import show_supply_table
from data import load_supply
from style_path import style_path


@st.cache_data(ttl=300)
def get_bw_data():
    return get_best_worst_sold()


tab_returns, tab_bw = st.tabs(["Returns Overview", "Best/Worst sold"])

with tab_returns:
    supply = load_supply()
    show_supply_header()
    kpi_slot = st.container()

    filters = show_supply_filters(supply)
    filtered = apply_supply_filters(supply, filters)

    with kpi_slot:
        show_supply_kpis(filtered)

    show_supply_table(filtered)

with tab_bw:
    df_bw = get_bw_data()
    show_bw_header()
    kpi_area = st.container()

    bw_filters = show_bw_filters(df_bw)
    df_bw_filtered = apply_bw_filters(df_bw, bw_filters)
    df_bw_grouped = aggregate_products(df_bw_filtered)
    df_bw_grouped = worst_sold_filter(df_bw_grouped)
    df_bw_grouped = add_trend(df_bw_grouped)

    show_bw_kpis(df_bw_filtered, kpi_area)
    bw_product_table(df_bw_grouped)

    style_path()
