import streamlit as st
from pathlib import Path
from api_client import get_result

@st.cache_data
def get_data():
    return get_result()

df = get_data()

