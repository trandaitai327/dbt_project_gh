# """
# Request Incremental DAG
# Daily batch processing for request data from API to Postgres
# """

# from datetime import datetime, timedelta
# from airflow.decorators import dag, task
# from airflow.models import Variable
# from airflow.operators.python import get_current_context
# import logging

# # Import your jobs
# import sys
# # sys.path.insert(0, '/opt/airflow')  # Adjust path as needed
# from jobs.base_request_crawler import RequestAPICrawler
# from jobs.base_request_etl import RequestETL
# from config.config_base_request import API_DOMAIN, API_TOKEN, GROUP_ID, POSTGRES_CONN_ID, DB_SCHEMA
# logger = logging.getLogger(__name__)


# default_args = {
#     'owner': 'data_team',
#     'depends_on_past': False,
#     'email_on_failure': True,
#     'email_on_retry': False,
#     'retries': 3,
#     'retry_delay': timedelta(minutes=5),
# }


# @dag(
#     dag_id='flow_load_base_request_detail_by_group',
#     default_args=default_args,
#     description='Incremental load of request data to Postgres',
#     schedule='0 1 * * *',  # Daily at 1 AM
#     start_date=datetime(2025, 12, 5),
#     catchup=False,
#     tags=['etl', 'incremental', 'requests'],
# )
# def request_incremental_pipeline():
#     """Request incremental ETL pipeline."""
    
#     @task()
#     def setup_tables():
#         """Create tables if not exist."""
#         logger.info("Setting up database tables")
#         etl = RequestETL(postgres_conn_id=POSTGRES_CONN_ID)
#         etl.create_table_if_not_exists(schema=DB_SCHEMA)
#         etl.create_form_fields_table_if_not_exists(schema=DB_SCHEMA)
#         return "Tables ready"
    
#     @task()
#     def determine_date_range():
#         """Determine the date range for incremental load."""
#         etl = RequestETL(postgres_conn_id=POSTGRES_CONN_ID)
        
#         # Get last created date from DB
#         last_update = etl.get_last_created_date(
#             group_id=GROUP_ID,
#             schema=DB_SCHEMA
#         )
        
#         # Get current execution date
#         context = get_current_context()
#         execution_date = context['execution_date']
#         to_date = execution_date.strftime('%d/%m/%Y')
        
#         # If no last update, use a default start date
#         if not last_update:
#             # Default: last 2 year
#             from_date = (execution_date - timedelta(days=730)).strftime('%d/%m/%Y')
#             logger.info(f"No previous data. Using default: {from_date} to {to_date}")
#         else:
#             from_date = last_update
#             logger.info(f"Incremental from: {from_date} to {to_date}")
        
#         return {
#             'from_date': from_date,
#             'to_date': to_date
#         }
    
#     @task()
#     def extract_requests(date_range: dict):
#         """Extract requests from API."""
#         logger.info(f"Extracting data for date range: {date_range}")
        
#         crawler = RequestAPICrawler(
#             domain=API_DOMAIN,
#             access_token=API_TOKEN
#         )
        
#         data = crawler.crawl_incremental(
#             group_id=GROUP_ID,
#             from_date=date_range['from_date'],
#             to_date=date_range['to_date']
#         )
        
#         logger.info(f"Extracted {len(data)} requests")
        
#         if not data:
#             logger.warning("No new data extracted")
#             return []
        
#         return data
    
#     @task()
#     def transform_and_validate(data: list):
#         """Transform and validate data."""
#         if not data:
#             logger.warning("No data to transform")
#             return []
        
#         # Add any business logic validation here
#         validated_data = []
#         for record in data:
#             # Example validation: check required fields
#             if record.get('id') and record.get('group_id'):
#                 validated_data.append(record)
#             else:
#                 logger.warning(f"Invalid record skipped: {record}")
        
#         logger.info(f"Validated {len(validated_data)} records")
#         return validated_data
    
#     @task()
#     def load_to_postgres(data: list):
#         """Load data to Postgres."""
#         if not data:
#             logger.warning("No data to load")
#             return {
#                 'status': 'skipped',
#                 'rows_affected': 0
#             }
        
#         etl = RequestETL(postgres_conn_id=POSTGRES_CONN_ID)
        
#         # Upsert main requests table
#         rows_main = etl.upsert_requests(data, schema=DB_SCHEMA)
        
#         # Upsert form fields table
#         rows_form = etl.upsert_form_fields(data, schema=DB_SCHEMA)
        
#         logger.info(f"Load completed: {rows_main} main records, {rows_form} form fields")
        
#         return {
#             'status': 'success',
#             'main_rows': rows_main,
#             'form_rows': rows_form,
#             'total_records': len(data)
#         }
    
#     @task()
#     def log_summary(load_result: dict):
#         """Log pipeline summary."""
#         logger.info("="*60)
#         logger.info("Pipeline Execution Summary")
#         logger.info("="*60)
#         logger.info(f"Status: {load_result.get('status', 'unknown')}")
#         logger.info(f"Main table rows: {load_result.get('main_rows', 0)}")
#         logger.info(f"Form fields rows: {load_result.get('form_rows', 0)}")
#         logger.info(f"Total records processed: {load_result.get('total_records', 0)}")
#         logger.info("="*60)
        
#         return load_result
    
#     # Define task dependencies
#     setup = setup_tables()
#     date_range = determine_date_range()
#     extracted = extract_requests(date_range)
#     validated = transform_and_validate(extracted)
#     loaded = load_to_postgres(validated)
#     summary = log_summary(loaded)
    
#     # Set dependencies
#     setup >> date_range >> extracted >> validated >> loaded >> summary


# # Instantiate the DAG
# dag_instance = request_incremental_pipeline()