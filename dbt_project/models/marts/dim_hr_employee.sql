select
emp_id,
full_name,
working_status_id,
gender,
birthday,
marital_status_id,
educational,
education_id,
date_start_work,
date_end_work,
educational_clean,
education_id_clean,
age_years,
seniority_months
from {{ref('stg_hr_employee')}}