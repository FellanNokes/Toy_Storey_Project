import streamlit as st
from pathlib import Path
from api_client import get_result

@st.cache_data
def get_data():
    return get_result()

df = get_data()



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

    options = sorted(df[granularity].dropna().unique())
    amount_granularity = st.selectbox(
        "Number of periods",
        options
    )

    df_filtered = df[df[granularity] == amount_granularity]


    with kpi_area:
        with kpi_cols[0]:
            st.metric(
                label="Revenue",
                value=df_filtered["revenue"].sum()
            )

        with kpi_cols[1]:
            st.metric(
                label="Cost",
                value=df_filtered["cost"].sum()
            )

        with kpi_cols[2]:
            st.metric(
                label="Profit",
                value=df_filtered["profit"].sum()
            )

        with kpi_cols[3]:
            st.metric(
                label="Loss in Returns",
                value=df_filtered["loss_in_returns"].sum()
            )


    # diagram