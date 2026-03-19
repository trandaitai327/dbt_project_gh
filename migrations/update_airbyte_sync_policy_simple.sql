-- Migration: Đơn giản hóa bảng airbyte_sync_policy (Version đơn giản - Chạy từng lệnh)
-- 
-- HƯỚNG DẪN: Chạy từng lệnh một trong pgAdmin, hoặc chạy toàn bộ nếu không có lỗi.
-- Nếu gặp lỗi "transaction aborted", hãy ROLLBACK và chạy lại từ đầu.

-- ============================================================
-- BƯỚC 1: Tạo cột mới min_success_interval_hours
-- ============================================================
ALTER TABLE public.airbyte_sync_policy 
ADD COLUMN IF NOT EXISTS min_success_interval_hours FLOAT DEFAULT 0.0;

-- ============================================================
-- BƯỚC 2: Chuyển đổi giá trị từ phút sang giờ
-- (Chỉ chạy nếu cột min_success_interval_minutes tồn tại)
-- ============================================================
UPDATE public.airbyte_sync_policy 
SET min_success_interval_hours = min_success_interval_minutes / 60.0
WHERE min_success_interval_minutes IS NOT NULL;

-- ============================================================
-- BƯỚC 3: Xóa cột min_success_interval_minutes
-- ============================================================
ALTER TABLE public.airbyte_sync_policy 
DROP COLUMN IF EXISTS min_success_interval_minutes;

-- ============================================================
-- BƯỚC 4: Xóa cột enabled
-- ============================================================
ALTER TABLE public.airbyte_sync_policy 
DROP COLUMN IF EXISTS enabled;

-- ============================================================
-- BƯỚC 5: Xóa cột is_static
-- ============================================================
ALTER TABLE public.airbyte_sync_policy 
DROP COLUMN IF EXISTS is_static;

-- ============================================================
-- BƯỚC 6: Xóa cột is_archived
-- ============================================================
ALTER TABLE public.airbyte_sync_policy 
DROP COLUMN IF EXISTS is_archived;

-- ============================================================
-- BƯỚC 7: Kiểm tra kết quả
-- ============================================================
SELECT 
    column_name, 
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns 
WHERE table_schema = 'public' 
AND table_name = 'airbyte_sync_policy' 
ORDER BY ordinal_position;
