from fastapi import APIRouter

from backend.db import mart, query
from backend.schemas import BestWorstSold, SupplyOverview

router = APIRouter(prefix="/supply", tags=["supply"])


@router.get("", response_model=list[SupplyOverview])
def get_supply_overview(
    category: str | None = None,
    brand: str | None = None,
    year: int | None = None,
):
    sql = f"""
        select
            product_id,
            product_name,
            category,
            brand,
            year,
            quantity_on_hand,
            quantity_on_order,
            reorder_point,
            last_sold_at,
            last_restocked_at,
            amount_returns,
            return_loss,
            total_sold_qty
        from {mart("mart_supply1")}
        where 1=1
    """
    params = []

    if category:
        sql += " and category = ?"
        params.append(category)

    if brand:
        sql += " and brand = ?"
        params.append(brand)

    if year:
        sql += " and year = ?"
        params.append(year)

    return query(sql, params)


@router.get("/best_worst_sold", response_model=list[BestWorstSold])
def get_best_worst_sold():
    """Best and worst sold products."""
    sql = f"""
        select
            product_id,
            product_name,
            category,
            brand,
            year,
            month,
            quarter,
            last_restocked_at,
            amount_sold,
            revenue,
            sold_last_month,
            sold_prev_month
        from {mart("mart_supply2")}
    """
    return query(sql)
