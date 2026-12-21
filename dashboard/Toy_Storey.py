import streamlit as st

st.set_page_config(page_title="Toy Storey", layout="wide")


def layout_home_page():
    st.title("Toy Storey Dashboard")
    st.info(
        body="""
    **What can you find here?**

    This dashboard shows you the sales, returns, stock levels, incoming deliveries and the result of the store.
    """
    )


pg = st.navigation(
    [
        st.Page(layout_home_page, title="Home", default=True),
        st.Page("pages/2_Supplys.py", title="Supplys"),
        st.Page("pages/1_Stock_level.py", title="Inventory"),
        st.Page("pages/5_Result.py", title="Result"),
        st.Page("pages/4_Storeworker.py", title="Storeworker"),
    ]
)

pg.run()
