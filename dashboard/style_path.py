from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent


def style_path():
    css_file = BASE_DIR / "assets" / "style" / "style.css"
    st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
