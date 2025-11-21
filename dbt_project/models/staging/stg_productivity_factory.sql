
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
)
select * from renamed
