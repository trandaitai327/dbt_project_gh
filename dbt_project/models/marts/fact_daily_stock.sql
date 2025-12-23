
select
    trans_date,
    warehouse_code,
    location_code,
    item_no,

    begin_qty,
    begin_weight,
    begin_24k_weight,

    stock_in_qty,
    stock_in_weight,
    stock_in_24k_weight,

    stock_out_qty,
    stock_out_weight,
    stock_out_24k_weight,

    ending_qty,
    ending_weight,
    ending_24k_weight,

    -- Business metrics
    stock_in_qty  - stock_out_qty        as net_qty_change,
    stock_in_weight - stock_out_weight   as net_weight_change,
    stock_in_24k_weight
        - stock_out_24k_weight              as net_24k_weight_change,
    
    -- Tính toán tỷ lệ thay đổi (%)
    case 
        when begin_qty > 0 
        then (stock_in_qty - stock_out_qty)::numeric / begin_qty * 100 
        else null 
    end as qty_change_percent,
    
    case 
        when begin_weight > 0 
        then (stock_in_weight - stock_out_weight)::numeric / begin_weight * 100 
        else null 
    end as weight_change_percent,
    
    case 
        when begin_24k_weight > 0 
        then (stock_in_24k_weight - stock_out_24k_weight)::numeric / begin_24k_weight * 100 
        else null 
    end as weight_24k_change_percent,
    
    -- Tỷ lệ xuất so với nhập (%)
    case 
        when stock_in_qty > 0 
        then (stock_out_qty::numeric / stock_in_qty * 100) 
        else null 
    end as out_in_qty_ratio_percent,
    
    case 
        when stock_in_weight > 0 
        then (stock_out_weight::numeric / stock_in_weight * 100) 
        else null 
    end as out_in_weight_ratio_percent,
    
    case 
        when stock_in_24k_weight > 0 
        then (stock_out_24k_weight::numeric / stock_in_24k_weight * 100) 
        else null 
    end as out_in_24k_weight_ratio_percent

from {{ ref('stg_daily_stock') }}


