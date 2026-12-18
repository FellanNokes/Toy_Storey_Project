with products as (
    select * from {{ ref('dim_product') }}
),

inventory as (
    select * from {{ ref('fct_inventory_snapshot') }}
    where snapshot_timestamp = (
        select max(snapshot_timestamp)
        from {{ ref('fct_inventory_snapshot') }}
    )
),

sales_and_returns as (
    select * from {{ ref('fct_sales') }}
)

select
    p.product_id,
    p.product_name,
    p.category,
    p.brand,
    year(s.transaction_timestamp) as year,
    coalesce(i.quantity_on_hand, 0) as quantity_on_hand,
    coalesce(i.quantity_on_order, 0) as quantity_on_order,
    coalesce(i.reorder_point, p.reorder_point, 0) as reorder_point,
    i.last_sold_at,
    i.last_restocked_at,
    coalesce(sum(case when lower(s.transaction_type) = 'return' then abs(s.quantity) else 0 end), 0) as amount_returns,
    coalesce(sum(case when lower(s.transaction_type) = 'return' then abs(s.line_total) else 0 end), 0) as return_loss,
    coalesce(sum(case when lower(s.transaction_type) = 'sale' then abs(s.quantity) else 0 end), 0) as total_sold_qty
from products p
left join inventory i
    on p.product_id = i.product_id
left join sales_and_returns s
    on p.product_id = upper(trim(s.product_id))
group by all
