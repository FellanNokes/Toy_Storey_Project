from fastapi import APIRouter

from backend.db import mart, query
from backend.schemas import Incoming, StockLevelItem

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("/stocklevel", response_model=list[StockLevelItem])
def get_stocklevel():
    """Latest stock level per product."""
    sql = f"""
        select product_id, product_name, category, brand, shelf_location,
               quantity_on_hand, quantity_reserved, quantity_available, quantity_on_order,
               reorder_point, stock_level, last_sold_at, last_restocked_at,
               days_since_last_sold, snapshot_date
        from {mart("mart_inventory_stocklevel")}
        order by quantity_available
    """
    return query(sql)


@router.get("/incoming", response_model=list[Incoming])
def get_incoming():
    """Incoming deliveries."""
    sql = f"""
        select product_id, product_name, category, brand, quantity_on_order,
               quantity_on_hand, last_ordered_at, line_cost, amount_diff_products,
               amount_diff_brands, total_prod_amount, cost_inc_deliveries
        from {mart("mart_inventory_incoming")}
        order by product_name
    """
    return query(sql)
