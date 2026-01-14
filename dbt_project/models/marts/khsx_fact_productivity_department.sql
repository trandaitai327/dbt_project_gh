with fact as (
    select 
        *
    from {{ ref('fact_productivity') }}
    where efficiency = 'TÍNH NĂNG SUẤT'
    and is_leader = 0
    and total_stdtime is not null
    and total_stdtime > 0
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
        sum(total_targettime) as total_gio_lam_cua_to,
        count(distinct employee_id) as total_emps_department
    from fact
    group by 1, 2, 3, 4

),

emps_agg as (
    select 
        r.*,
        l.total_emps
    from production_process_id_group l
    join department_name_group r
    on l.efficiency_date = r.efficiency_date
    and l.production_process_id = r.production_process_id
),

dim_bag as (
    select
        bag_number,
        actual_qty_adj,
        qty_adj_tsx_out,
        qty_adj_xsx_out,
        waiting_casting_date_key,
        casting_date_target_key,
        finish_date_key,
        polishing_date_key,
        not_casting,
        is_order_mf,
        is_serve_casting,
        department_name,
        department_name_wax

    from {{ ref("khsx_dim_bag") }}

),

polishing_target_agg as (
    select
        department_name, 
        finish_date_key,
        sum(actual_qty_adj) as out_xsx_target
    from dim_bag
    group by department_name, finish_date_key
),

casting_target_agg as (
    select
        department_name_wax, 
        casting_date_target_key,
        sum(actual_qty_adj) as out_tsx_target
    from dim_bag
    where not_casting = 0
    and is_order_mf = 0
    and is_serve_casting = 0
    group by department_name_wax, casting_date_target_key
),


polishing_agg as (
    select
        department_name, 
        polishing_date_key,
        count(bag_number) as num_bag_polish,
        sum(qty_adj_xsx_out) as total_qty_adj_xsx_out
    from dim_bag
    group by department_name, polishing_date_key
),

casting_agg as (
    select
        department_name_wax, 
        waiting_casting_date_key,
        count(bag_number) as num_bag_casting,
        sum(qty_adj_tsx_out) as total_qty_adj_tsx_out
    from dim_bag
    where not_casting = 0
    and is_order_mf = 0
    and is_serve_casting = 0
    group by department_name_wax, waiting_casting_date_key
),

joined_polishing_agg as (
    select
        l.*,
        r.total_qty_adj_xsx_out,
        r.num_bag_polish
    from emps_agg l
    left join polishing_agg r
    on l.efficiency_date_key = r.polishing_date_key
    and l.department_name = r.department_name
), 

joined_casting_agg as (
    select
        l.*,
        r.total_qty_adj_tsx_out,
        r.num_bag_casting
    from joined_polishing_agg l
    left join casting_agg r
    on l.efficiency_date_key = r.waiting_casting_date_key
    and l.department_name = r.department_name_wax
),

joined_polishing_target as (
    select 
        l.*,
        r.out_xsx_target
    from joined_casting_agg l
    left join polishing_target_agg r
    on l.efficiency_date_key = r.finish_date_key
    and l.department_name = r.department_name
),

joined_casting_target as (
    select 
        l.*,
        r.out_tsx_target
    from joined_polishing_target l
    left join casting_target_agg r
    on l.efficiency_date_key = r.casting_date_target_key
    and l.department_name = r.department_name_wax
)

select *
from joined_casting_target