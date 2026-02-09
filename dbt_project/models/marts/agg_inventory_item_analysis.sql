{{ config(materialized='table') }}

-- Phân tích item: item sử dụng nhiều, item tồn nhiều, item tồn lâu
-- Phục vụ: Theo dõi item sử dụng nhiều, item tồn nhiều và item tồn lâu

with fact_stock as (
    select
        trans_date,
        warehouse_code,
        location_code,
        item_no,
        item_name,
        stock_in_qty,
        stock_in_weight,
        stock_in_24k_weight,
        stock_out_qty,
        stock_out_weight,
        stock_out_24k_weight,
        ending_qty,
        ending_weight,
        ending_24k_weight
    from {{ ref('fact_daily_stock') }}
),

date_dim as (
    select
        date,
        year as year_number,
        month as month_number
    from {{ ref('dim_date') }}
),

-- Tính tổng số lượng sử dụng (nhập + xuất) theo item
item_usage as (
    select
        item_no,
        max(item_name) as item_name,
        warehouse_code,
        location_code,
        sum(stock_in_qty) as total_stock_in_qty,
        sum(stock_in_weight) as total_stock_in_weight,
        sum(stock_in_24k_weight) as total_stock_in_24k_weight,
        sum(stock_out_qty) as total_stock_out_qty,
        sum(stock_out_weight) as total_stock_out_weight,
        sum(stock_out_24k_weight) as total_stock_out_24k_weight,
        sum(stock_in_qty + stock_out_qty) as total_usage_qty,
        sum(stock_in_weight + stock_out_weight) as total_usage_weight,
        sum(stock_in_24k_weight + stock_out_24k_weight) as total_usage_24k_weight,
        count(distinct trans_date) as days_with_movement
    from fact_stock
    group by item_no, warehouse_code, location_code
),

-- Tính tồn kho trung bình và tồn kho tối đa theo item
item_inventory_stats as (
    select
        item_no,
        max(item_name) as item_name,
        warehouse_code,
        location_code,
        avg(ending_qty) as avg_ending_qty,
        max(ending_qty) as max_ending_qty,
        avg(ending_weight) as avg_ending_weight,
        max(ending_weight) as max_ending_weight,
        avg(ending_24k_weight) as avg_ending_24k_weight,
        max(ending_24k_weight) as max_ending_24k_weight,
        sum(case when ending_qty > 0 then 1 else 0 end) as days_with_inventory
    from fact_stock
    group by item_no, warehouse_code, location_code
),

-- Tính tuổi vàng (số ngày tồn kho liên tục)
item_inventory_age as (
    select
        item_no,
        item_name,
        warehouse_code,
        location_code,
        trans_date,
        ending_qty,
        ending_weight,
        ending_24k_weight,
        case 
            when ending_qty > 0 then 1 
            else 0 
        end as has_inventory,
        lag(case when ending_qty > 0 then 1 else 0 end) over (
            partition by item_no, warehouse_code, location_code 
            order by trans_date
        ) as prev_has_inventory
    from fact_stock
    order by item_no, warehouse_code, location_code, trans_date
),

inventory_periods as (
    select
        item_no,
        item_name,
        warehouse_code,
        location_code,
        trans_date,
        ending_qty,
        ending_weight,
        ending_24k_weight,
        sum(case when prev_has_inventory = 0 or prev_has_inventory is null then 1 else 0 end) 
            over (
                partition by item_no, warehouse_code, location_code 
                order by trans_date
            ) as period_id
    from item_inventory_age
    where has_inventory = 1
),

inventory_age_calc as (
    select
        item_no,
        warehouse_code,
        location_code,
        period_id,
        max(item_name) as item_name,
        min(trans_date) as period_start_date,
        max(trans_date) as period_end_date,
        max(trans_date) - min(trans_date) + 1 as inventory_age_days,
        avg(ending_qty) as avg_qty_during_period,
        avg(ending_weight) as avg_weight_during_period,
        avg(ending_24k_weight) as avg_24k_weight_during_period
    from inventory_periods
    group by item_no, warehouse_code, location_code, period_id
),

item_max_age as (
    select
        item_no,
        warehouse_code,
        location_code,
        max(item_name) as item_name,
        max(inventory_age_days) as max_inventory_age_days,
        avg(inventory_age_days) as avg_inventory_age_days,
        sum(inventory_age_days) as total_inventory_age_days
    from inventory_age_calc
    group by item_no, warehouse_code, location_code
)

select
    coalesce(u.item_no, i.item_no, a.item_no) as item_no,
    coalesce(u.item_name, i.item_name, a.item_name) as item_name,
    coalesce(u.warehouse_code, i.warehouse_code, a.warehouse_code) as warehouse_code,
    coalesce(u.location_code, i.location_code, a.location_code) as location_code,
    
    -- Thống kê sử dụng (item sử dụng nhiều)
    coalesce(u.total_stock_in_qty, 0) as total_stock_in_qty,
    coalesce(u.total_stock_in_weight, 0) as total_stock_in_weight,
    coalesce(u.total_stock_in_24k_weight, 0) as total_stock_in_24k_weight,
    coalesce(u.total_stock_out_qty, 0) as total_stock_out_qty,
    coalesce(u.total_stock_out_weight, 0) as total_stock_out_weight,
    coalesce(u.total_stock_out_24k_weight, 0) as total_stock_out_24k_weight,
    coalesce(u.total_usage_qty, 0) as total_usage_qty,
    coalesce(u.total_usage_weight, 0) as total_usage_weight,
    coalesce(u.total_usage_24k_weight, 0) as total_usage_24k_weight,
    coalesce(u.days_with_movement, 0) as days_with_movement,
    
    -- Thống kê tồn kho (item tồn nhiều)
    coalesce(i.avg_ending_qty, 0) as avg_ending_qty,
    coalesce(i.max_ending_qty, 0) as max_ending_qty,
    coalesce(i.avg_ending_weight, 0) as avg_ending_weight,
    coalesce(i.max_ending_weight, 0) as max_ending_weight,
    coalesce(i.avg_ending_24k_weight, 0) as avg_ending_24k_weight,
    coalesce(i.max_ending_24k_weight, 0) as max_ending_24k_weight,
    coalesce(i.days_with_inventory, 0) as days_with_inventory,
    
    -- Thống kê tuổi vàng (item tồn lâu)
    coalesce(a.max_inventory_age_days, 0) as max_inventory_age_days,
    coalesce(a.avg_inventory_age_days, 0) as avg_inventory_age_days,
    coalesce(a.total_inventory_age_days, 0) as total_inventory_age_days,
    
    -- Ranking để dễ filter trong Power BI
    row_number() over (order by coalesce(u.total_usage_qty, 0) desc) as rank_by_usage_qty,
    row_number() over (order by coalesce(i.max_ending_qty, 0) desc) as rank_by_max_inventory_qty,
    row_number() over (order by coalesce(a.max_inventory_age_days, 0) desc) as rank_by_max_age

from item_usage u
full outer join item_inventory_stats i
    on u.item_no = i.item_no
    and u.warehouse_code = i.warehouse_code
    and u.location_code = i.location_code
full outer join item_max_age a
    on coalesce(u.item_no, i.item_no) = a.item_no
    and coalesce(u.warehouse_code, i.warehouse_code) = a.warehouse_code
    and coalesce(u.location_code, i.location_code) = a.location_code

order by 
    total_usage_qty desc,
    max_ending_qty desc,
    max_inventory_age_days desc

