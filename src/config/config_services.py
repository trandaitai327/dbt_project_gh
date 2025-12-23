"""File for DAGs related configs"""

from pyspark.conf import SparkConf
from pyspark.sql.types import *

"""────────────────────────────────────────────
SERVICE CONFIGURATIONS
────────────────────────────────────────────"""
"""Service addresses and URIs"""
class ServiceConfig:
    """Class for service configs"""
    def __init__(self, key: str):
        lookup = {
            "spark": ("spark", "spark-master", "7077"),
            "mssql": ("sqlserver", "172.17.92.7", "1433"),
            "postgres": ("postgresql", "172.17.90.120", "5432"),
        }
        try:
            self.service, self.hostname, self.port = lookup[key]
        except KeyError:
            raise ValueError("Invalid input key.")

    @property
    def addr(self):
        return f"{self.hostname}:{self.port}"

    @property
    def uri(self):
        return f"{self.service}://{self.addr}"

"""────────────────────────────────────────────
SPARK CONFIGURATION
────────────────────────────────────────────"""
"""Spark configs and schemas"""
def get_default_SparkConf() -> SparkConf:
    """Get a SparkConf object with some default values"""

    SPARK_CONF = ServiceConfig("spark")


    default_configs = [
        ("spark.sql.session.timeZone", "Asia/Ho_Chi_Minh"),
        ("spark.driver.extraClassPath", "/opt/spark/jars/*"),  # JDBC drivers mounted here
        ("spark.executor.extraClassPath", "/opt/spark/jars/*"),
        ("spark.sql.adaptive.enabled", "true"),
        ("spark.sql.shuffle.partitions", "8"),
        ("spark.sql.execution.arrow.pyspark.enabled", "true"),
    ]
        
    conf = SparkConf().setAll(default_configs)
    return conf

"""────────────────────────────────────────────
DATABASE CONNECTIONS
────────────────────────────────────────────"""
class DBConfig:
    """Contains JDBC connection information for source & destination databases."""

    MSSQL = {
        "url": f"jdbc:sqlserver://{ServiceConfig('mssql').addr};databaseName=Production_bck;encrypt=true;trustServerCertificate=true",
        "user": "devselect",
        "password": "Sip@123456",
        "driver": "com.microsoft.sqlserver.jdbc.SQLServerDriver",
        "table": "BagHistory2025",
    }

    POSTGRES = {
        "url": f"jdbc:postgresql://{ServiceConfig('postgres').addr}/postgres",
        "user": "postgres",
        "password": "postgres",
        "driver": "org.postgresql.Driver",
        "schema": "dev",
        "table": "baghistory2025",
    }

"""────────────────────────────────────────────
SPARK SCHEMAS
────────────────────────────────────────────"""
class SparkSchema:
    """Contains PySpark schemas used for structured reads."""

    def __init__(self):
        # Schema for BagHistory2025 (based on CREATE TABLE)
        self.raw_baghistory2025 = StructType([
            StructField("facility", StringType(), False),
            StructField("bagnumber", StringType(), False),
            StructField("bagline", IntegerType(), False),
            StructField("wccode", StringType(), True),
            StructField("wcname", StringType(), True),
            StructField("type", StringType(), True),
            StructField("currentid", StringType(), True),
            StructField("workerin", StringType(), True),
            StructField("workerout", StringType(), True),
            StructField("forworker", StringType(), True),
            StructField("qty", DoubleType(), True),
            StructField("datein", TimestampType(), True),
            StructField("dateout", TimestampType(), True),
            StructField("weightin", DoubleType(), True),
            StructField("weightout", DoubleType(), True),
            StructField("stoneqty", IntegerType(), True),
            StructField("stoneweight", DoubleType(), True),
            StructField("rejectqty", IntegerType(), True),
            StructField("rejectweight", DoubleType(), True),
            StructField("dustweight", DoubleType(), True),
            StructField("dspstatus", IntegerType(), True),
            StructField("stoneweightws", DoubleType(), True),
            StructField("stonereject", DoubleType(), True),
            StructField("sites", StringType(), True),
            StructField("productionprocess", StringType(), True),
            StructField("repairqty", IntegerType(), True),
            StructField("repairremark", StringType(), True),
            StructField("line", StringType(), True),
            StructField("baglineidentity", IntegerType(), True),
        ])
