import streamlit as st

from assets.functions.landing_page import layout_home_page
from style_path import style_path

st.set_page_config(page_title="Toy Storey", layout="wide")

pg = st.navigation(
    [
        st.Page(layout_home_page, title="Home", default=True),
        st.Page("pages/2_Supplys.py", title="Supplys", url_path="Supplys"),
        st.Page("pages/1_Stock_level.py", title="Inventory", url_path="Stock_level"),
        st.Page("pages/5_Result.py", title="Result", url_path="Result"),
        st.Page("pages/4_Storeworker.py", title="Storeworker", url_path="Storeworker"),
    ]
)

style_path()
pg.run()
