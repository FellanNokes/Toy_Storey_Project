with stg_sales as (select * from {{ source('sales_data', 'sales') }})

select
    transaction_id,
    coalesce(
        transaction_timestamp,
        try_to_timestamp_tz(transaction_timestamp__v_text, 'DD/MM/YYYY HH24:MI')
        ) as transaction_timestamp,
    store_id,
    customer_id,
    coalesce(employee_id, 'unknown') as employee_id,
    campaign_code,
    coalesce(register_id, 'unknown') as register_id,
    case
        when lower(trim(payment_method)) in ('card', 'kort', 'credit card') then 'card'
        when lower(trim(payment_method)) in ('cash', 'kontant') then 'cash'
        when lower(trim(payment_method)) = 'swish' then 'swish'
        else 'unknown'
    end as payment_method,
    transaction_type,
    case
        when upper(trim(currency)) in ('SEK', 'KR') or currency is null then 'SEK'
        else upper(trim(currency))
    end as currency,
    subtotal,
    vat_amount,
    _dlt_id
from stg_sales
