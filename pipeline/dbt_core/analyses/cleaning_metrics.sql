-- Key numbers used to compare a clean and a dirty pipeline run.
-- Equal numbers mean the cleaning gives the same result as clean data.
with sales as (select * from {{ ref('fct_sales') }}),
inventory as (select * from {{ ref('fct_inventory_snapshot') }})

-- Volume: nothing lost or duplicated
select 'sales_rows' as metric, count(*)::varchar as value from sales
union all select 'receipts', count(distinct transaction_id)::varchar from sales
union all select 'revenue', round(sum(line_total), 2)::varchar from sales
union all select 'sold_quantity', sum(quantity)::varchar from sales
union all select 'inventory_rows', count(*)::varchar from inventory

-- Columns the cleaning touches
union all select 'unknown_products', count_if(lower(product_id) = 'unknown')::varchar from sales
union all select 'unit_price_x_quantity', round(sum(unit_price * quantity), 2)::varchar from sales
union all select 'unknown_payment_method', count_if(payment_method = 'unknown')::varchar from sales
union all select 'unknown_employee', count_if(employee_id = 'unknown')::varchar from sales
union all select 'receipts_per_date_fingerprint', sum(hash(transaction_id, date_id))::varchar from sales
union all select 'stock_on_hand_all_days', sum(quantity_on_hand)::varchar from inventory
union all select 'stock_available_all_days', sum(quantity_available)::varchar from inventory
union all select 'stock_reserved_all_days', sum(quantity_reserved)::varchar from inventory
union all select 'stock_on_order_all_days', sum(quantity_on_order)::varchar from inventory
union all select 'distinct_stock_status', count(distinct stock_status)::varchar from inventory

-- All the way to the dashboard
union all select 'stocklevel_products', count(*)::varchar from {{ ref('mart_inventory_stocklevel') }}
union all select 'mart_sales_total', round(sum(total_amount), 2)::varchar from {{ ref('mart_sales') }}
