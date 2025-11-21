with fm as (
    select * 
    from {{ ref('haohut_fact_gold_movement') }}
), 
fr as (
    select * 
    from {{ ref('haohut_fact_gold_refining') }}
), 
fm_group as (
    select 
        worker_team,
        date_key,

        -- EP KIỂU VỀ numeric(18,6)
        CAST(sum(weight_24k_in) AS numeric(18,6))       as total_24k_in,
        CAST(sum(weight_24k_out) AS numeric(18,6))      as total_24k_out,
        CAST(sum(weight_24k_loss) AS numeric(18,6))     as total_24k_loss,
        CAST(sum(reject_weight_24k) AS numeric(18,6))      as total_24k_reject,
        CAST(sum(dust_weight_24k) AS numeric(18,6))     as total_24k_dust
    from fm
    group by 1, 2
),
fr_group as (
    select 
        worker_team,
        date_key,
        CAST(sum(coalesce(fr.refining_24k_weight,0)) AS numeric(18,6)) as total_24k_refining
    from fr
    group by 1, 2
)


select
    fm_group.worker_team,
    fm_group.date_key,

    fm_group.total_24k_in,
    fm_group.total_24k_out,
    fm_group.total_24k_loss,
    fr_group.total_24k_refining,
    fm_group.total_24k_reject,
    fm_group.total_24k_dust,
    --
    CAST(
        fm_group.total_24k_loss 
        - coalesce(fr_group.total_24k_refining,0)
        AS numeric(18,6)
    ) as real_24k_loss_after_refining,

    -- refining_rate
    CAST(
        case 
            when fm_group.total_24k_loss = 0 
                then null
            else 
                coalesce(fr_group.total_24k_refining,0)::numeric
                / fm_group.total_24k_loss::numeric
        end
        AS numeric(18,6)
    ) as refining_rate,
    --
    -- real_24k_loss_after_all = total loss - refining - reject - dust
    CAST(
        fm_group.total_24k_loss 
        - fm_group.total_24k_reject
        - fm_group.total_24k_dust
        - coalesce(fr_group.total_24k_refining,0)
        AS numeric(18,6)
    ) as real_24k_loss_after_all,

    -- refining_all_rate
    CAST(
        case 
            when fm_group.total_24k_loss = 0 
                then null
            else 
                ( coalesce(fr_group.total_24k_refining,0)::numeric + fm_group.total_24k_reject + fm_group.total_24k_dust )
                / fm_group.total_24k_loss::numeric
        end
        AS numeric(18,6)
    ) as refining_all_rate

from fm_group
left join fr_group
    on fm_group.worker_team = fr_group.worker_team
    and fm_group.date_key = fr_group.date_key

