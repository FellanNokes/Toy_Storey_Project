import pandas as pd
import streamlit as st


def show_header() -> None:
    st.title("Supply & Returns Overview")
    st.info(
        "Monitor product returns, return loss, and current inventory levels "
        "across categories and brands."
    )


def show_filters(df: pd.DataFrame) -> dict:
    col_year, col_cat, col_brand, col_sort = st.columns([1, 2, 2, 1])

    with col_year:
        years = sorted(df["year"].dropna().astype(int).unique().tolist(), reverse=True)
        selected_year = st.selectbox("Year", years, index=0)

    with col_cat:
        categories = ["All"] + sorted(df["category"].dropna().unique().tolist())
        selected_category = st.selectbox("Category", categories)

    with col_brand:
        brands = ["All"] + sorted(df["brand"].dropna().unique().tolist())
        selected_brand = st.selectbox("Brand", brands)

    with col_sort:
        st.write("")
        st.write("")
        most_returns = st.checkbox("Most returns")

    return {
        "year": selected_year,
        "category": selected_category,
        "brand": selected_brand,
        "most_returns": most_returns,
    }


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    filtered = df[df["year"] == filters["year"]].copy()

    if filters["category"] != "All":
        filtered = filtered[filtered["category"] == filters["category"]]

    if filters["brand"] != "All":
        filtered = filtered[filtered["brand"] == filters["brand"]]

    if filters["most_returns"]:
        filtered = filtered.sort_values(by="amount_returns", ascending=False)

    return filtered


def show_kpis(df: pd.DataFrame) -> None:
    total_returns = int(df["amount_returns"].sum())
    total_return_loss = float(df["return_loss"].sum())
    total_sold = int(df["total_sold_qty"].sum())
    return_pct = (total_returns / total_sold * 100) if total_sold > 0 else 0.0

    kpi1, kpi2, kpi3 = st.columns(3)
    with kpi1:
        with st.container(border=True):
            st.metric("Amount Returns", f"{total_returns:,}")
    with kpi2:
        with st.container(border=True):
            st.metric("Return Loss", f"{total_return_loss:,.2f} SEK")
    with kpi3:
        with st.container(border=True):
            st.metric("Return %", f"{return_pct:.2f}%")


def show_supply_table(df: pd.DataFrame) -> None:
    display_columns = [
        "product_name",
        "brand",
        "quantity_on_hand",
        "quantity_on_order",
        "amount_returns",
        "last_sold_at",
        "last_restocked_at",
        "reorder_point",
    ]

    st.dataframe(
        df[display_columns],
        use_container_width=True,
        hide_index=True,
        column_config={
            "product_name": "Product",
            "brand": "Brand",
            "quantity_on_hand": "Qty Hand",
            "quantity_on_order": "Qty Order",
            "amount_returns": "Amount Returns",
            "last_sold_at": st.column_config.DatetimeColumn(
                "Last Sold At", format="YYYY-MM-DD HH:mm"
            ),
            "last_restocked_at": st.column_config.DatetimeColumn(
                "Last Restock At", format="YYYY-MM-DD HH:mm"
            ),
            "reorder_point": "Reorder Point",
        },
    )