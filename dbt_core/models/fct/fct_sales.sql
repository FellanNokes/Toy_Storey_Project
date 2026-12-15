with sales AS (select * from {{ ref('src_sales') }}),
items AS (select * from {{ ref('src_sales_item') }})

select
    s.transaction_id,
    i.line_number,
    convert_timezone('Europe/Stockholm', s.transaction_timestamp) as transaction_timestamp,
    {{ dbt_utils.generate_surrogate_key(["to_char(convert_timezone('Europe/Stockholm', s.transaction_timestamp)::date, 'YYYY-MM-DD')"]) }} as date_id,
    s.store_id,
    upper(trim(i.product_id)) as product_id,
    s.customer_id,
    s.employee_id,
    s.campaign_code,
    s.register_id,
    s.payment_method,
    s.transaction_type,
    s.currency,
    i.quantity,
    i.unit_price,
    i.discount_amount,
    i.vat_rate,
    s.vat_amount,
    i.line_total
from items i
left join sales s on i._dlt_parent_id = s._dlt_id
