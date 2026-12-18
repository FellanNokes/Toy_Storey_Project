import pandas as pd
import streamlit as st


TABLE_COLUMNS = {
    "product_id": "Product ID",
    "product_name": "Product",
    "category": "Category", #???????
    "brand": "Brand",
    "": "Amount sold",
    "": "Revenue",
    "": "Last restock",
    "": "Trend"
}


def show_header() -> None:
    st.title("Best/Worst sold")
    st.info(body="""
    **What can you find here?**

    This dashboard shows you the popularity of products, those who sold best and those who sold worst.
    It can help with decision making for what to order in the future.
    Best sold is by default. To see worst sold, klick the square.
    """)


def show_kpis(df: pd.DataFrame, container) -> None:
    with container:
        kpi_cols = st.columns(4)

        with kpi_cols[0]:
            st.metric(
                "Best sold category", f"{df['...'].iloc[0]:,.0f}"
            )
        
        with kpi_cols[1]:
            st.metric(
                "Worst sold category", f"{df['...'].iloc[0]:,.0f}"
            )
        

def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Return the rows that match the selected filters. Empty selection means no filter."""
    mask = pd.Series(True, index=df.index)
    if filters["categories"]:
        mask &= df["category"].isin(filters["categories"])
    return df[mask]


def worst_sold_filter(df: pd.DataFrame) -> pd.DataFrame:
    show_worst_sold = st.checkbox("Show worst sold products", value=False)
    if show_worst_sold:
        return df[df["..."] == True]
    return df

def product_table(df: pd.DataFrame) -> pd.DataFrame:
    table = df[list(TABLE_COLUMNS)].rename(columns=TABLE_COLUMNS)
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Last restock": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm")
        },
    )