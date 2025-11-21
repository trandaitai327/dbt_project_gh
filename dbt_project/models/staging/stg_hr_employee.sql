with source as (
    select * 
    from {{ source('raw', 'HR_tblEmployee') }}
),

renamed as (
    select
        "EmpID"                        as emp_id,
        "FirstName"                    as first_name,
        "LastName"                     as last_name,
        "FullName"                     as full_name,
        "CommonNames"                  as common_names,
        "NickName"                     as nick_name,
        "IdentifierCode"               as identifier_code,
        "DateOfIssue"                  as date_of_issue,
        "PlaceOfIssue"                 as place_of_issue,
        "TimekeepingCode"              as timekeeping_code,
        "WorkingStatusID"              as working_status_id,
        "Email"                        as email,
        "PhoneNumberCompany"           as phone_number_company,
        "PersonalPhoneNumber"          as personal_phone_number,
        "PhoneNumber"                  as phone_number,
        "Gender"                       as gender,
        "Birthday"                     as birthday,
        "PlaceOfBirth"                 as place_of_birth,
        "MaritalStatusID"              as marital_status_id,
        "Educational"                  as educational,
        "EducationID"                  as education_id,
        "Qualification"                as qualification,
        "NationalityID"                as nationality_id,
        "NationID"                     as nation_id,
        "ReligionID"                   as religion_id,
        "TemporaryCity"                as temporary_city,
        "TemporaryDistrict"            as temporary_district,
        "TemporaryWard"                as temporary_ward,
        "TemporaryAddress"             as temporary_address,
        "TemporaryResidenceAddress"    as temporary_residence_address,
        "PermanentCity"                as permanent_city,
        "PermanentDistrict"            as permanent_district,
        "PermanentWard"                as permanent_ward,
        "PermanentAddress"             as permanent_address,
        "PermanentResidence"           as permanent_residence,
        "CurrentCity"                  as current_city,
        "CurrentDistrict"              as current_district,
        "CurrentWard"                  as current_ward,
        "CurrentAddress"               as current_address,
        "CurrentResidence"             as current_residence,
        "RankID"                       as rank_id,
        "PositionID"                   as position_id,
        "PositionTypeID"               as position_type_id,
        "DirectManagement"             as direct_management,
        "IndirectManagement"           as indirect_management,
        "DateStartWork"                as date_start_work,
        "DateContractWork"             as date_contract_work,
        "DateEndWork"                  as date_end_work,
        "Notes"                        as notes,
        "CreateUser"                   as create_user,
        "CreateDate"                   as create_date,
        "LatestModifyUser"             as latest_modify_user,
        "LatestModifyTime"             as latest_modify_time,
        "IsDiligent"                   as is_diligent,
        "IsSecurity"                   as is_security
    from source
),

cleaned_data as (
    select
        *,
        case
            when education_id ~ '^[0-9]{1,2}/12$' then education_id
            else educational
        end as educational_clean,

        case
            when education_id ~ '^[0-9]{1,2}/12$' then null
            else education_id
        end as education_id_clean
    from renamed
)

select
    *,
    
    extract(year from age(current_date, birthday)) as age_years,
    (extract(year from age(current_date, date_start_work)) * 12 
     + extract(month from age(current_date, date_start_work))) as seniority_months
from cleaned_data
