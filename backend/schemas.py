from datetime import date, datetime

from pydantic import BaseModel


class DailyRevenue(BaseModel):
    date: date
    revenue: float
    transactions: int
    items_sold: int


class ProductPerformance(BaseModel):
    product_id: str
    product_name: str
    category: str
    units_sold: int
    revenue: float


class Sale(BaseModel):
    day: int
    month: int
    year: int
    day_of_week: int | str
    date: date
    total_amount: float
    payment_method: str
    transaction_type: str
    transaction_timestamp: datetime
    customer_id: str | None = None


class Storeworker(BaseModel):
    product_name: str
    category: str
    brand: str
    age_group: str
    age_min: int
    age_max: int
    unit_price: int
    shelf_location: str
    quantity_available: int


class StockLevelItem(BaseModel):
    product_id: str
    product_name: str | None = None
    category: str | None = None
    brand: str | None = None
    shelf_location: str | None = None
    quantity_on_hand: int
    quantity_reserved: int
    quantity_available: int
    quantity_on_order: int
    reorder_point: int
    stock_level: str
    last_sold_at: datetime | None = None
    last_restocked_at: datetime | None = None
    days_since_last_sold: int | None = None
    snapshot_date: date


class Result(BaseModel):
    year: int
    month: int
    quarter: str
    revenue: float
    cost: float
    profit: float
    loss_in_returns: float


class SupplyOverview(BaseModel):
    product_id: str
    product_name: str
    category: str
    brand: str
    year: int | None = None
    quantity_on_hand: int
    quantity_on_order: int
    reorder_point: int
    last_sold_at: datetime | None = None
    last_restocked_at: datetime | None = None
    amount_returns: int
    return_loss: float
    total_sold_qty: int


class Incoming(BaseModel):
    product_id: str
    product_name: str
    category: str
    brand: str
    quantity_on_hand: int
    quantity_on_order: int
    last_ordered_at: datetime | None
    line_cost: float
    amount_diff_products: int
    amount_diff_brands: int
    total_prod_amount: float
    cost_inc_deliveries: float


class BestWorstSold(BaseModel):
    product_id: str
    product_name: str
    category: str
    brand: str
    year: int | None = None
    month: int | None = None
    quarter: str | None = None
    last_restocked_at: datetime | None = None
    amount_sold: int
    revenue: float
    sold_last_month: int
    sold_prev_month: int
