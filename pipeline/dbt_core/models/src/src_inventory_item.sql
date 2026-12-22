with stg_inventory_items as (
    select * from {{ source('inventory_items_data', 'inventory__items') }}
),

cleaned as (
    select
        case
            when regexp_like(upper(trim(product_id)), '^PRD[_-]?[0-9]+$')
            then 'PRD-' || regexp_substr(upper(trim(product_id)), '[0-9]+')
            else upper(trim(product_id))
        end as product_id,
        location as shelf_location,
        round(coalesce(
            quantity_on_hand,
            try_to_double(regexp_replace(replace(
                {{ optional_column(source('inventory_items_data', 'inventory__items'), 'quantity_on_hand__v_text') }},
                ',', '.'), '[^0-9.-]', ''))
        ))::int as quantity_on_hand,
        round(quantity_reserved)::int as raw_quantity_reserved,
        round(coalesce(
            quantity_available,
            try_to_double(regexp_replace(replace(
                {{ optional_column(source('inventory_items_data', 'inventory__items'), 'quantity_available__v_text') }},
                ',', '.'), '[^0-9.-]', ''))
        ))::int as quantity_available,
        coalesce(round(quantity_on_order)::int, 0) as quantity_on_order,
        reorder_point,
        regexp_replace(lower(trim(stock_status)), '[- ]+', '_') as stock_status,
        last_sold_at,
        last_restocked_at,
        last_ordered_at,
        unit_cost,
        unit_price,
        _dlt_parent_id
    from stg_inventory_items
)

select
    product_id,
    shelf_location,
    quantity_on_hand,
    coalesce(raw_quantity_reserved, quantity_on_hand - quantity_available, 0) as quantity_reserved,
    quantity_available,
    quantity_on_order,
    reorder_point,
    stock_status,
    last_sold_at,
    last_restocked_at,
    last_ordered_at,
    unit_cost,
    unit_price,
    _dlt_parent_id
from cleaned
