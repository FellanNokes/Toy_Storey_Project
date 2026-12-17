import streamlit as st
from api_client import get_supply

st.title("Supply & Returns Overview")
st.info("Monitor product returns, return loss, and current inventory levels across categories and brands.")


@st.cache_data(ttl=60)
def load_supply_data():
    return get_supply()


try:
    df = load_supply_data()
except Exception as e:
    st.error(f"Could not connect to the API: {e}")
    st.stop()

if df.empty:
    st.warning("No supply data available.")
    st.stop()

# --- Filters ---
col_cat, col_brand, col_sort = st.columns([2, 2, 1])

with col_cat:
    categories = ["All"] + sorted(df["category"].dropna().unique().tolist())
    selected_category = st.selectbox("Category", categories)

with col_brand:
    brands = ["All"] + sorted(df["brand"].dropna().unique().tolist())
    selected_brand = st.selectbox("Brand", brands)

with col_sort:
    st.write("")  # Align checkbox vertically with selectboxes
    st.write("")
    most_returns = st.checkbox("Most returns")

filtered_df = df.copy()
if selected_category != "All":
    filtered_df = filtered_df[filtered_df["category"] == selected_category]
if selected_brand != "All":
    filtered_df = filtered_df[filtered_df["brand"] == selected_brand]

if most_returns:
    filtered_df = filtered_df.sort_values(by="amount_returns", ascending=False)

# --- KPI Cards (recalculated dynamically on filtered data) ---
total_returns = int(filtered_df["amount_returns"].sum())
total_return_loss = float(filtered_df["return_loss"].sum())
total_sold = int(filtered_df["total_sold_qty"].sum())
return_pct = (total_returns / total_sold * 100) if total_sold > 0 else 0.0

kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric("Amount Returns", f"{total_returns:,}")
kpi2.metric("Return Loss", f"{total_return_loss:,.2f} SEK")
kpi3.metric("Return %", f"{return_pct:.2f}%")

# --- Table ---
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
    filtered_df[display_columns],
    use_container_width=True,
    hide_index=True,
    column_config={
        "product_name": "Product",
        "brand": "Brand",
        "quantity_on_hand": "Qty Hand",
        "quantity_on_order": "Qty Order",
        "amount_returns": "Amount Returns",
        "last_sold_at": st.column_config.DatetimeColumn("Last Sold At", format="YYYY-MM-DD HH:mm"),
        "last_restocked_at": st.column_config.DatetimeColumn("Last Restock At", format="YYYY-MM-DD HH:mm"),
        "reorder_point": "Reorder Point",
    },
)