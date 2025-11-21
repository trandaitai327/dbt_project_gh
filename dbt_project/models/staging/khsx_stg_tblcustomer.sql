SELECT
    "CustomerCode" AS customer_code,
    "CustomerName" AS customer_name,
    "CustomerType" AS customer_type,
    "ProvinceCode" AS province_code,
    "ContractDate" AS contract_date,
    "LastModifinedDate" AS last_modified_date
FROM {{ source('raw', 'tblCustomer') }}
