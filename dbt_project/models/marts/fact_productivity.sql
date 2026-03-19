

with base as (
    select *,
    CASE
    WHEN EXTRACT(DAY FROM efficiency_date) >= 25
        THEN DATE_TRUNC('month', efficiency_date + INTERVAL '1 month')
    ELSE DATE_TRUNC('month', efficiency_date)
END AS ngay_quy_doi

    --concat( department_id,production_line_name,production_process_id) as link_department
         from {{ ref('stg_productivity_factory') }}
),
fact as (
    select
        coalesce(d.date_day, base.efficiency_date::date) as date_key,
        date_trunc('month', coalesce(d.date_day, base.efficiency_date::date))::date as month_key,   -- partition theo tháng
        e.employee_key,
        e.is_leader, -- is_leader = 1: tổ trưởng/ tổ phó
        dept.department_key,
        base.employee_id,
        base.efficiency_date,
        --pl.productionline_key,
        --base.link_department,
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

        dept.production_line_name ,
        dept.production_process_id ,
        dept.production_line_id,
        dept.department_name ,

        -- Tính target và actual
        coalesce(base.total_giolam,0) - coalesce(base.total_noptime,0) as total_targettime,
        coalesce(base.total_stdtime,0) + coalesce(base.total_objectivetime,0) - coalesce(base.total_subjectivetime,0) as total_actualtime,


        -- Năng suất mỗi ngày
        coalesce(
            (coalesce(base.total_stdtime,0) + coalesce(base.total_objectivetime,0) - coalesce(base.total_subjectivetime,0))
            /
            nullif(coalesce(base.total_giolam,0) - coalesce(base.total_noptime,0), 0),
        0) as daily_efficiency,
        -- % OT 
        case 
            when coalesce(base.total_giolam,0) - coalesce(base.total_noptime,0) = 0 then 0
            else (coalesce(base.ot_nt,0) + coalesce(base.ot_cn,0))::numeric
                 / nullif(coalesce(base.total_giolam,0) - coalesce(base.total_noptime,0), 0)
        end as ot_percentage,  

        base.nang_suat,
        dept.efficiency as efficiency, -- Tổ có tính năng suất hay không (Yes/No)

        -- Tính thâm niên
        (date_part('year', base.ngay_quy_doi) * 12 + date_part('month', base.ngay_quy_doi))
        - (date_part('year', e.start_date) * 12 + date_part('month', e.start_date)) as seniority_months,

        -- Phân nhóm thâm niên
        case
            when ((date_part('year', base.ngay_quy_doi) * 12 + date_part('month', base.ngay_quy_doi))
                  - (date_part('year', e.start_date) * 12 + date_part('month', e.start_date))) <= 3 then '0 - 3'
            when ((date_part('year', base.ngay_quy_doi) * 12 + date_part('month', base.ngay_quy_doi))
                  - (date_part('year', e.start_date) * 12 + date_part('month', e.start_date))) <= 5 then '4 - 5'
            when ((date_part('year', base.ngay_quy_doi) * 12 + date_part('month', base.ngay_quy_doi))
                  - (date_part('year', e.start_date) * 12 + date_part('month', e.start_date))) <= 6 then '5 - 6'
            when ((date_part('year', base.ngay_quy_doi) * 12 + date_part('month', base.ngay_quy_doi))
                  - (date_part('year', e.start_date) * 12 + date_part('month', e.start_date))) <= 12 then '7 - 12' 
            else '> 1 năm'
        end as seniority_range  

    from base 
    left join {{ ref('dim_date_productivity') }} d on d.date_day = base.efficiency_date::date
    left join {{ ref('dim_employee') }} e on e.employee_id = base.employee_id
    --left join {{ ref('dim_department') }} dept on dept.department_id = base.department_id and dept.production_process_id = base.production_process_id
    left join {{ ref('dim_departments') }} dept --and production_line_name 
    on dept.department_id = base.department_id 
    and dept.production_line_name =base.production_line_name 
    and dept.production_process_id = base.production_process_id 
    and dept.production_line_id=base.production_line_id 
    and dept.department_name =base.department_name 
    --left join {{ ref('dim_productionline') }} pl on pl.productionline_id = base.production_line_id
),
-- transform đ
-- left
add_protivity_month as (
    select *,
    -- Tháng năng suất (từ 25 tháng trước đến 24 tháng này) 
    case
        when date_key is not null and extract(day from date_key) >= 25 
            then to_char(date_key + interval '1 month', 'YYYY-MM')
        when date_key is not null
            then to_char(date_key, 'YYYY-MM')
        else null
    end as productivity_month_year, 
      case 
        when date_key is not null and extract(day from date_key) >= 25
            then to_char(date_key + interval '1 month', 'MM')
        when date_key is not null
            then to_char(date_key, 'MM')
        else null
    end as productivity_month 
    from fact  
) 
,
temp as (
    select * from add_protivity_month 

),
with_month as (
    select
        add_protivity_month.*,
        sum(add_protivity_month.total_actualtime) over (
            partition by add_protivity_month.employee_key, add_protivity_month.productivity_month_year
        ) as monthly_actualtime,
        sum(add_protivity_month.total_targettime) over (
            partition by add_protivity_month.employee_key, add_protivity_month.productivity_month_year
        ) as monthly_targettime 
    from add_protivity_month                     
),
with_eff as (
    select
        with_month.*,
        case 
            when coalesce(with_month.monthly_targettime, 0) = 0 then null
            else (with_month.monthly_actualtime::numeric / with_month.monthly_targettime::numeric)
        end as monthly_efficiency
    from with_month 



), 
with_prev as (
    select
        we.*,
        lag(we.monthly_efficiency) over (
            partition by we.employee_key order by we.month_key
        ) as prev_month_efficiency
    from with_eff we 
),
with_eval as (
    select
        with_prev.*,
        case 
            when with_prev.seniority_range = '0 - 3' then 'Chưa tính'
            when (coalesce(with_prev.monthly_actualtime, 0) / nullif(coalesce(with_prev.monthly_targettime, 0), 0)) < 0 
                or (coalesce(with_prev.monthly_actualtime, 0) / nullif(coalesce(with_prev.monthly_targettime, 0), 0)) is null 
                then 'Không làm'
            when with_prev.seniority_range = '4 - 5' and with_prev.monthly_efficiency >= 0.2 then 'Đạt'
            when with_prev.seniority_range = '4 - 5' and with_prev.monthly_efficiency < 0.2 then 'Không Đạt'
            when with_prev.seniority_range = '5 - 6' and with_prev.monthly_efficiency >= 0.3 then 'Đạt'
            when with_prev.seniority_range = '5 - 6' and with_prev.monthly_efficiency < 0.3 then 'Không Đạt'
            when with_prev.seniority_range = '6 - 7' and with_prev.monthly_efficiency >= 0.4 then 'Đạt'
            when with_prev.seniority_range = '6 - 7' and with_prev.monthly_efficiency < 0.4 then 'Không Đạt'
            when with_prev.seniority_range = '7 - 12' and with_prev.monthly_efficiency >= 0.5 then 'Đạt'
            when with_prev.seniority_range = '7 - 12' and with_prev.monthly_efficiency < 0.5 then 'Không Đạt'
            when with_prev.seniority_range = '> 1 năm' and with_prev.monthly_efficiency >= 0.65 then 'Đạt'
            when with_prev.seniority_range = '> 1 năm' and with_prev.monthly_efficiency < 0.65 then 'Không Đạt'
            else 'Check'
        end as evaluation,
        case
    when with_prev.seniority_months in (1,2,3) then 3
    when with_prev.seniority_months = 4 then 2
    when with_prev.seniority_months = 5 then 1
    else 0
end as evaluation_plus
    from with_prev 
)
,
accumulate as (
    select employee_key,month_key,max(case when evaluation = 'Đạt' then 1 else 0 end) as evaluation
    from with_eval 
    group by employee_key,month_key 

    
)
,  partition_table as (
    SELECT 
        employee_key,
        month_key, 
        evaluation, 
        SUM(evaluation) OVER (
            PARTITION BY employee_key
            ORDER BY month_key
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS accumulate_3m
    FROM accumulate 
) 

select 
    we.*,
    -- Convert evaluation thành số: 1 nếu Đạt, 0 nếu khác
    case when we.evaluation = 'Đạt' then 1 else 0 end as evaluation_flag,
    pt.accumulate_3m as achieve_3months,
    (pt.accumulate_3m+we.evaluation_plus) as evaluation_3months,
 hc.time_max_str, 
 hc.time_min_str,
 hc.is_training
from with_eval we 
left join partition_table pt 
on we.employee_key = pt.employee_key 
and we.month_key = pt.month_key
left join {{ ref('stg_hr_checkinout') }} hc 
on hc.emp_id = we.employee_id and we.efficiency_date::date = hc.check_in_out_date
where coalesce(hc.is_training, false) = false







