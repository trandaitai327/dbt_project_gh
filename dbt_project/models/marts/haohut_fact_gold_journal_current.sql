with hist as (
    select
        a.sites,
        b.worker_team,
        sum(a.qty) as total_qty,
        sum(a.total_weight_in) as total_weight_in,
        sum(a.total_weight_out) as total_weight_out,
        sum(a.total_removed_weight) as total_loss_weight,
        sum(a.reject_weight) as total_reject_weight,
        sum(a.dust_weight) as total_dust_weight,


        sum(a.weight_24k_in) as total_24k_weight_in,
        sum(a.weight_24k_out) as total_24k_weight_out,
        sum(a.weight_24k_loss) as total_24k_loss_weight,
        sum(a.reject_weight_24k) as total_reject_weight_24k,
        sum(a.dust_weight_24k) as total_dust_weight_24k
    from {{ ref('haohut_stg_journal_history') }} a
    join {{ ref('haohut_stg_journal_header') }} b
        on a.journal_id = b.journal_id
       and a.facility = b.facility
    where a.facility = 'SIP'
      and a.metal_type = 'Gold'
      and a.dsp_status = '1000'
      and a.source = 'JournalHistory'
      and b.source = 'JournalHeader'
    group by 1,2
),

evict as (
    select
        sites,
        worker_team,
        sum(eviction_weight_24k) as refining_24k_weight
    from {{ ref('haohut_stg_eviction_gold') }}
    where eviction_date = TO_CHAR(current_date, 'YYYYMM')
    group by 1,2
),

final as (
    select
        h.*,
        e.refining_24k_weight,
        h.total_24k_loss_weight - coalesce(e.refining_24k_weight,0) - coalesce(h.total_reject_weight_24k,0) - coalesce(h.total_dust_weight_24k,0) as real_loss_weight_after_all,
        h.total_24k_loss_weight - coalesce(e.refining_24k_weight,0) as real_loss_weight_after_refining,
        --
        case when h.total_24k_loss_weight = 0 then 100
             else coalesce(e.refining_24k_weight,0) / h.total_24k_loss_weight
        end as real_refining_rate,
        --
        case when h.total_24k_loss_weight = 0 then 100
             else ( coalesce(e.refining_24k_weight,0) + coalesce(h.total_reject_weight_24k,0) + coalesce(h.total_dust_weight_24k,0) ) / h.total_24k_loss_weight
        end as real_refining_after_all_rate
    from hist h
    left join evict e
        on h.worker_team = e.worker_team
       and h.sites = e.sites
)

select * from final
