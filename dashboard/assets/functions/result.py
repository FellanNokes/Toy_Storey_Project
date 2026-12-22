import altair as alt
import pandas as pd
import streamlit as st

from assets.functions.colors import BLUE, GREEN, ORANGE
from assets.functions.formatting import format_compact

# Label and colour per metric in the chart, in the order the bars are drawn
BAR_COLORS = {
    "revenue": ("Revenue", BLUE),
    "cost": ("Cost", ORANGE),
    "profit": ("Profit", GREEN),
}

quarter_order = {
    "first_quarter": 1,
    "second_quarter": 2,
    "third_quarter": 3,
    "fourth_quarter": 4,
    "unknown": 5,
}

METRICS = ["revenue", "cost", "profit", "loss_in_returns"]
CHART_METRICS = list(BAR_COLORS)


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

    # Use the display labels as column names, so the legend shows "Revenue" and not "revenue"
    labels = [label for label, _ in BAR_COLORS.values()]
    colours = [colour for _, colour in BAR_COLORS.values()]
    df_chart = df_plot.rename(columns={metric: label for metric, (label, _) in BAR_COLORS.items()})

    return (
        alt.Chart(df_chart)
        .transform_fold(labels, as_=["metric", "value"])
        .mark_bar()
        .encode(
            x=alt.X(
                "period:N",
                sort=order,
                title=None,
                axis=alt.Axis(labelAngle=0, labelLimit=0),
            ),
            y=alt.Y("value:Q", title="SEK"),
            color=alt.Color(
                "metric:N",
                sort=labels,
                scale=alt.Scale(domain=labels, range=colours),
                legend=alt.Legend(title=None, orient="top"),
            ),
            xOffset=alt.XOffset("metric:N", sort=labels),
            tooltip=[
                alt.Tooltip("period:N", title="Period"),
                alt.Tooltip("metric:N", title="Metric"),
                alt.Tooltip("value:Q", title="SEK", format=",.0f"),
            ],
        )
    )
