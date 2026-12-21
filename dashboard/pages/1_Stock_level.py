from assets.functions.stocklevel import (
    apply_filters,
    show_filters,
    show_header,
    show_low_stock_warning,
    show_stock_level_chart,
    show_stock_table,
)

from data import load_stocklevel

stocklevel = load_stocklevel()

show_header()
filters = show_filters(stocklevel)
filtered = apply_filters(stocklevel, filters)

show_stock_table(filtered)
show_low_stock_warning(filtered)
show_stock_level_chart(filtered)
