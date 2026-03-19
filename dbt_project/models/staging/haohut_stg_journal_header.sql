with journal_header AS
(
    select
        "Facility"              as facility,
        "JournalID"             as journal_id,
        case 
            when "FromDate" is not null 
            then ("FromDate"::date) 
            else null 
        end as from_date,
        case 
            when "ToDate" is not null 
            then ("ToDate"::date) 
            else null 
        end as to_date,
        "WorkerID"              as worker_id,
        "WorkerTeam"             as worker_team,
        "WorkerName"             as worker_name,
        "WorkerDepartment"       as worker_department,
        "Status"                as status,
        "Sites"                 as sites,
        "ProductionProcess"     as production_process,
        'JournalHeader'     as source
    from {{ source('cdc', 'JournalHeader') }}

    union all
    select
        "Facility"              as facility,
        "JournalID"             as journal_id,
        case 
            when "FromDate" is not null 
            then ("FromDate"::date) 
            else null 
        end as from_date,
        case 
            when "ToDate" is not null 
            then ("ToDate"::date) 
            else null 
        end as to_date,
        "WorkerID"              as worker_id,
        "WorkerTeam"             as worker_team,
        "WorkerName"             as worker_name,
        "WorkerDepartment"       as worker_department,
        "Status"                as status,
        "Sites"                 as sites,
        "ProductionProcess"     as production_process,
        'JournalHeader2026'     as source

    from {{ source('cdc', 'JournalHeader2026') }}


    union all
    select
        "Facility"              as facility,
        "JournalID"             as journal_id,
        case 
            when "FromDate" is not null 
            then ("FromDate"::date) 
            else null 
        end as from_date,
        case 
            when "ToDate" is not null 
            then ("ToDate"::date) 
            else null 
        end as to_date,
        "WorkerID"              as worker_id,
        "WorkerTeam"             as worker_team,
        "WorkerName"             as worker_name,
        "WorkerDepartment"       as worker_department,
        "Status"                as status,
        "Sites"                 as sites,
        "ProductionProcess"     as production_process,
        'JournalHeader2025'     as source

    from {{ source('raw', 'JournalHeader2025') }}

)

select *
from journal_header





