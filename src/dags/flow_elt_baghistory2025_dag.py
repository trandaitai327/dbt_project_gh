from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.apache.spark.operators.spark_submit import SparkSubmitOperator

# -----------------------------------
# DAG Definition
# -----------------------------------
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='elt_baghistory2025_dag',
    default_args=default_args,
    description='ELT job: Extract from MSSQL -> Transform -> Load to PostgreSQL using Spark',
    schedule_interval= None, #'@daily',
    start_date=datetime(2025, 10, 15),
    catchup=False,
    tags=['spark', 'etl', 'mssql', 'postgres'],
) as dag:

    elt_baghistory2025 = SparkSubmitOperator(
        task_id='flow_elt_baghistory2025',
        application='/opt/airflow/jobs/elt_baghistory2025.py',  # đường dẫn trong container Airflow
        conn_id='spark_default',  # phải trỏ tới spark://spark-master:7077 trong Airflow Connections
        name='elt_baghistory2025_job',
        verbose=True,
    	jars='/opt/spark/custom-jars/mssql-jdbc-13.2.0.jre11.jar, /opt/spark/custom-jars/postgresql-42.7.2.jar',   # gửi kèm JAR
    	conf={
        	"spark.driver.extraClassPath": "/opt/spark/custom-jars/*",
        	"spark.executor.extraClassPath": "/opt/spark/custom-jars/*"
   	 },
        application_args=[],
        executor_cores=2,
        executor_memory='6g',
        driver_memory='2g',
    )

    elt_baghistory2025
