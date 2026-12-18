
import pandas as pd
import streamlit as st


TABLE_COLUMNS = {
    "product_id": "Product ID",
    "product_name": "Product",
    "brand": "Brand",
    "quantity_on_hand": "Qty on hand",
    "quantity_on_order": "Qty on order",
    "last_ordered_at": "Last ordered"
}




def show_header() -> None:
    st.title("Incoming Deliveries")
    st.info(body="""
    **What can you find here?**

    This dashboard shows you the incoming deliveries. Products, brand, how many and order date.
    """)

def show_kpis(df: pd.DataFrame, container) -> None:
    with container:
        kpi_cols = st.columns(4)

        with kpi_cols[0]:
            st.metric(
                "Amount different products", f"{df['amount_diff_products'].iloc[0]:,.0f}"
            )
        
        with kpi_cols[1]:
            st.metric(
                "Amount different brands", f"{df['amount_diff_brands'].iloc[0]:,.0f}"
            )
        
        with kpi_cols[2]:
            st.metric(
                "Total amount of products", f"{df['total_prod_amount'].iloc[0]:,.0f}"
            )
        
        with kpi_cols[3]:
            st.metric(
                "Cost for incoming deliveries (SEK)", f"{df['cost_inc_deliveries'].iloc[0]:,.0f}"
            )


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Return the rows that match the selected filters. Empty selection means no filter."""
    mask = pd.Series(True, index=df.index)
    if filters["categories"]:
        mask &= df["category"].isin(filters["categories"])
    if filters["brands"]:
        mask &= df["brand"].isin(filters["brands"])
    return df[mask]


def product_table(df: pd.DataFrame) -> pd.DataFrame:
    table = df[list(TABLE_COLUMNS)].rename(columns=TABLE_COLUMNS)
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Last ordered": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm")
        },
    )