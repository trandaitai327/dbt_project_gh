from config.config_services import DBConfig, SparkSchema, get_default_SparkConf
from pyspark.sql import SparkSession

conf = get_default_SparkConf()
spark = SparkSession.builder.config(conf=conf).getOrCreate()

# Read from MSSQL
df = spark.read.jdbc(
    url=DBConfig.MSSQL["url"],
    table=DBConfig.MSSQL["table"],
    properties={
        "user": DBConfig.MSSQL["user"],
        "password": DBConfig.MSSQL["password"],
        "driver": DBConfig.MSSQL["driver"],
    }
)

# Write to PostgreSQL
df.write.jdbc(
    url=DBConfig.POSTGRES["url"],
    table=f"{DBConfig.POSTGRES['schema']}.{DBConfig.POSTGRES['table']}",
    mode="overwrite",
    properties={
        "user": DBConfig.POSTGRES["user"],
        "password": DBConfig.POSTGRES["password"],
        "driver": DBConfig.POSTGRES["driver"],
    }
)
