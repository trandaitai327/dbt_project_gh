with fact as (
    select 
        *
    from {{ ref('fact_productivity') }}
    where efficiency = 'TÍNH NĂNG SUẤT'
),

production_process_id_group as (
    select 
        production_process_id, 
        efficiency_date,
        count(distinct employee_id) as total_emps
    from fact
    group by production_process_id, efficiency_date
),

department_name_group as (
    select
        CAST(TO_CHAR(efficiency_date, 'YYYYMMDD') AS INT) AS efficiency_date_key,
        efficiency_date,
        department_name,  --department_name
        production_process_id,
        sum(total_giolam) as total_gio_lam_cua_to,
        sum(total_giolam) * 60 as total_phut_lam_cua_to,
        count(distinct employee_id) as total_emps_department
    from fact
    group by 1, 2, 3, 4

),

final as (
    select 
        r.*,
        l.total_emps
    from production_process_id_group l
    join department_name_group r
    on l.efficiency_date = r.efficiency_date
    and l.production_process_id = r.production_process_id
)

select *
from final