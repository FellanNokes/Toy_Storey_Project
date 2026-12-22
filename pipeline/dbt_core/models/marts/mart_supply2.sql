with products as (
    select * from {{ ref('dim_product') }}
),

inventory as (
    select * from {{ ref('fct_inventory_snapshot') }}
    where snapshot_timestamp = (
        select max(snapshot_timestamp)
        from {{ ref('fct_inventory_snapshot') }}
    )
),

sales as (
    select * from {{ ref('fct_sales') }}
),

latest_month as (
    select date_trunc('month', max(transaction_timestamp)) as month_start
    from sales
)

select
    p.product_id,
    p.product_name,
    p.category,
    p.brand,
    year(s.transaction_timestamp) as year,
    case
        when month(s.transaction_timestamp) <= 3 then 'first_quarter'
        when month(s.transaction_timestamp) <= 6 then 'second_quarter'
        when month(s.transaction_timestamp) <= 9 then 'third_quarter'
        when month(s.transaction_timestamp) <= 12 then 'fourth_quarter'
        else 'unknown'
    end as quarter,
    month(s.transaction_timestamp) as month,
    i.last_restocked_at,
    coalesce(sum(case when lower(s.transaction_type) = 'sale' then abs(s.quantity) else 0 end), 0) as amount_sold,
    round(coalesce(sum(case when lower(s.transaction_type) = 'sale' then s.line_total else 0 end), 0), 2) as revenue,
    cast(coalesce(sum(case
        when lower(s.transaction_type) = 'sale'
            and date_trunc('month', s.transaction_timestamp) = lm.month_start
        then abs(s.quantity) else 0
    end), 0) as int) as sold_last_month,
    cast(coalesce(sum(case
        when lower(s.transaction_type) = 'sale'
            and date_trunc('month', s.transaction_timestamp) = dateadd(month, -1, lm.month_start)
        then abs(s.quantity) else 0
    end), 0) as int) as sold_prev_month
from products p
cross join latest_month lm
left join inventory i
    on p.product_id = i.product_id
left join sales s
    on p.product_id = upper(trim(s.product_id))
group by all
