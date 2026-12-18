import pandas as pd
import streamlit as st


def show_header() -> None:
    st.title("Storeworker Inventory Lookup")
    st.info(
        "Search by product, brand, or category to quickly check current "
        "stock levels, shelf locations, pricing, and recommended ages."
    )

def _filter_base(
    df: pd.DataFrame,
    search_query: str,
    in_stock_only: bool,
    child_age: int | None,
) -> pd.DataFrame:
    """Apply search, stock, and age filters before building filter options."""
    filtered = df.copy()

    if search_query:
        search_mask = (
            filtered["product_name"]
            .fillna("")
            .str.contains(search_query, case=False, regex=False)
            | filtered["brand"]
            .fillna("")
            .str.contains(search_query, case=False, regex=False)
            | filtered["category"]
            .fillna("")
            .str.contains(search_query, case=False, regex=False)
        )
        filtered = filtered[search_mask]

    if in_stock_only:
        filtered = filtered[filtered["quantity_available"] > 0]

    # Check against None so age 0 still works
    if child_age is not None:
        filtered = filtered[
            (filtered["age_min"] <= child_age) & (filtered["age_max"] >= child_age)
        ]

    return filtered


def show_filters(df: pd.DataFrame) -> dict:
    with st.container(border=True):
        search_col, age_col, stock_col = st.columns(
            [0.55, 0.25, 0.20], vertical_alignment="bottom"
        )

        with search_col:
            search_query = st.text_input(
                "Search product, brand, or category",
                placeholder="e.g. LEGO, Byggklossar, Pussel...",
            ).strip()

        with age_col:
            child_age = st.number_input(
                "Child's age (optional)",
                min_value=0,
                max_value=99,
                value=None,
                step=1,
                placeholder="Enter age...",
            )

        with stock_col:
            in_stock_only = st.checkbox("In stock only", value=False)

        # Narrow down selectable Category and Brand options from the current search
        base_df = _filter_base(df, search_query, in_stock_only, child_age)
        base_categories = sorted(base_df["category"].dropna().unique().tolist())
        base_brands = sorted(base_df["brand"].dropna().unique().tolist())

        # Remove previously selected values that no longer exist in base_df
        if "sw_categories" in st.session_state:
            st.session_state["sw_categories"] = [
                c for c in st.session_state["sw_categories"] if c in base_categories
            ]
        if "sw_brands" in st.session_state:
            st.session_state["sw_brands"] = [
                b for b in st.session_state["sw_brands"] if b in base_brands
            ]

        current_brands = st.session_state.get("sw_brands", [])

        # Category options react to selected brands
        if current_brands:
            cat_pool = base_df[base_df["brand"].isin(current_brands)]
            available_categories = sorted(cat_pool["category"].dropna().unique().tolist())
        else:
            available_categories = base_categories

        if "sw_categories" in st.session_state:
            st.session_state["sw_categories"] = [
                c for c in st.session_state["sw_categories"] if c in available_categories
            ]

        col_cat, col_brand = st.columns(2)

        with col_cat:
            selected_categories = st.multiselect(
                "Category",
                options=available_categories,
                key="sw_categories",
            )

        # Brand options react to selected categories
        if selected_categories:
            brand_pool = base_df[base_df["category"].isin(selected_categories)]
            available_brands = sorted(brand_pool["brand"].dropna().unique().tolist())
        else:
            available_brands = base_brands

        if "sw_brands" in st.session_state:
            st.session_state["sw_brands"] = [
                b for b in st.session_state["sw_brands"] if b in available_brands
            ]

        with col_brand:
            selected_brands = st.multiselect(
                "Brand",
                options=available_brands,
                key="sw_brands",
            )

    return {
        "search_query": search_query,
        "in_stock_only": in_stock_only,
        "categories": selected_categories,
        "brands": selected_brands,
        "child_age": child_age,
    }


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    filtered = _filter_base(
        df,
        filters["search_query"],
        filters["in_stock_only"],
        filters["child_age"],
    )

    if filters["categories"]:
        filtered = filtered[filtered["category"].isin(filters["categories"])]

    if filters["brands"]:
        filtered = filtered[filtered["brand"].isin(filters["brands"])]

    return filtered


def show_kpis(df: pd.DataFrame) -> None:
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.metric("Matching Products", len(df))

    with col2:
        with st.container(border=True):
            st.metric("Total Units in Stock", int(df["quantity_available"].sum()))

    with col3:
        with st.container(border=True):
            out_of_stock = int((df["quantity_available"] == 0).sum())
            st.metric("Out of Stock", out_of_stock)


def show_inventory_table(df: pd.DataFrame) -> None:
    if df.empty:
        st.warning("No products match your search or filters.")
        return

    display_columns = [
        "product_name",
        "category",
        "brand",
        "age_group",
        "unit_price",
        "shelf_location",
        "quantity_available",
    ]

    st.caption(f"Showing {len(df)} products")
    st.dataframe(
        df[display_columns],
        use_container_width=True,
        hide_index=True,
        column_config={
            "product_name": "Product",
            "category": "Category",
            "brand": "Brand",
            "age_group": "Age Group",
            "unit_price": st.column_config.NumberColumn("Price", format="%.0f kr"),
            "shelf_location": "Location",
            "quantity_available": st.column_config.NumberColumn(
                "In Stock", format="%d pcs"
            ),
        },
    )