with inventory as (
    select *
    from {{ ref('fct_inventory_snapshot') }}
    qualify row_number() over (partition by product_id order by snapshot_timestamp desc) = 1
),
products as (select * from {{ ref('dim_product') }})

select
    i.product_id,
    p.product_name,
    p.category,
    p.brand,
    i.shelf_location,
    i.quantity_on_hand,
    i.quantity_reserved,
    i.quantity_available,
    i.quantity_on_order,
    i.reorder_point,
    case
        when i.quantity_on_hand <= 0 then 'out_of_stock'
        when i.quantity_available <= i.reorder_point then 'low'
        when i.quantity_available <= i.reorder_point * {{ var('high_stock_factor') }} then 'good'
        else 'high'
    end as stock_level,
    i.last_sold_at,
    i.last_restocked_at,
    datediff('day', i.last_sold_at::date, i.snapshot_date) as days_since_last_sold,
    i.snapshot_date
from inventory i
left join products p on i.product_id = p.product_id
