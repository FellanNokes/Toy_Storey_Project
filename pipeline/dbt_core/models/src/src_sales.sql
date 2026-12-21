with stg_sales as (select * from {{ source('sales_data', 'sales') }}),

parsed as (
    select
        *,
        -- Text timestamps have no time zone. They are Stockholm local time, not the session's time zone.
        try_to_timestamp_ntz(
            {{ optional_column(source('sales_data', 'sales'), 'transaction_timestamp__v_text') }},
            'DD/MM/YYYY HH24:MI'
        ) as text_timestamp_local
    from stg_sales
)

select
    transaction_id,
    coalesce(
        transaction_timestamp,
        timestamp_tz_from_parts(
            year(text_timestamp_local), month(text_timestamp_local), day(text_timestamp_local),
            hour(text_timestamp_local), minute(text_timestamp_local), second(text_timestamp_local),
            0, 'Europe/Stockholm'
        )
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
from parsed
