{{
    config(
        materialized='table',
        indexes=[
            {'columns': ['employee_key', 'date_key'], 'type': 'btree'},
            {'columns': ['employee_key', 'month_key'], 'type': 'btree'},
            {'columns': ['efficiency_date'], 'type': 'btree'},
        ]
    )
}}

with base as (
    select 
        *,
        -- Tính ngày quy đổi cho thâm niên (từ ngày 25 trở đi tính tháng sau)
        case
            when extract(day from efficiency_date) >= 25
                then date_trunc('month', efficiency_date + interval '1 month')
            else date_trunc('month', efficiency_date)
        end as ngay_quy_doi
    from {{ ref('stg_productivity_factory') }}
),

fact_base as (
    select
        d.date_day as date_key,
        date_trunc('month', d.date_day)::date as month_key,
        d.productivity_month_year,  -- Sử dụng từ dim_date_productivity thay vì tính lại
        d.productivity_month,
        e.employee_key,
        e.start_date as employee_start_date,  -- Lưu để tính thâm niên
        dept.department_key,
        base.employee_id,
        base.efficiency_date,
        base.gio_lam,
        base.nghi_phep,
        base.nghi_benh,
        base.nghi_cd,
        base.nghi_kl,
        base.off70,
        base.ot_nt,
        base.ot_cn,
        base.total_giolam,
        base.total_noptime,
        base.total_stdtime,
        base.total_qty,
        base.total_subjectivetime,
        base.total_objectivetime,
        base.ngay_quy_doi,
        dept.production_line_name,
        dept.production_process_id,
        dept.production_line_id,
        dept.department_name,
        dept.efficiency as efficiency_flag,  -- Tổ có tính năng suất hay không
        
        -- Tính các metrics cơ bản (tối ưu với CTE để tránh tính lại nhiều lần)
        coalesce(base.total_giolam, 0) - coalesce(base.total_noptime, 0) as total_targettime,
        coalesce(base.total_stdtime, 0) + coalesce(base.total_objectivetime, 0) 
            - coalesce(base.total_subjectivetime, 0) as total_actualtime,
        base.nang_suat
    from base
    left join {{ ref('dim_date_productivity') }} d 
        on d.date_day = base.efficiency_date
    left join {{ ref('dim_employee') }} e 
        on e.employee_id = base.employee_id
    left join {{ ref('dim_departments') }} dept
        on dept.department_id = base.department_id
        and dept.production_line_name = base.production_line_name
        and dept.production_process_id = base.production_process_id
        and dept.production_line_id = base.production_line_id
        and dept.department_name = base.department_name
),

fact_with_metrics as (
    select
        *,
        -- Năng suất mỗi ngày
        coalesce(
            total_actualtime / nullif(total_targettime, 0),
            0
        ) as daily_efficiency,
        
        -- % OT
        case 
            when total_targettime = 0 then 0
            else (coalesce(ot_nt, 0) + coalesce(ot_cn, 0))::numeric / nullif(total_targettime, 0)
        end as ot_percentage,
        
        -- Tính thâm niên (tháng) - chỉ tính 1 lần
        (date_part('year', ngay_quy_doi) * 12 + date_part('month', ngay_quy_doi))
            - (date_part('year', employee_start_date) * 12 + date_part('month', employee_start_date)) 
            as seniority_months
    from fact_base
),

fact_with_seniority as (
    select
        *,
        -- Phân nhóm thâm niên (sử dụng seniority_months đã tính)
        case
            when seniority_months <= 3 then '0 - 3'
            when seniority_months <= 5 then '4 - 5'
            when seniority_months <= 6 then '5 - 6'
            when seniority_months <= 12 then '7 - 12'
            else '> 1 năm'
        end as seniority_range
    from fact_with_metrics
),

monthly_aggregates as (
    select
        employee_key,
        productivity_month_year,
        month_key,
        sum(total_actualtime) as monthly_actualtime,
        sum(total_targettime) as monthly_targettime
    from fact_with_seniority
    group by employee_key, productivity_month_year, month_key
),

fact_with_monthly as (
    select
        f.*,
        ma.monthly_actualtime,
        ma.monthly_targettime,
        -- Tính monthly_efficiency một lần duy nhất
        case 
            when coalesce(ma.monthly_targettime, 0) = 0 then null
            else (ma.monthly_actualtime::numeric / ma.monthly_targettime::numeric)
        end as monthly_efficiency
    from fact_with_seniority f
    left join monthly_aggregates ma
        on ma.employee_key = f.employee_key
        and ma.productivity_month_year = f.productivity_month_year
        and ma.month_key = f.month_key
),

fact_with_prev_month as (
    select
        *,
        lag(monthly_efficiency) over (
            partition by employee_key 
            order by month_key
        ) as prev_month_efficiency
    from fact_with_monthly
),

-- Evaluation thresholds - có thể tách ra config nếu cần
evaluation_rules as (
    select '0 - 3' as seniority_range, null::numeric as threshold, 'Chưa tính' as default_status
    union all select '4 - 5', 0.2, null
    union all select '5 - 6', 0.3, null
    union all select '6 - 7', 0.4, null
    union all select '7 - 12', 0.5, null
    union all select '> 1 năm', 0.65, null
),

fact_with_evaluation as (
    select
        f.*,
        -- Sử dụng monthly_efficiency đã tính, không tính lại
        case 
            when f.seniority_range = '0 - 3' then 'Chưa tính'
            when f.monthly_efficiency is null or f.monthly_efficiency < 0 then 'Không làm'
            when er.threshold is not null and f.monthly_efficiency >= er.threshold then 'Đạt'
            when er.threshold is not null and f.monthly_efficiency < er.threshold then 'Không Đạt'
            else 'Check'
        end as evaluation,
        -- Evaluation plus points
        case
            when f.seniority_months in (1, 2, 3) then 3
            when f.seniority_months = 4 then 2
            when f.seniority_months = 5 then 1
            else 0
        end as evaluation_plus
    from fact_with_prev_month f
    left join evaluation_rules er
        on er.seniority_range = f.seniority_range
),

-- Tính accumulate 3 tháng
evaluation_flags as (
    select
        employee_key,
        month_key,
        max(case when evaluation = 'Đạt' then 1 else 0 end) as evaluation_flag
    from fact_with_evaluation
    group by employee_key, month_key
),

accumulate_3m as (
    select
        employee_key,
        month_key,
        evaluation_flag,
        sum(evaluation_flag) over (
            partition by employee_key
            order by month_key
            rows between 2 preceding and current row
        ) as accumulate_3m
    from evaluation_flags
)

select
    f.*,
    -- Convert evaluation thành số
    case when f.evaluation = 'Đạt' then 1 else 0 end as evaluation_flag,
    a.accumulate_3m as achieve_3months,
    (a.accumulate_3m + f.evaluation_plus) as evaluation_3months,
    hc.time_max_str,
    hc.time_min_str
from fact_with_evaluation f
left join accumulate_3m a
    on a.employee_key = f.employee_key
    and a.month_key = f.month_key
left join {{ ref('stg_hr_checkinout') }} hc
    on hc.emp_id = f.employee_id
    and hc.check_in_out_date = f.efficiency_date::date

