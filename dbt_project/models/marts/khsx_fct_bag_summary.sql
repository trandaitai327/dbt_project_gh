{{ config(
    materialized = 'incremental',
    unique_key = 'order_id',
    on_schema_change = 'sync_all_columns',
    indexes = [{'columns': ['order_id'], 'unique': True}]
) }}

WITH 
-- CTE 1: Tính toán cơ bản (chỉ quét bảng 1 lần)
bag_metrics AS (
    SELECT
        order_id,
        -- Metrics cơ bản
        MAX(production_duration_days) AS max_production_duration_days,
        MIN(finish_date::date) AS min_finish_date,
        MIN(planned_date::date) AS min_planned_date,
        MIN(date_in_wip::date) AS min_date_in_wip,
        MAX(plan_to_invoice_day_diff) AS max_plan_to_invoice_day_diff,


        
        -- Tổng quantity (tính 1 lần duy nhất)
        SUM(qty_adj) AS po_qty_adj,  -- tổng qty
        SUM(qty_cancelled_adj) as po_qty_cancel_adj,  -- tổng cancel
        SUM(actual_qty_adj) AS po_actual_qty, -- tổng qty sau cancel

        SUM(CASE WHEN is_in_bagheader = 'WIP' THEN actual_qty_adj ELSE 0 END) AS po_actual_wip_qty_adj, -- tổng qty đang trong sản xuất
        -- tổng qty đóng gói
        SUM(CASE WHEN packing_date is not null THEN actual_qty_adj ELSE 0 END) as po_actual_qty_packing_adj,
        -- tổng qty invoice
        SUM(CASE WHEN invoice_date is not null THEN actual_qty_adj ELSE 0 END) as po_actual_qty_invoice_adj,
        
        -- WIP status
        SUM(CASE WHEN is_in_bagheader = 'WIP' THEN 1 ELSE 0 END) AS wip_count,
        
        -- Sync quantities (tính 1 lần, dùng nhiều lần)
        SUM(CASE WHEN sync_status = 'Finding - Đúng hạn' THEN actual_qty_adj ELSE 0 END) AS finding_dung_han_qty,
        SUM(CASE WHEN sync_status = 'Finding - Trễ' THEN actual_qty_adj ELSE 0 END) AS finding_tre_qty,
        SUM(CASE WHEN sync_status = 'SX - Trễ' THEN actual_qty_adj ELSE 0 END) AS sx_tre_qty,
        SUM(CASE WHEN sync_status = 'Chưa Sync' THEN actual_qty_adj ELSE 0 END) AS chua_sync_qty,
        SUM(CASE WHEN sync_status = 'Chưa Sync - Trễ' THEN actual_qty_adj ELSE 0 END) AS chua_sync_tre_qty,
        SUM(CASE WHEN sync_status = 'Chưa Sync - Chưa tới hạn' THEN actual_qty_adj ELSE 0 END) AS chua_sync_chua_toi_han_qty,
        -- Casting qty
        SUM(CASE WHEN casting_status = 'Đúc - Đúng hạn' THEN actual_qty_adj ELSE 0 END) AS casting_dung_han_qty,
        -- Trễ và Trễ nghiêm trong gôm vào qty trễ
        SUM(CASE WHEN casting_status = 'Đúc - Trễ' OR casting_status = 'Đúc - Trễ nghiêm trọng' THEN actual_qty_adj ELSE 0 END) AS casting_tre_qty,
        SUM(CASE WHEN casting_status = 'Chưa Đúc - Trễ' OR casting_status = 'Chưa Đúc - Trễ nghiêm trọng' THEN actual_qty_adj ELSE 0 END) AS chua_casting_tre_qty,
        SUM(CASE WHEN casting_status = 'Chưa Đúc - Chưa tới hạn' THEN actual_qty_adj ELSE 0 END) AS chua_casting_chua_toi_han_qty,
        -- Sum sản lượng đúc trễ nghiêm trọng phục vụ cho po_casting_status
        SUM(CASE WHEN casting_status = 'Đúc - Trễ nghiêm trọng' THEN actual_qty_adj ELSE 0 END) AS casting_tre_qty_urgency,
        SUM(CASE WHEN casting_status = 'Chưa Đúc - Trễ nghiêm trọng' THEN actual_qty_adj ELSE 0 END) AS chua_casting_tre_qty_urgency,
        -- Packing quantities (tính 1 lần, dùng nhiều lần)
        -- Sản lượng trễ sẽ bao gôm trạng thái Trễ và Trễ Nghiêm trọng 
        SUM(CASE WHEN packing_status = 'Packing - Đúng hạn' THEN actual_qty_adj ELSE 0 END) AS packing_early_qty,
        SUM(CASE WHEN packing_status = 'Packing - Trễ' OR packing_status = 'Packing - Trễ nghiêm trọng' THEN actual_qty_adj ELSE 0 END) AS packing_late_qty,
        SUM(CASE WHEN packing_status = 'Chưa Packing - Chưa tới hạn' THEN actual_qty_adj ELSE 0 END) AS not_packing_qty,
        SUM(CASE WHEN packing_status = 'Chưa Packing - Trễ' OR packing_status = 'Chưa Packing - Trễ nghiêm trọng' THEN actual_qty_adj ELSE 0 END) AS not_packing_late_qty,
        -- Sum sản lượng trễ nghiêm trọng phục vụ cho po_packing_status
        SUM(CASE WHEN packing_status = 'Chưa Packing - Trễ nghiêm trọng' THEN actual_qty_adj ELSE 0 END) AS not_packing_late_qty_urgency,
        SUM(CASE WHEN packing_status = 'Packing - Trễ nghiêm trọng' THEN actual_qty_adj ELSE 0 END) AS packing_late_qty_urgency
       

        
    FROM {{ ref('khsx_dim_bag') }}
    WHERE is_bag_noi_bo = 'N'
    GROUP BY order_id
),

-- CTE 2: Tính toán tỷ lệ % và status (chỉ dùng kết quả từ CTE 1)
final_metrics AS (
    SELECT
        *, 
        -- Thời gian nhận đơn
        (current_date - min_planned_date::date) as thoi_gian_nhan_don,
        -- Thời gian trong sản xuất
        (current_date - min_date_in_wip::date) as thoi_gian_trong_sx,
        
        CASE WHEN wip_count > 0 THEN 'WIP' ELSE 'Done' END AS is_order_in_bagheader,

        -- Casting percentage
        CASE 
            WHEN po_actual_qty > 0 THEN casting_dung_han_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_casting_dung_han,
        
        CASE 
            WHEN po_actual_qty > 0 THEN casting_tre_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_casting_tre,
        
        CASE 
            WHEN po_actual_qty > 0 THEN chua_casting_tre_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_chua_casting_tre,
        
        CASE 
            WHEN po_actual_qty > 0 THEN chua_casting_chua_toi_han_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_chua_casting_chua_toi_han,


        -- Casting status
        CASE
            WHEN chua_casting_tre_qty_urgency > 0 THEN 'Chưa Đúc - Trễ nghiêm trọng'
            WHEN chua_casting_tre_qty > 0 THEN 'Chưa Đúc - Trễ'
            WHEN casting_tre_qty_urgency > 0 THEN 'Đúc - Trễ nghiêm trọng'
            WHEN casting_tre_qty > 0 THEN 'Đúc - Trễ'
            WHEN casting_dung_han_qty > 0 THEN 'Đúc - Đúng hạn'
            WHEN chua_casting_chua_toi_han_qty > 0 THEN 'Chưa Đúc - Chưa tới hạn'
            ELSE 'NAN'
        END AS po_casting_status,
        
        -- Sync percentages (chia 1 lần duy nhất)
        CASE 
            WHEN po_actual_qty > 0 THEN chua_sync_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_chua_sync_qty,

        CASE 
            WHEN po_actual_qty > 0 THEN chua_sync_tre_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_chua_sync_tre_qty,
        
        CASE 
            WHEN po_actual_qty > 0 THEN chua_sync_chua_toi_han_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_chua_sync_chua_toi_han_qty,
        
        CASE 
            WHEN po_actual_qty > 0 THEN finding_tre_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_finding_tre_qty,
        
        CASE 
            WHEN po_actual_qty > 0 THEN finding_dung_han_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_finding_dung_han_qty,

        CASE 
            WHEN po_actual_qty > 0 THEN sx_tre_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_sx_tre_qty,
        
        -- Sync status (logic đơn giản hơn)
        CASE
            -- WHEN chua_sync_tre_qty > 0 THEN 'Chưa Sync - Trễ'
            WHEN finding_tre_qty > 0 THEN 'Finding - Trễ'
            WHEN sx_tre_qty > 0 THEN 'SX - Trễ'
            WHEN finding_dung_han_qty > 0 THEN 'Finding - Đúng hạn'
            WHEN chua_sync_qty > 0 THEN 'Chưa Sync'
            -- WHEN chua_sync_chua_toi_han_qty > 0 THEN 'Chưa Sync - Chưa tới hạn'
            ELSE 'NAN'
        END AS po_sync_status,
        
        -- Packing percentages
        CASE 
            WHEN po_actual_qty > 0 THEN packing_early_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_packing_early_qty,
        
        CASE 
            WHEN po_actual_qty > 0 THEN packing_late_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_packing_late_qty,
        
        CASE 
            WHEN po_actual_qty > 0 THEN not_packing_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_not_packing_qty,
        
        CASE 
            WHEN po_actual_qty > 0 THEN not_packing_late_qty::DECIMAL / po_actual_qty 
            ELSE 0 
        END AS pct_not_packing_late_qty,

        -- Packing status
        CASE
        
            WHEN not_packing_late_qty_urgency > 0 THEN 'Chưa Packing - Trễ nghiêm trọng'
            WHEN not_packing_late_qty > 0 THEN 'Chưa Packing - Trễ'
            WHEN packing_late_qty_urgency > 0 THEN 'Packing - Trễ nghiêm trọng'
            WHEN packing_late_qty > 0 THEN 'Packing - Trễ'
            WHEN packing_early_qty > 0 THEN 'Packing - Đúng hạn'
            WHEN not_packing_qty > 0 THEN 'Chưa Packing - Chưa tới hạn'
            ELSE 'NAN'
        END AS po_packing_status,
        -- Packing status 2
        CASE
            WHEN packing_late_qty > 0 OR not_packing_late_qty > 0 THEN 'Packing - Trễ'
            WHEN packing_early_qty > 0 THEN 'Packing - Đúng hạn'
            ELSE 'NAN'
        END AS po_packing_status_2,

        -- % packing/ total
        CASE 
            WHEN po_actual_qty > 0 THEN COALESCE(po_actual_qty_packing_adj / po_actual_qty, 0) 
            ELSE 0 
        END AS pct_packed,
        -- % invoice/ total
        CASE 
            WHEN po_actual_qty > 0 THEN COALESCE(po_actual_qty_invoice_adj / po_actual_qty, 0)
            ELSE 0 
        END AS pct_invoice,
        -- % cancel/tota;
        CASE 
            WHEN po_qty_adj > 0 THEN COALESCE(po_qty_cancel_adj / po_qty_adj, 0)
            ELSE 0
        END AS pct_cancel -- có những đơn tất cả bag đều bị cancel

        
    FROM bag_metrics
)

SELECT * FROM final_metrics