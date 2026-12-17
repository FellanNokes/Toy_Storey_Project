with inventory as (select * from {{ ref('src_inventory') }}),
items as (select * from {{ ref('src_inventory_item') }}),

converted as (
    select
        h.snapshot_id,
        upper(trim(i.product_id)) as product_id,
        convert_timezone('Europe/Stockholm', h.snapshot_timestamp) as snapshot_timestamp,
        convert_timezone('Europe/Stockholm', i.last_sold_at) as last_sold_at,
        convert_timezone('Europe/Stockholm', i.last_restocked_at) as last_restocked_at,
        h.store_id,
        i.shelf_location,
        i.stock_status,
        i.quantity_on_hand,
        i.quantity_reserved,
        i.quantity_available,
        i.quantity_on_order,
        i.reorder_point,
        i.last_order_date,
        i.unit_cost,
        i.unit_price
    from items i
    left join inventory h on i._dlt_parent_id = h._dlt_id
)

select
    snapshot_id,
    product_id,
    snapshot_timestamp,
    snapshot_timestamp::date as snapshot_date,
    {{ dbt_utils.generate_surrogate_key(["to_char(snapshot_timestamp::date, 'YYYY-MM-DD')"]) }} as date_id,
    store_id,
    shelf_location,
    stock_status,
    last_sold_at,
    last_restocked_at,
    quantity_on_hand,
    quantity_reserved,
    quantity_available,
    quantity_on_order,
    reorder_point,
    convert_timezone('Europe/Stockholm', last_ordered_at) as last_ordered_at,
    unit_cost,
    unit_price,
    quantity_on_hand * unit_cost as inventory_value
from converted




