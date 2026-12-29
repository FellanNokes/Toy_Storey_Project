import streamlit as st

from api_client import get_result
from assets.functions.result import (
    build_chart,
    build_plot_data,
    choose_amount,
    choose_granularity,
    show_header,
    show_kpis,
)
from style_path import style_path


@st.cache_data
def get_data():
    return get_result()


df = get_data()


def layout_result():
    show_header()

    kpi_area = st.container()

    filter_col = st.columns(2)

    with filter_col[0]:
        granularity = choose_granularity()

    with filter_col[1]:
        amount = choose_amount(granularity, df)
    df_plot = build_plot_data(df, granularity, amount)

    show_kpis(df_plot, kpi_area)

    chart = build_chart(df_plot)
    st.altair_chart(chart, use_container_width=True)

    style_path()


if __name__ == "__main__":
    layout_result()
