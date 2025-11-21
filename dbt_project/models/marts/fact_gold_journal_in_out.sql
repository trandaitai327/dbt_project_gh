with hist as (
    select
        a.sites,
        b.worker_team,
        a.journal_id,
        sum(a.qty) as total_qty,
        sum(a.total_weight_in) as total_weight_in,
        sum(a.total_weight_out) as total_weight_out,
        sum(a.total_removed_weight) as total_loss_weight,
        sum(a.total_weight_in * a.year_gold) / 99.99 as total_24k_weight_in,
        sum(a.total_weight_out * a.year_gold) / 99.99 as total_24k_weight_out,
        sum(a.total_removed_weight * a.year_gold) / 99.99 as total_24k_loss_weight
    from {{ ref('haohut_stg_journal_history') }} a
    join {{ ref('haohut_stg_journal_header') }} b
        on a.journal_id = b.journal_id
       and a.facility = b.facility
    where a.facility = 'SIP'
      and a.metal_type = 'Gold'
      and a.dsp_status = '1000'
    group by 1,2,3
),

evict as (
    select
        sites,
        worker_team,
        sum(weight * year_gold) / 99.99 as refining_24k_weight
    from {{ ref('haohut_stg_eviction_gold') }}
    where eviction_date = TO_CHAR(current_date, 'YYYYMM')
    group by 1,2
),

final as (
    select
        h.*,
        e.refining_24k_weight,
        h.total_24k_loss_weight - coalesce(e.refining_24k_weight,0) as real_loss_weight,
        case when h.total_24k_loss_weight = 0 then 100
             else 100 * coalesce(e.refining_24k_weight,0) / h.total_24k_loss_weight
        end as real_refining_rate
    from hist h
    left join evict e
        on h.worker_team = e.worker_team
       and h.sites = e.sites
)

select * from final
