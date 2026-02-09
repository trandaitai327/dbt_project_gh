with jour_his as (
    select * 
    from {{ ref('haohut_stg_journal_history') }}
), 
-- lookups
dim_worker as (
    select * 
    from {{ ref('haohut_dim_worker_team') }}
), 

dim_wc as (
    select * 
    from {{ ref('haohut_dim_wcname') }}
), 

dim_jour as (
    select * 
    from {{ ref('haohut_dim_journal') }}
), 
dim_date as (
    select * from {{ ref('khsx_dim_date') }}
)


select
    -- movement surrogate key
    --md5(concat(jour_his.journal_id,'_',coalesce(jour_his.journal_line::text,''))) as movement_key,
    {{ dbt_utils.generate_surrogate_key(["jour_his.journal_id", "jour_his.journal_line"]) }} as movement_key,


    -- date from journal header if available, else use today
    coalesce(dim_date.date_key, extract(epoch from current_date)::int) as date_key,
    dim_jour.journal_key,
    dim_jour.journal_id,
    dim_worker.worker_team,
    dim_wc.wc_key,


    jour_his.qty,
    jour_his.total_weight_in as weight_in,
    jour_his.total_weight_out as weight_out,
    jour_his.total_removed_weight as loss_weight,
    jour_his.reject_weight,
    jour_his.dust_weight,


    jour_his.weight_24k_in,
    jour_his.weight_24k_out,
    jour_his.weight_24k_loss,
    jour_his.reject_weight_24k,
    jour_his.dust_weight_24k



from jour_his
inner join dim_jour on jour_his.journal_id = dim_jour.journal_id and jour_his.facility = dim_jour.facility
left join dim_worker on dim_jour.worker_team = dim_worker.worker_team 
-- and dim_jour.worker_id = dim_worker.worker_id 
-- and dim_jour.sites = dim_worker.sites and dim_jour.worker_department = dim_worker.worker_department
left join dim_wc on jour_his.wc_name = dim_wc.wc_name and jour_his.step_name = dim_wc.step_name and jour_his.production_process = dim_wc.production_process
left join dim_date on (date_trunc('month', coalesce(dim_jour.to_date, current_date))::date = dim_date.date) 
-- dựa vào ngày cuối có hiệu lực của sổ, để xác định sổ đó thuộc về tháng nào
-- nếu to_date null, tức là sổ chứa đóng, thì xem sổ đó thuộc về tháng hiện tại, sổ ở tháng nào thì đóng ở tháng đó
-- where dim_wc.wc_name not in ('Stone checking') --not ilike 'STONE CHECKING'