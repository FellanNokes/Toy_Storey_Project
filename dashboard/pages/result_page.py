import streamlit as st
from pathlib import Path
from api_client import get_result
import altair as alt

@st.cache_data
def get_data():
    return get_result()

df = get_data()

st.set_page_config(layout="wide")


def layout_result():


    st.title("Revenue/Cost/Profit")
    st.info(body="""
    **What can you find here?**

    This dashboard shows you the revenue, cost, proffit and the loss in returns. 
    In the filter you can choos between year, quarter and month.
    """)


    kpi_area = st.container()
    with kpi_area:
        kpi_cols = st.columns(4)



    granularity = st.selectbox(
        "View by",
        ["year", "quarter", "month"]
    )

    max_n = df[granularity].nunique()
    amount_granularity = st.selectbox(
        "Number of periods",
        list(range(1, max_n + 1)),
        index=3
    )


    quarter_order = {
    "first_quarter": 1,
    "second_quarter": 2,
    "third_quarter": 3,
    "fourth_quarter": 4,
    "unknown": 5
    }

    if granularity == "year":
        df_plot = (
        df.groupby("year", as_index=False)[["revenue", "cost", "profit", "loss_in_returns"]]
          .sum()
          .sort_values("year")
          .tail(amount_granularity)
        )
        df_plot["period"] = df_plot["year"].astype(str)

    elif granularity == "quarter":
        df_plot = (
        df.groupby(["year", "quarter"], as_index=False)[["revenue", "cost", "profit", "loss_in_returns"]]
          .sum()
        )
        df_plot["quarter_num"] = df_plot["quarter"].map(quarter_order)
        df_plot = (
            df_plot.sort_values(["year", "quarter_num"])
                .tail(amount_granularity)
        )
        df_plot["period"] = df_plot["year"].astype(str) + " " + df_plot["quarter"]
        x_col = "period"

    else:
        df_plot = df.sort_values(["year", "month"]).tail(amount_granularity)
        df_plot["period"] = df_plot["year"].astype(str) + "-" + df_plot["month"].astype(str).str.zfill(2)
        x_col = "period"

    # order of quarter
    order = list(df_plot["period"])
    chart = alt.Chart(df_plot).transform_fold(
        ["revenue", "cost", "profit"], as_=["metric", "value"]
    ).mark_bar().encode(
        x=alt.X("period:N", sort=order, axis=alt.Axis(labelAngle=0, labelLimit=0)),
        y="value:Q",
        color="metric:N",
        xOffset="metric:N"
    )
    st.altair_chart(chart, use_container_width=True)



    with kpi_area:
        with kpi_cols[0]:
            st.metric(
                "Revenue (kr)", f"{df_plot['revenue'].sum():,.0f}"
            )

        with kpi_cols[1]:
            st.metric(
                "Cost (kr)", f"{df_plot['cost'].sum():,.0f}"
            )

        with kpi_cols[2]:
            st.metric(
                "Profit (kr)", f"{df_plot['profit'].sum():,.0f}"
            )

        with kpi_cols[3]:
            st.metric(
                "Loss in Returns (kr)", f"{df_plot['loss_in_returns'].sum():,.0f}"
            )

if __name__ == "__main__":
    layout_result()