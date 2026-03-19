-- Migration: Đơn giản hóa bảng airbyte_sync_policy
-- 
-- Thay đổi:
-- 1. Đổi min_success_interval_minutes → min_success_interval_hours (FLOAT, đơn vị giờ)
-- 2. Xóa các cột: enabled, is_static, is_archived
-- 3. Giữ lại: skip_sync
--
-- Chạy script này trên database chứa bảng airbyte_sync_policy
-- (có thể là schema 'public' hoặc 'dbo' tùy cấu hình)
--
-- LƯU Ý: Script này xử lý lỗi an toàn, có thể chạy nhiều lần mà không gây lỗi.

-- ============================================================
-- 1. Xử lý schema 'public' (nếu bảng tồn tại)
-- ============================================================

DO $$
BEGIN
    -- Kiểm tra bảng tồn tại
    IF EXISTS (
        SELECT 1 FROM information_schema.tables 
        WHERE table_schema = 'public' 
        AND table_name = 'airbyte_sync_policy'
    ) THEN
        -- Kiểm tra và đổi tên cột min_success_interval_minutes → min_success_interval_hours
        IF EXISTS (
            SELECT 1 FROM information_schema.columns 
            WHERE table_schema = 'public' 
            AND table_name = 'airbyte_sync_policy' 
            AND column_name = 'min_success_interval_minutes'
        ) THEN
            -- Tạo cột mới với giá trị đã chuyển đổi
            ALTER TABLE public.airbyte_sync_policy 
            ADD COLUMN IF NOT EXISTS min_success_interval_hours FLOAT DEFAULT 0.0;
            
            -- Chuyển đổi giá trị từ phút sang giờ
            UPDATE public.airbyte_sync_policy 
            SET min_success_interval_hours = min_success_interval_minutes / 60.0
            WHERE min_success_interval_minutes IS NOT NULL;
            
            -- Xóa cột cũ
            ALTER TABLE public.airbyte_sync_policy 
            DROP COLUMN IF EXISTS min_success_interval_minutes;
        END IF;
        
        -- Xóa các cột không cần thiết (với exception handling)
        BEGIN
            ALTER TABLE public.airbyte_sync_policy DROP COLUMN IF EXISTS enabled;
        EXCEPTION WHEN OTHERS THEN
            -- Cột không tồn tại hoặc đã bị xóa, bỏ qua
            NULL;
        END;
        
        BEGIN
            ALTER TABLE public.airbyte_sync_policy DROP COLUMN IF EXISTS is_static;
        EXCEPTION WHEN OTHERS THEN
            NULL;
        END;
        
        BEGIN
            ALTER TABLE public.airbyte_sync_policy DROP COLUMN IF EXISTS is_archived;
        EXCEPTION WHEN OTHERS THEN
            NULL;
        END;
    END IF;
EXCEPTION WHEN OTHERS THEN
    -- Nếu có lỗi, log và tiếp tục
    RAISE NOTICE 'Lỗi khi xử lý schema public: %', SQLERRM;
END $$;

-- ============================================================
-- 2. Xử lý schema 'dbo' (nếu bảng tồn tại)
-- ============================================================

DO $$
BEGIN
    -- Kiểm tra bảng tồn tại
    IF EXISTS (
        SELECT 1 FROM information_schema.tables 
        WHERE table_schema = 'dbo' 
        AND table_name = 'airbyte_sync_policy'
    ) THEN
        -- Kiểm tra và đổi tên cột min_success_interval_minutes → min_success_interval_hours
        IF EXISTS (
            SELECT 1 FROM information_schema.columns 
            WHERE table_schema = 'dbo' 
            AND table_name = 'airbyte_sync_policy' 
            AND column_name = 'min_success_interval_minutes'
        ) THEN
            -- Tạo cột mới với giá trị đã chuyển đổi
            ALTER TABLE dbo.airbyte_sync_policy 
            ADD COLUMN IF NOT EXISTS min_success_interval_hours FLOAT DEFAULT 0.0;
            
            -- Chuyển đổi giá trị từ phút sang giờ
            UPDATE dbo.airbyte_sync_policy 
            SET min_success_interval_hours = min_success_interval_minutes / 60.0
            WHERE min_success_interval_minutes IS NOT NULL;
            
            -- Xóa cột cũ
            ALTER TABLE dbo.airbyte_sync_policy 
            DROP COLUMN IF EXISTS min_success_interval_minutes;
        END IF;
        
        -- Xóa các cột không cần thiết (với exception handling)
        BEGIN
            ALTER TABLE dbo.airbyte_sync_policy DROP COLUMN IF EXISTS enabled;
        EXCEPTION WHEN OTHERS THEN
            -- Cột không tồn tại hoặc đã bị xóa, bỏ qua
            NULL;
        END;
        
        BEGIN
            ALTER TABLE dbo.airbyte_sync_policy DROP COLUMN IF EXISTS is_static;
        EXCEPTION WHEN OTHERS THEN
            NULL;
        END;
        
        BEGIN
            ALTER TABLE dbo.airbyte_sync_policy DROP COLUMN IF EXISTS is_archived;
        EXCEPTION WHEN OTHERS THEN
            NULL;
        END;
    END IF;
EXCEPTION WHEN OTHERS THEN
    -- Nếu có lỗi, log và tiếp tục
    RAISE NOTICE 'Lỗi khi xử lý schema dbo: %', SQLERRM;
END $$;

-- ============================================================
-- Kiểm tra kết quả (chạy riêng để xem)
-- ============================================================
-- SELECT column_name, data_type 
-- FROM information_schema.columns 
-- WHERE table_name = 'airbyte_sync_policy' 
-- ORDER BY ordinal_position;
