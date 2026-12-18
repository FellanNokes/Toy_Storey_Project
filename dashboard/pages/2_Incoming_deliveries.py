import streamlit as st
from api_client import get_incoming
from assets.functions.incoming_deliveries import (
    show_header,
    show_kpis,
    apply_filters,
    product_table
)

@st.cache_data
def get_data():
    return get_incoming()

df = get_data()

st.set_page_config(layout="wide")


def layout_result():
    show_header()

    kpi_area = st.container()

    col1, col2 = st.columns(2)
    with col1:
        categories = st.multiselect("Category", df["category"].dropna().unique())
    with col2:
        brands = st.multiselect("Brand", df["brand"].dropna().unique())

    filters = {"categories": categories, "brands": brands}
    df_filtered = apply_filters(df, filters)

    show_kpis(df, kpi_area)
    product_table(df_filtered)

if __name__ == "__main__":
    layout_result()








