with stg_sales as (select * from {{ source('sales_data', 'sales') }}),

parsed as (
    select
        *,
        -- Normal case from the register: ISO 8601 with a time zone offset
        try_to_timestamp_tz(transaction_timestamp, 'YYYY-MM-DD"T"HH24:MI:SSTZH:TZM') as ts_with_offset,
        -- No offset: Stockholm local time, in one of the other formats the registers send
        coalesce(
            try_to_timestamp_ntz(transaction_timestamp, 'YYYY-MM-DD"T"HH24:MI:SS'),
            try_to_timestamp_ntz(transaction_timestamp, 'YYYY-MM-DD HH24:MI:SS'),
            try_to_timestamp_ntz(transaction_timestamp, 'YYYYMMDD"T"HH24MISS'),
            try_to_timestamp_ntz(transaction_timestamp, 'DD/MM/YYYY HH24:MI')
        ) as ts_local
    from stg_sales
)

select
    transaction_id,
    coalesce(
        ts_with_offset,
        -- Build the timestamp in Stockholm time, not the session's time zone
        timestamp_tz_from_parts(
            year(ts_local), month(ts_local), day(ts_local),
            hour(ts_local), minute(ts_local), second(ts_local),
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
