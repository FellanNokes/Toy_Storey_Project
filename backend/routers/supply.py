from fastapi import APIRouter

from backend.db import mart, query
from backend.schemas import SupplyOverview

router = APIRouter(prefix="/supply", tags=["supply"])


@router.get("/", response_model=list[SupplyOverview])
def get_supply_overview(
    category: str | None = None,
    brand: str | None = None,
):
    sql = f"""
        select
            product_id,
            product_name,
            category,
            brand,
            quantity_on_hand,
            quantity_on_order,
            reorder_point,
            last_sold_at,
            last_restocked_at,
            amount_returns,
            return_loss,
            total_sold_qty
        from {mart('mart_supply1')}
        where 1=1
    """
    params = []

    if category:
        sql += " and category = %s"
        params.append(category)

    if brand:
        sql += " and brand = %s"
        params.append(brand)

    return query(sql, params)