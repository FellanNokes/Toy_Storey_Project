import pandas as pd
import streamlit as st

QUARTER_LABELS = {
    "first_quarter": "Q1",
    "second_quarter": "Q2",
    "third_quarter": "Q3",
    "fourth_quarter": "Q4",
}

TABLE_COLUMNS = {
    "product_id": "Product ID",
    "product_name": "Product",
    "category": "Category",
    "brand": "Brand",
    "amount_sold": "Amount sold",
    "revenue": "Revenue",
    "last_restocked_at": "Last restocked at",
    "trend": "Trend",
}


def add_trend(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["trend"] = df.apply(
        lambda r: (
            "↑"
            if r["sold_last_month"] > r["sold_prev_month"]
            else ("↓" if r["sold_last_month"] < r["sold_prev_month"] else "→")
        ),
        axis=1,
    )
    return df


def show_header() -> None:
    st.title("Best/Worst sold")
    st.info(
        body="""
    **What can you find here?**

    This dashboard shows you the popularity of products, those who sold best and those who sold worst.
    It can help with decision making for what to order in the future.
    Filter by year, quarter, month, and category. Best sold is shown by default — check the box to see worst sold.
    """
    )


def show_filters(df: pd.DataFrame) -> dict:
    col_year, col_quarter, col_month, col_cat = st.columns([1, 1, 1, 2])

    with col_year:
        years = sorted(df["year"].dropna().astype(int).unique().tolist(), reverse=True)
        selected_year = st.selectbox("Year", years, index=0, key="bw_year")

    with col_quarter:
        quarters = ["All", "first_quarter", "second_quarter", "third_quarter", "fourth_quarter"]
        selected_quarter = st.selectbox(
            "Quarter",
            quarters,
            format_func=lambda q: "All" if q == "All" else QUARTER_LABELS.get(q, q),
            key="bw_quarter",
        )

    with col_month:
        months = ["All"] + sorted(df.loc[df["year"] == selected_year, "month"].dropna().astype(int).unique().tolist())
        selected_month = st.selectbox("Month", months, key="bw_month")

    with col_cat:
        categories = st.multiselect("Category", sorted(df["category"].dropna().unique()))

    return {
        "year": selected_year,
        "quarter": selected_quarter,
        "month": selected_month,
        "categories": categories,
    }


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Return the rows that match the selected filters."""
    mask = df["year"] == filters["year"]

    if filters["quarter"] != "All":
        mask &= df["quarter"] == filters["quarter"]

    if filters["month"] != "All":
        mask &= df["month"] == filters["month"]

    if filters["categories"]:
        mask &= df["category"].isin(filters["categories"])

    return df[mask].copy()


def aggregate_products(df: pd.DataFrame) -> pd.DataFrame:
    """Collapse monthly rows into one row per product for the selected period."""
    if df.empty:
        return df

    grouped = (
        df.groupby(
            ["product_id", "product_name", "category", "brand", "last_restocked_at"], as_index=False, dropna=False
        )
        .agg(
            amount_sold=("amount_sold", "sum"),
            revenue=("revenue", "sum"),
            sold_last_month=("sold_last_month", "sum"),
            sold_prev_month=("sold_prev_month", "sum"),
        )
        .sort_values("amount_sold", ascending=False)
    )
    return grouped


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


def worst_sold_filter(df: pd.DataFrame) -> pd.DataFrame:
    show_worst_sold = st.checkbox("Show worst sold products", value=False)
    if show_worst_sold:
        return df.nsmallest(10, "amount_sold")
    return df


def product_table(df: pd.DataFrame) -> None:
    table = df[list(TABLE_COLUMNS)].rename(columns=TABLE_COLUMNS)
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Last restocked at": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm"),
            "Revenue": st.column_config.NumberColumn(format="%.0f kr"),
        },
    )
