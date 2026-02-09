
with stock as (
    select
        *
    from {{ ref('stg_daily_stock') }}
),

item as (
    select
        item_no,
        item_name
    from {{ ref('khsx_dim_tblitem') }}
)

select
    s.trans_date,
    s.warehouse_code,
    s.location_code,
    -- Tuổi vàng (tách phần sau dấu '_' trong location_code, ví dụ: FINDING_60P -> 60P)
    split_part(s.location_code, '_', 2) as gold_age_code,
    s.item_no,
    i.item_name,

    s.begin_qty,
    s.begin_weight,
    s.begin_24k_weight,

    s.stock_in_qty,
    s.stock_in_weight,
    s.stock_in_24k_weight,

    s.stock_out_qty,
    s.stock_out_weight,
    s.stock_out_24k_weight,

    s.ending_qty,
    s.ending_weight,
    s.ending_24k_weight,

    -- Business metrics
    -- Lưu ý: StockOUT đã là số âm trong dữ liệu nguồn, nên dùng công thức cộng
    s.stock_in_qty + s.stock_out_qty        as net_qty_change,
    s.stock_in_weight + s.stock_out_weight   as net_weight_change,
    s.stock_in_24k_weight + s.stock_out_24k_weight as net_24k_weight_change,
    
    -- Tính toán tỷ lệ thay đổi (%)
    -- Lưu ý: StockOUT đã là số âm, nên dùng công thức cộng
    case 
        when s.begin_qty > 0 
        then (s.stock_in_qty + s.stock_out_qty)::numeric / s.begin_qty * 100 
        else null 
    end as qty_change_percent,
    
    case 
        when s.begin_weight > 0 
        then (s.stock_in_weight + s.stock_out_weight)::numeric / s.begin_weight * 100 
        else null 
    end as weight_change_percent,
    
    case 
        when s.begin_24k_weight > 0 
        then (s.stock_in_24k_weight + s.stock_out_24k_weight)::numeric / s.begin_24k_weight * 100 
        else null 
    end as weight_24k_change_percent,
    
    -- Tỷ lệ xuất so với nhập (%)
    case 
        when s.stock_in_qty > 0 
        then (s.stock_out_qty::numeric / s.stock_in_qty * 100) 
        else null 
    end as out_in_qty_ratio_percent,
    
    case 
        when s.stock_in_weight > 0 
        then (s.stock_out_weight::numeric / s.stock_in_weight * 100) 
        else null 
    end as out_in_weight_ratio_percent,
    
    case 
        when s.stock_in_24k_weight > 0 
        then (s.stock_out_24k_weight::numeric / s.stock_in_24k_weight * 100) 
        else null 
    end as out_in_24k_weight_ratio_percent

from stock s
left join item i
    on s.item_no = i.item_no


