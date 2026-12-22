import altair as alt
import pandas as pd
import streamlit as st

from assets.functions.formatting import format_compact

BAR_COLOR = {
    "cost": ("High in stock", "#D9534F"),
    "profit": ("Good in stock", "#2E9E5B"),
    "revenue": ("Low in stock", "#E8A13A"),
}

quarter_order = {
    "first_quarter": 1,
    "second_quarter": 2,
    "third_quarter": 3,
    "fourth_quarter": 4,
    "unknown": 5,
}

METRICS = ["revenue", "cost", "profit", "loss_in_returns"]
CHART_METRICS = ["revenue", "cost", "profit"]


def show_header() -> None:
    st.title("Revenue/Cost/Profit")
    st.info(
        body="""
    **What can you find here?**

    This dashboard shows you the revenue, cost, profit and the loss in returns.
    In the filter you can choose between year, quarter and month.
    """
    )


def choose_granularity() -> str:
    return st.selectbox("View by", ["year", "quarter", "month"])


def choose_amount(granularity: str, df: pd.DataFrame) -> int:
    max_n = df[granularity].nunique()
    return st.selectbox(
        "Number of periods",
        list(range(1, max_n + 1)),
        index=min(3, max_n - 1),
    )


def show_kpis(df: pd.DataFrame, container) -> None:
    with container:
        kpi_cols = st.columns(4)

        kpi_cols[0].metric("Revenue (SEK)", format_compact(df["revenue"].sum()))
        kpi_cols[1].metric("Cost (SEK)", format_compact(df["cost"].sum()))
        kpi_cols[2].metric("Profit (SEK)", format_compact(df["profit"].sum()))
        kpi_cols[3].metric("Loss in Returns (SEK)", format_compact(df["loss_in_returns"].sum()))


def build_plot_data(df: pd.DataFrame, granularity: str, amount: int) -> pd.DataFrame:
    if granularity == "year":
        df_plot = df.groupby("year", as_index=False)[METRICS].sum().sort_values("year").tail(amount)
        df_plot["period"] = df_plot["year"].astype(str)

    elif granularity == "quarter":
        df_plot = df.groupby(["year", "quarter"], as_index=False)[METRICS].sum()
        df_plot["quarter_num"] = df_plot["quarter"].map(quarter_order)
        df_plot = df_plot.sort_values(["year", "quarter_num"]).tail(amount)
        df_plot["period"] = df_plot["year"].astype(str) + " " + df_plot["quarter"]

    else:  # month
        df_plot = df.sort_values(["year", "month"]).tail(amount)
        df_plot["period"] = df_plot["year"].astype(str) + "-" + df_plot["month"].astype(str).str.zfill(2)

    return df_plot


def build_chart(df_plot: pd.DataFrame) -> alt.Chart:
    order = list(df_plot["period"])

    return (
        alt.Chart(df_plot)
        .transform_fold(CHART_METRICS, as_=["metric", "value"])
        .mark_bar()
        .encode(
            x=alt.X(
                "period:N",
                sort=order,
                axis=alt.Axis(labelAngle=0, labelLimit=0),
            ),
            y="value:Q",
            color=alt.Color(
                "metric:N",
                scale=alt.Scale(
                    domain=list(BAR_COLOR.keys()),
                    range=[c for _, c in BAR_COLOR.values()],
                ),
                legend=None,
            ),
            xOffset="metric:N",
        )
    )
