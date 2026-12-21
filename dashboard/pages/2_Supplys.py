import streamlit as st
from assets.functions.supply import (
    apply_filters,
    show_filters,
    show_header,
    show_kpis,
    show_supply_table,
)

from data import load_supply

supply = load_supply()

show_header()
kpi_slot = st.container()

filters = show_filters(supply)
filtered = apply_filters(supply, filters)

with kpi_slot:
    show_kpis(filtered)

show_supply_table(filtered)
