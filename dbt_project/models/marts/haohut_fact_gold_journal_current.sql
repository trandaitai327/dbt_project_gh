with hist as (
    select
        a.sites,
        b.worker_team,
        sum(a.qty) as total_qty,
        sum(a.total_weight_in) as total_weight_in,
        sum(a.total_weight_out) as total_weight_out,
        sum(a.total_removed_weight) as total_loss_weight,
        --
        sum(a.reject_weight) as total_reject_weight,
        sum(a.dust_weight) as total_dust_weight,

        --
        cast(sum(a.weight_24k_in) as numeric(18, 6)) as total_24k_in,
        cast(sum(a.weight_24k_out) as numeric(18, 6)) as total_24k_out,
        cast(sum(a.weight_24k_loss) as numeric(18, 6)) as total_24k_loss,
        cast(sum(a.reject_weight_24k) as numeric(18, 6)) as total_24k_reject,
        cast(sum(a.dust_weight_24k) as numeric(18, 6)) as total_24k_dust
    from {{ ref('haohut_stg_journal_history') }} a
    join {{ ref('haohut_stg_journal_header') }} b
        on a.journal_id = b.journal_id
       and a.facility = b.facility
    where a.facility = 'SIP'
      and a.metal_type = 'Gold'
      and a.dsp_status = '1000'
      and a.source = 'JournalHistory'
      and b.source = 'JournalHeader'
      and a.wc_name not ilike 'Soldering Wire'
    group by 1,2
),

evict as (
    select
        sites,
        worker_team,
        cast(sum(eviction_weight_24k) as numeric(18, 6)) as total_24k_refining
    from {{ ref('haohut_stg_eviction_gold') }}
    where eviction_date = TO_CHAR(current_date, 'YYYYMM')
    group by 1,2
),

final as (
    select
        h.*,
        e.total_24k_refining,
        h.total_24k_loss - coalesce(e.total_24k_refining,0) as real_loss_weight_after_refining,
        --
        case when h.total_24k_loss = 0 then 1  -- 100%
             else cast(
                    coalesce(e.total_24k_refining,0) / h.total_24k_loss as numeric(18, 6)  -- cast dữ liệu để load PBI không lỗi datatype
                )
        end as real_refining_rate,
        -- reject_per_weight_out
        CAST(
            ( coalesce(h.total_24k_reject,0)::numeric / h.total_24k_out::numeric ) as numeric(18,6)
        ) as reject_per_weight_out,
        -- dust_per_weight_out
        CAST(
            ( coalesce(h.total_24k_dust,0)::numeric / h.total_24k_out::numeric ) as numeric(18,6)
        ) as dust_per_weight_out
    from hist h
    left join evict e
        on h.worker_team = e.worker_team
       and h.sites = e.sites
)

select * from final
