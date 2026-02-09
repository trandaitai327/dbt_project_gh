
with source as (
    select * from {{ source('raw', 'tblViewProductivityFactory') }}
),
renamed as (
    select
        "EfficiencyDate"       as efficiency_date,
        "EmplID"               as employee_id,
        "ProductionProcessID"  as production_process_id,
        "DepartmentID"         as department_id,
        "Department"           as department_name,
        "ProductionLineID"     as production_line_id,

        case
            when "ProductionProcessID" = 'SX-XSX'
             and "DepartmentID" = 'D006'
             and "Department" = 'Gắn đá 2'
             and "ProductionLineID" = 'PL019'
            then (
                select dd.production_line_name
                from {{ ref('dim_departments') }} dd
                where dd.production_process_id = 'SX-XSX'
                  and dd.department_id = 'D006'
                  and dd.department_name = 'Gắn đá 2'
                  and dd.production_line_id = 'PL019'
                limit 1
            )
            else "ProductionLine"
        end as production_line_name,

        "GioLam"               as gio_lam,
        "NghiPhep"             as nghi_phep,
        "NghiBenh"             as nghi_benh,
        "NghiCD"               as nghi_cd,
        "KL"                   as nghi_kl,
        "Off70"                as off70,
        "OT_NT"                as ot_nt,
        "OT_CN"                as ot_cn,

        "TotalGioLam"          as total_giolam,
        "TotalNOPTime"         as total_noptime,
        "TotalStdTime"         as total_stdtime,
        "TotalQty"             as total_qty,
        "TotalSubjectiveTime"  as total_subjectivetime,
        "TotalObjectiveTime"   as total_objectivetime,
        "NangSuat"             as nang_suat
    from source
),

-- ============================================================
-- XỬ LÝ TRANSFER: Update ProductionLineID, DepartmentID, ProductionProcessID
-- ============================================================
-- Business Logic: 
-- - Công nhân có thể được điều phối sang bộ phận khác (tay nghề 2) trong khoảng thời gian
-- - Thông tin transfer được ghi nhận trong HR_tblProductionLineTransfer
-- - Cần update các cột trên để tính năng suất theo bộ phận thực tế (tay nghề 2)
--
-- Lý do dùng JOIN thay vì UPDATE:
-- - dbt không có lệnh UPDATE (chỉ có SELECT/CTE)
-- - Dùng LEFT JOIN để "update" giá trị: nếu có transfer match thì dùng giá trị mới, không có thì giữ giá trị cũ
--
-- Xử lý trường hợp nhiều transfers match:
-- - Một công nhân có thể có nhiều transfers trong cùng một ngày (hiếm nhưng có thể xảy ra)
-- - Chọn transfer mới nhất (from_date lớn nhất) để đảm bảo tính chính xác
-- Productivity record:
-- - employee_id: 'E001'
-- - efficiency_date: '2025-01-15'
-- - production_line_id: 'PL001' (tay nghề chính)

-- Transfer records:
-- 1. from_date: '2025-01-10', to_date: '2025-01-20', production_line_to_id: 'PL002'
-- 2. from_date: '2025-01-12', to_date: '2025-01-18', production_line_to_id: 'PL003'

-- Kết quả:
-- - Transfer #2 được chọn (from_date mới nhất: 2025-01-12)
-- - production_line_id được update thành 'PL003' (tay nghề 2)
-- ============================================================

-- Tìm transfer record phù hợp cho mỗi dòng productivity
-- Điều kiện match:
--   1. employee_id = emp_id
--   2. efficiency_date nằm trong khoảng [from_date, to_date] (hoặc >= from_date nếu to_date NULL)
-- 
-- Logic ưu tiên khi có nhiều transfers match:
--   1. Ưu tiên transfer có to_date = efficiency_date (transfer kết thúc vào ngày đó)
--   2. Nếu không có transfer nào kết thúc vào ngày đó, ưu tiên transfer có to_date cụ thể (không NULL)
--   3. Nếu cùng loại, chọn from_date mới nhất
--   Lý do: Transfer kết thúc vào ngày efficiency_date nghĩa là công nhân vẫn ở bộ phận đó trong ngày đó
latest_transfer as (
    select
        r.efficiency_date,
        r.employee_id,
        t.production_line_to_id,
        t.department_to_id,
        t.production_process_to_id,
        row_number() over (
            partition by r.efficiency_date, r.employee_id
            order by 
                -- Ưu tiên transfer có to_date = efficiency_date (transfer kết thúc vào ngày đó)
                case when t.to_date::date = r.efficiency_date::date then 0 else 1 end,
                -- Sau đó ưu tiên transfer có to_date cụ thể (không NULL)
                case when t.to_date is not null then 0 else 1 end,
                -- Cuối cùng chọn from_date mới nhất
                t.from_date desc nulls last
        ) as rn
    from renamed r
    left join {{ ref('stg_hr_production_line_transfer') }} t
        on r.employee_id = t.emp_id
        and r.efficiency_date::date >= t.from_date::date
        and (t.to_date is null or r.efficiency_date::date <= t.to_date::date)
),

-- Chỉ lấy transfer mới nhất (rn = 1) cho mỗi (efficiency_date, employee_id)
transfer_matched as (
    select
        r.*,
        lt.production_line_to_id,
        lt.department_to_id,
        lt.production_process_to_id
    from renamed r
    left join (
        select 
            efficiency_date,
            employee_id,
            production_line_to_id,
            department_to_id,
            production_process_to_id
        from latest_transfer
        where rn = 1
    ) lt
        on r.efficiency_date = lt.efficiency_date
        and r.employee_id = lt.employee_id
),

-- Update các giá trị ID: ưu tiên giá trị từ transfer table (tay nghề 2), nếu không có thì giữ giá trị gốc (tay nghề chính)
with_updated_ids as (
    select
        efficiency_date,
        employee_id,
        -- Nếu có transfer: dùng ProductionProcessID của bộ phận mới (tay nghề 2)
        -- Nếu không có: giữ ProductionProcessID gốc (tay nghề chính)
        coalesce(production_process_to_id, production_process_id) as production_process_id,
        -- Nếu có transfer: dùng DepartmentID của bộ phận mới (tay nghề 2)
        -- Nếu không có: giữ DepartmentID gốc (tay nghề chính)
        coalesce(department_to_id, department_id) as department_id,
        department_name,
        -- Nếu có transfer: dùng ProductionLineID của bộ phận mới (tay nghề 2)
        -- Nếu không có: giữ ProductionLineID gốc (tay nghề chính)
        coalesce(production_line_to_id, production_line_id) as production_line_id,
        production_line_name,
        gio_lam,
        nghi_phep,
        nghi_benh,
        nghi_cd,
        nghi_kl,
        off70,
        ot_nt,
        ot_cn,
        total_giolam,
        total_noptime,
        total_stdtime,
        total_qty,
        total_subjectivetime,
        total_objectivetime,
        nang_suat
    from transfer_matched
),

-- Join với stg_hr_department để lấy department_name_vn
-- Join dựa vào department_id
with_department_name as (
    select
        w.*,
        dept.department_name_vn
    from with_updated_ids w
    left join {{ ref('stg_hr_department') }} dept
        on w.department_id = dept.department_id
),

-- Join với stg_hr_production_line để lấy production_line_name_vn
-- Join dựa vào production_line_id, department_id, production_process_id
with_production_line_name as (
    select
        w.*,
        pl.production_line_name_vn
    from with_department_name w
    left join {{ ref('stg_hr_production_line') }} pl
        on w.production_line_id = pl.production_line_id
        and w.department_id = pl.department_id
        and w.production_process_id = pl.production_process_id
),

-- Update các giá trị name: ưu tiên giá trị từ HR tables, nếu không có thì giữ giá trị gốc
final as (
    select
        efficiency_date,
        employee_id,
        production_process_id,
        department_id,
        -- Update department_name: ưu tiên department_name_vn từ stg_hr_department
        -- Nếu không có: giữ department_name gốc
        coalesce(department_name_vn, department_name) as department_name,
        production_line_id,
        -- Update production_line_name: ưu tiên production_line_name_vn từ stg_hr_production_line
        -- Nếu không có: giữ production_line_name gốc
        coalesce(production_line_name_vn, production_line_name) as production_line_name,
        gio_lam,
        nghi_phep,
        nghi_benh,
        nghi_cd,
        nghi_kl,
        off70,
        ot_nt,
        ot_cn,
        total_giolam,
        total_noptime,
        total_stdtime,
        total_qty,
        total_subjectivetime,
        total_objectivetime,
        nang_suat
    from with_production_line_name
)

select * from final
