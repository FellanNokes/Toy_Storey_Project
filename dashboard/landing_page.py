# Homepage
import streamlit as st
from pathlib import Path
import base64

ASSETS_PATH = Path(__file__).parent / "assets" / "images"

import base64
import streamlit as st
from pathlib import Path

def get_image_as_base64(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

def clickable_image(image_path, link_target):
    img_base64 = get_image_as_base64(image_path)
    html = f'''
        <a href="{link_target}" target="_self">
            <img src="data:image/png;base64,{img_base64}" style="width:100%; border-radius:10px;">
        </a>
    '''
    st.markdown(html, unsafe_allow_html=True)

def layout_home_page():
    st.title("Welcome to Flight Punctuality Analytics")
    st.info(body="""
    **Departures Overview**

    This dashboard provides a comprehensive snapshot of flight departures across Swedish airports, focusing on punctuality and delays. 
    Click on the links below to dive deeper into each respective area.
    """)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        clickable_image(ASSETS_PATH / "ceo.jpeg", "Result")

    with col2:
        clickable_image(ASSETS_PATH / "sales.jpeg", "Supplys")

    st.write("")

    col3, col4 = st.columns(2)

    with col3:
        clickable_image(ASSETS_PATH / "inventory.jpeg", "Stock_level")

    with col4:
        clickable_image(ASSETS_PATH / "worker.jpeg", "Storeworker")

if __name__ == "__main__":
    st.set_page_config(page_title="Toy Storey", layout="wide")
    layout_home_page()