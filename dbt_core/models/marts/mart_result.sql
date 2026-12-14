with sales AS (select * from {{ ref('fct_sales') }}),
date AS (select * from {{ ref('dim_date') }}),

transactions as (
    select
        transaction_id,
        date_id,
        transaction_timestamp,
        transaction_type,
        payment_method,
        customer_id,
        sum(line_total) as total_amount
    from sales
    group by
        transaction_id,
        date_id,
        transaction_timestamp,
        transaction_type,
        payment_method,
        customer_id
)

select
    t.transaction_type,
    t.total_amount,
     AS revenue,
     AS cost,
     AS profit,
    d.year,
    CASE 
        WHEN d.month <= 3 THEN 'first_quarter'
        WHEN d.month <= 6 THEN 'second_quarter'
        WHEN d.month <= 9 THEN 'third_quarter'
        WHEN d.month <= 12 THEN 'fourth_quarter'
        ELSE 'unknown'
    END AS quarter,
    d.month,
from transactions t
left join date d on t.date_id = d.date_id
group by
    d.month,

