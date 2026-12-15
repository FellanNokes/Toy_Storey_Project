from fastapi import APIRouter

from backend.db import mart, query
from backend.schemas import ProductPerformance

router = APIRouter(prefix="/result", tags=["result"])


@router.get("", response_model=list[ProductPerformance])
def get_result():
    """Result of revenue, cost and profit."""
    sql = f"""
        select *
        from {mart('mart_result')}
        order by year asc, month asc
    """
    return query(sql)