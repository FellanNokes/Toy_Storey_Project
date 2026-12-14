with sales AS (
    select * from {{ ref('fct_sales') }}),
items AS (
    select product_id, unit_cost
    from {{ ref('fct_inventory_snapshot') }} 
    qualify row_number() over (partition by product_id order by snapshot_timestamp desc) = 1),
date AS (
    select * from {{ ref('dim_date') }}),


select
    d.year,
    d.month,
    sum(s.line_total) AS revenue,
    sum(abs(s.quantity) * i.unit_cost) AS cost,
    sum(s.line_total) - sum(abs(s.quantity) * i.unit_cost) AS profit,
    sum(CASE WHEN s.transaction_type = 'return' 
        THEN abs(s.quantity) * i.unit_cost ELSE 0 END) AS loss_in_returns,
    CASE 
        WHEN d.month <= 3 THEN 'first_quarter'
        WHEN d.month <= 6 THEN 'second_quarter'
        WHEN d.month <= 9 THEN 'third_quarter'
        WHEN d.month <= 12 THEN 'fourth_quarter'
        ELSE 'unknown'
    END AS quarter
from sales s
left join date d on s.date_id = d.date_id
left join items i on s.product_id = i.product_id
group by
    d.month,
    d.year,
    CASE 
        WHEN d.month <= 3 THEN 'first_quarter'
        WHEN d.month <= 6 THEN 'second_quarter'
        WHEN d.month <= 9 THEN 'third_quarter'
        WHEN d.month <= 12 THEN 'fourth_quarter'
        ELSE 'unknown'
    END

