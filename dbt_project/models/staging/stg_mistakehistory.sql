

with mistakehistory as (

    select 
        mh."Code"                       as code,
        mh."MistakeDate"                as mistake_date,
        mh."MistakeCode"                as mistake_code,
        mh."Remarks"                    as remarks,
        upper(mh."BagNumber")           as bag_number,
        mh."MistakeQty"                 as mistake_qty,
        mh."BrokenStoneQty"             as broken_stone_qty,
        mh."Repair"                     as repair,
        mh."Recast"                     as recast,
        mh."Easy"                       as easy,
        mh."Hard"                       as hard,
        mh."Subjective"                 as subjective,
        mh."Objective"                  as objective,
        mh."WorkerID"                   as worker_id,
        mh."WorkerName"                 as worker_name,
        mh."Times"                      as times,
        mh."Department"                 as department,
        mh."GDepartment"                as g_department,
        mh."BagQty"                     as bag_qty,
        mh."ValidatedMistakeSubj"       as validated_mistake_subj,
        mh."WorkerIDSubj"               as worker_id_subj,
        mh."WorkerNameSubj"             as worker_name_subj,
        m."MistakeName"                 as mistake_name,
         mh."WCCode"                 as wc_code,
         mh."InputUser"                 as input_user
    from {{ source('cdc','tblMistakeHistory') }} mh
    left join {{ source('raw','tblMistake') }} m 
        on mh."MistakeCode" = m."MistakeCode"
    where extract(year from mh."MistakeDate") > 2023
)

select * from mistakehistory
