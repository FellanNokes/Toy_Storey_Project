import altair as alt
import pandas as pd
import streamlit as st

# Order and colours of the stock levels, from most to least stock
STOCK_LEVELS = {
    "high": ("High in stock", "#2E9E5B"),
    "good": ("Good in stock", "#3B82C4"),
    "low": ("Low in stock", "#E8A13A"),
    "out_of_stock": ("Out of stock", "#D9534F"),
}

TABLE_COLUMNS = {
    "product_name": "Product",
    "brand": "Brand",
    "category": "Category",
    "quantity_on_hand": "On hand",
    "quantity_reserved": "Reserved",
    "quantity_available": "Available",
    "quantity_on_order": "On order",
    "stock_level": "Stock level",
    "last_sold_at": "Last sold",
}

st.set_page_config(layout="wide")


def show_header() -> None:
    st.title("Stock level")
    st.info(
        "Current stock per product from the latest inventory snapshot. "
        "Use the filters to find products that are running low, have too much stock "
        "or have not sold for a while."
    )


def show_filters(df: pd.DataFrame) -> dict:
    """Draw the filters and return the selected values."""
    col_category, col_brand, col_level = st.columns(3)
    categories = col_category.multiselect(
        "Category", sorted(df["category"].dropna().unique())
    )
    brands = col_brand.multiselect("Brand", sorted(df["brand"].dropna().unique()))
    levels = col_level.multiselect(
        "Stock level",
        options=list(STOCK_LEVELS),
        format_func=lambda level: STOCK_LEVELS[level][0],
    )

    col_check, col_days = st.columns([1, 2])
    not_sold_filter = col_check.checkbox("Not sold for a while")
    not_sold_days = col_days.number_input(
        "Days since last sale",
        min_value=1,
        value=7,
        step=1,
        disabled=not not_sold_filter,
    )

    return {
        "categories": categories,
        "brands": brands,
        "levels": levels,
        "not_sold_days": int(not_sold_days) if not_sold_filter else None,
    }


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Return the rows that match the selected filters. Empty selection means no filter."""
    mask = pd.Series(True, index=df.index)
    if filters["categories"]:
        mask &= df["category"].isin(filters["categories"])
    if filters["brands"]:
        mask &= df["brand"].isin(filters["brands"])
    if filters["levels"]:
        mask &= df["stock_level"].isin(filters["levels"])
    if filters["not_sold_days"] is not None:
        mask &= (
            df["days_since_last_sold"].fillna(float("inf")) >= filters["not_sold_days"]
        )
    return df[mask]


def show_low_stock_warning(df: pd.DataFrame) -> None:
    """Warn about products that are low or out of stock."""
    low = df[df["stock_level"].isin(["low", "out_of_stock"])]
    if not low.empty:
        names = ", ".join(low["product_name"].fillna(low["product_id"]))
        st.warning(f"{len(low)} product(s) low or out of stock: {names}")


def show_stock_table(df: pd.DataFrame) -> None:
    table = df[list(TABLE_COLUMNS)].rename(columns=TABLE_COLUMNS)
    table["Stock level"] = df["stock_level"].map(lambda level: STOCK_LEVELS[level][0])
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Last sold": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm")
        },
    )


def show_stock_level_chart(df: pd.DataFrame) -> None:
    """Bar chart with the number of products per stock level, all levels shown."""
    counts = (
        df["stock_level"]
        .value_counts()
        .reindex(list(STOCK_LEVELS), fill_value=0)
        .rename_axis("stock_level")
        .reset_index(name="products")
    )
    counts["label"] = counts["stock_level"].map(lambda level: STOCK_LEVELS[level][0])

    chart = (
        alt.Chart(counts)
        .mark_bar()
        .encode(
            x=alt.X(
                "label:N",
                sort=[label for label, _ in STOCK_LEVELS.values()],
                title=None,
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y("products:Q", title="Products", axis=alt.Axis(tickMinStep=1)),
            color=alt.Color(
                "label:N",
                scale=alt.Scale(
                    domain=[label for label, _ in STOCK_LEVELS.values()],
                    range=[colour for _, colour in STOCK_LEVELS.values()],
                ),
                legend=None,
            ),
            tooltip=["label", "products"],
        )
    )
    st.subheader("Products per stock level")
    st.altair_chart(chart, width="stretch")
