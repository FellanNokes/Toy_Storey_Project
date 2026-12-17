import altair as alt
import pandas as pd
import streamlit as st

TABLE_COLUMNS = {
    "year": "Year",
    "month": "Month",
    "revenue": "Revenue",
    "cost": "Cost",
    "profit": "Profit",
    "loss_in_returns": "Loss in returns",
    "quarter": "Quarter",
}

quarter_order = {
    "first_quarter": 1,
    "second_quarter": 2,
    "third_quarter": 3,
    "fourth_quarter": 4,
    "unknown": 5
}

METRICS = ["revenue", "cost", "profit", "loss_in_returns"]
CHART_METRICS = ["revenue", "cost", "profit"]


st.set_page_config(layout="wide")


def show_header() -> None:
    st.title("Revenue/Cost/Profit")
    st.info(body="""
    **What can you find here?**

    This dashboard shows you the revenue, cost, proffit and the loss in returns. 
    In the filter you can choos between year, quarter and month.
    """)

def choose_granularity() -> str:
    return st.selectbox("View by", ["year", "quarter", "month"])


def choose_amount(granularity: str, df: pd.DataFrame) -> int:
    max_n = df[granularity].nunique()
    return st.selectbox(
        "Number of periods",
        list(range(1, max_n + 1)),
        index=min(3, max_n - 1),  
    )


def show_kpis(df_plot: pd.DataFrame, container) -> None:
    with container:
        kpi_cols = st.columns(4)

        kpi_cols[0].metric(
            "Revenue (kr)", f"{df_plot['revenue'].sum():,.0f}"
        )
        kpi_cols[1].metric(
            "Cost (kr)", f"{df_plot['cost'].sum():,.0f}"
        )
        kpi_cols[2].metric(
            "Profit (kr)", f"{df_plot['profit'].sum():,.0f}"
        )
        kpi_cols[3].metric(
            "Loss in Returns (kr)", f"{df_plot['loss_in_returns'].sum():,.0f}"
        )


def build_plot_data(df: pd.DataFrame, granularity: str, amount: int) -> pd.DataFrame:
    if granularity == "year":
        df_plot = (
            df.groupby("year", as_index=False)[METRICS]
              .sum()
              .sort_values("year")
              .tail(amount)
        )
        df_plot["period"] = df_plot["year"].astype(str)

    elif granularity == "quarter":
        df_plot = (
            df.groupby(["year", "quarter"], as_index=False)[METRICS]
              .sum()
        )
        df_plot["quarter_num"] = df_plot["quarter"].map(quarter_order)
        df_plot = (
            df_plot.sort_values(["year", "quarter_num"])
              .tail(amount)
        )
        df_plot["period"] = df_plot["year"].astype(str) + " " + df_plot["quarter"]

    else:  # month
        df_plot = df.sort_values(["year", "month"]).tail(amount)
        df_plot["period"] = (
            df_plot["year"].astype(str)
            + "-"
            + df_plot["month"].astype(str).str.zfill(2)
        )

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
            color="metric:N",
            xOffset="metric:N",
        )
    )