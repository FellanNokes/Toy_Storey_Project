with inventory AS (select * from {{ ref('fct_inventory_snapshot') }}
    qualify row_number() over (partition by product_id order by snapshot_timestamp desc) = 1
),
products as (select * from {{ ref('dim_product') }})

select
    count(distinct i.product_id) as amount_diff_products,
    p.product_name,
    p.category,
    p.brand,
    count(distinct p.brand) as amount_diff_brands,
    i.quantity_on_hand,
    i.quantity_on_order,
    sum(i.quantity_on_order) as total_units_ordered,
    SUM(i.quantity_on_order * i.unit_cost) AS total_cost,
    i.last_order_date 
    i.snapshot_date
from inventory i
left join products p on i.product_id = p.product_id
