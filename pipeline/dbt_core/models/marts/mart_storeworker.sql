with inventory as (
    select
        upper(trim(product_id)) as product_id,
        shelf_location,
        unit_price,
        coalesce(quantity_available, 0) as quantity_available
    from {{ ref('fct_inventory_snapshot') }}
    qualify row_number() over (
        partition by upper(trim(product_id))
        order by snapshot_timestamp desc
    ) = 1
),

products as (
    select
        upper(trim(product_id)) as product_id,
        product_name,
        category,
        brand,
        age_group,
        age_min,
        age_max
    from {{ ref('dim_product') }}
)

select
    coalesce(p.product_name, 'Unknown') as product_name,
    coalesce(p.category, 'Unknown') as category,
    coalesce(p.brand, 'Unknown') as brand,
    coalesce(p.age_group, 'Unknown') as age_group,
    coalesce(p.age_min, 0) as age_min,
    coalesce(p.age_max, 99) as age_max,
    i.unit_price,
    coalesce(i.shelf_location, 'Unknown') as shelf_location,
    i.quantity_available
from inventory i
left join products p
    on i.product_id = p.product_id
order by
    category,
    brand,
    product_name
