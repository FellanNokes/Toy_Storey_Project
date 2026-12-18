import pandas as pd
import streamlit as st


def add_trend(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["trend"] = df.apply(
        lambda r: "↑" if r["sold_last_month"] > r["sold_prev_month"]
        else ("↓" if r["sold_last_month"] < r["sold_prev_month"] else "→"),
        axis=1,
    )
    return df


TABLE_COLUMNS = {
    "product_id": "Product ID",
    "product_name": "Product",
    "category": "Category",
    "brand": "Brand",
    "amount_sold": "Amount sold",
    "revenue": "Revenue",
    "last_restocked_at": "Last restocked at",
    "trend": "Trend"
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

        by_cat = df.groupby("category")["amount_sold"].sum()

        with kpi_cols[0]:
            best_cat = by_cat.idxmax() if not by_cat.empty else "–"
            st.metric("Best sold category", best_cat)
        with kpi_cols[1]:
            worst_cat = by_cat.idxmin() if not by_cat.empty else "–"
            st.metric("Worst sold category", worst_cat)
        

def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Return the rows that match the selected filters. Empty selection means no filter."""
    mask = pd.Series(True, index=df.index)
    if filters["categories"]:
        mask &= df["category"].isin(filters["categories"])
    return df[mask]


def worst_sold_filter(df: pd.DataFrame) -> pd.DataFrame:
    show_worst_sold = st.checkbox("Show worst sold products", value=False)
    if show_worst_sold:
        mask = (
            (df["sold_last_month"] < df["sold_prev_month"])
            | (df["sold_last_month"] == 0)
        )
        return df[mask]
    return df


def product_table(df: pd.DataFrame) -> pd.DataFrame:
    table = df[list(TABLE_COLUMNS)].rename(columns=TABLE_COLUMNS)
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Last restocked at": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm")
        },
    )