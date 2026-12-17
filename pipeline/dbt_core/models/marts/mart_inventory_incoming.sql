with inventory AS (select * from {{ ref('fct_inventory_snapshot') }}
    qualify row_number() over (partition by product_id order by snapshot_timestamp desc) = 1
),
products as (select * from {{ ref('dim_product') }}),

joined as (
    select
        i.product_id,
        p.product_name,
        p.category,
        p.brand,
        i.quantity_on_hand,
        i.quantity_on_order,
        i.last_ordered_at,
        i.last_sold_at,
        i.unit_cost,
        i.reorder_point
    from inventory i
    left join products p on i.product_id = p.product_id
    where i.quantity_on_order > 0
)

select 
    product_id,
    product_name,
    category,
    brand,
    quantity_on_hand,
    quantity_on_order,
    last_ordered_at,
    last_sold_at,
    quantity_on_order * unit_cost as line_cost,

    -- KPI:s using windows function (show total on every row)
    count(distinct product_id) over () as amount_diff_products,
    count(distinct brand) over () as amount_diff_brands,
    sum(quantity_on_order) over () as total_prod_amount,
    sum(quantity_on_order * unit_cost) over () as cost_inc_deliveries,

    -- Lowstock-flag, use or not?
    case when quantity_on_hand < reorder_point then true else false end as is_lowstock
from joined