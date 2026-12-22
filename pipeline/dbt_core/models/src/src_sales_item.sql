with stg_sales as (select * from {{ source('sales_items_data', 'sales__items') }})

select
    line_number,
    case
        when regexp_like(upper(trim(product_id)), '^PRD[_-]?99999$') then 'unknown'
        when regexp_like(upper(trim(product_id)), '^PRD[_-]?[0-9]+$')
        then 'PRD-' || regexp_substr(upper(trim(product_id)), '[0-9]+')
        else upper(trim(product_id))
    end as product_id,
    quantity,
    coalesce(
        unit_price,
        try_to_double(regexp_replace(replace(
            {{ optional_column(source('sales_items_data', 'sales__items'), 'unit_price__v_text') }},
            ',', '.'), '[^0-9.]', ''))
    ) as unit_price,
    discount_amount,
    vat_rate,
    line_total,
    _dlt_parent_id,
    _dlt_id
from stg_sales
