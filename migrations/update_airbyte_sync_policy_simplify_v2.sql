-- Migration: Đơn giản hóa bảng airbyte_sync_policy (Version 2 - An toàn hơn)
-- 
-- Thay đổi:
-- 1. Đổi min_success_interval_minutes → min_success_interval_hours (FLOAT, đơn vị giờ)
-- 2. Xóa các cột: enabled, is_static, is_archived
-- 3. Giữ lại: skip_sync
--
-- LƯU Ý: Chạy từng lệnh một, hoặc chạy toàn bộ script này.
-- Script này KHÔNG dùng transaction lớn để tránh lỗi "transaction aborted".

-- ============================================================
-- BƯỚC 1: Kiểm tra bảng tồn tại (chạy để xác nhận)
-- ============================================================
-- SELECT table_schema, table_name 
-- FROM information_schema.tables 
-- WHERE table_name = 'airbyte_sync_policy';

-- ============================================================
-- BƯỚC 2: Tạo cột mới min_success_interval_hours (nếu chưa có)
-- ============================================================
ALTER TABLE public.airbyte_sync_policy 
ADD COLUMN IF NOT EXISTS min_success_interval_hours FLOAT DEFAULT 0.0;

-- ============================================================
-- BƯỚC 3: Chuyển đổi giá trị từ phút sang giờ (nếu cột cũ tồn tại)
-- ============================================================
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_schema = 'public' 
        AND table_name = 'airbyte_sync_policy' 
        AND column_name = 'min_success_interval_minutes'
    ) THEN
        UPDATE public.airbyte_sync_policy 
        SET min_success_interval_hours = min_success_interval_minutes / 60.0
        WHERE min_success_interval_minutes IS NOT NULL;
        
        RAISE NOTICE 'Đã chuyển đổi % rows từ phút sang giờ', (SELECT COUNT(*) FROM public.airbyte_sync_policy WHERE min_success_interval_hours > 0);
    ELSE
        RAISE NOTICE 'Cột min_success_interval_minutes không tồn tại, bỏ qua bước chuyển đổi';
    END IF;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'Lỗi khi chuyển đổi giá trị: %', SQLERRM;
END $$;

-- ============================================================
-- BƯỚC 4: Xóa cột min_success_interval_minutes (nếu tồn tại)
-- ============================================================
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_schema = 'public' 
        AND table_name = 'airbyte_sync_policy' 
        AND column_name = 'min_success_interval_minutes'
    ) THEN
        ALTER TABLE public.airbyte_sync_policy 
        DROP COLUMN min_success_interval_minutes;
        RAISE NOTICE 'Đã xóa cột min_success_interval_minutes';
    ELSE
        RAISE NOTICE 'Cột min_success_interval_minutes không tồn tại, bỏ qua';
    END IF;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'Lỗi khi xóa cột min_success_interval_minutes: %', SQLERRM;
END $$;

-- ============================================================
-- BƯỚC 5: Xóa cột enabled (nếu tồn tại)
-- ============================================================
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_schema = 'public' 
        AND table_name = 'airbyte_sync_policy' 
        AND column_name = 'enabled'
    ) THEN
        ALTER TABLE public.airbyte_sync_policy 
        DROP COLUMN enabled;
        RAISE NOTICE 'Đã xóa cột enabled';
    ELSE
        RAISE NOTICE 'Cột enabled không tồn tại, bỏ qua';
    END IF;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'Lỗi khi xóa cột enabled: %', SQLERRM;
END $$;

-- ============================================================
-- BƯỚC 6: Xóa cột is_static (nếu tồn tại)
-- ============================================================
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_schema = 'public' 
        AND table_name = 'airbyte_sync_policy' 
        AND column_name = 'is_static'
    ) THEN
        ALTER TABLE public.airbyte_sync_policy 
        DROP COLUMN is_static;
        RAISE NOTICE 'Đã xóa cột is_static';
    ELSE
        RAISE NOTICE 'Cột is_static không tồn tại, bỏ qua';
    END IF;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'Lỗi khi xóa cột is_static: %', SQLERRM;
END $$;

-- ============================================================
-- BƯỚC 7: Xóa cột is_archived (nếu tồn tại)
-- ============================================================
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_schema = 'public' 
        AND table_name = 'airbyte_sync_policy' 
        AND column_name = 'is_archived'
    ) THEN
        ALTER TABLE public.airbyte_sync_policy 
        DROP COLUMN is_archived;
        RAISE NOTICE 'Đã xóa cột is_archived';
    ELSE
        RAISE NOTICE 'Cột is_archived không tồn tại, bỏ qua';
    END IF;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE 'Lỗi khi xóa cột is_archived: %', SQLERRM;
END $$;

-- ============================================================
-- BƯỚC 8: Kiểm tra kết quả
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
