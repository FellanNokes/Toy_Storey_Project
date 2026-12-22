import base64
from pathlib import Path

import streamlit as st

ASSETS_PATH = Path(__file__).parent.parent / "images"


def get_image_as_base64(file_path: Path) -> str:
    with open(file_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()


def clickable_image(image_path: Path, link_target: str) -> None:
    img_base64 = get_image_as_base64(image_path)
    html = f"""
        <a href="{link_target}" target="_self">
            <img src="data:image/jpeg;base64,{img_base64}" style="width:100%; border-radius:10px;">
        </a>
    """
    st.markdown(html, unsafe_allow_html=True)


def layout_home_page() -> None:
    st.title("Toy Storey Dashboard")
    st.info(
        body=(
            "This portal brings together all store dashboards—covering sales, returns, "
            "stock levels, incoming deliveries, and financial results—in one place.\n\n"
            "Note: In a production environment, each role (CEO, Sales Manager, "
            "Inventory Manager, and Storeworker) would only have access to their own "
            "dedicated views through role-based access control. For demonstration purposes, "
            "all views are gathered here so you can freely explore each perspective below."
        )
    )

    st.divider()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        clickable_image(ASSETS_PATH / "ceo.jpeg", "Result")
    with col2:
        clickable_image(ASSETS_PATH / "sales.jpeg", "Supplys")
    with col3:
        clickable_image(ASSETS_PATH / "inventory.jpeg", "Stock_level")
    with col4:
        clickable_image(ASSETS_PATH / "worker.jpeg", "Storeworker")
