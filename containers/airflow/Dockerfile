FROM apache/airflow:2.10.5-python3.9

USER root

# ---- System dependencies ----
RUN apt-get update -y \
    && apt-get install -y --no-install-recommends \
        wget \
        curl \
        git \
        gcc \
        heimdal-dev \
        openjdk-17-jre-headless \
        ca-certificates \
    && apt-get autoremove -yqq \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ---- Install Apache Spark (version 3.5.7, Hadoop 3) ----
ENV SPARK_VERSION=3.5.7
ENV HADOOP_VERSION=3
ENV SPARK_HOME=/opt/spark
ENV PATH=$SPARK_HOME/bin:$PATH
ENV PYTHONPATH=$SPARK_HOME/python:$SPARK_HOME/python/lib/py4j-src.zip:$PYTHONPATH

RUN wget -q https://archive.apache.org/dist/spark/spark-${SPARK_VERSION}/spark-${SPARK_VERSION}-bin-hadoop${HADOOP_VERSION}.tgz -O /tmp/spark.tgz \
    && tar -xzf /tmp/spark.tgz -C /opt/ \
    && mv /opt/spark-${SPARK_VERSION}-bin-hadoop${HADOOP_VERSION} ${SPARK_HOME} \
    && rm /tmp/spark.tgz

# ---- Create logs dir for Spark ----
RUN mkdir -p /opt/spark/logs && chown -R airflow:root /opt/spark

USER airflow

# ---- Copy project source ----
COPY --chown=airflow . .

# ---- Install Python dependencies ----
RUN pip install --no-cache-dir -r requirments.txt

# # ---- Optional: initialize dbt dependencies ----
# RUN dbt deps --project-dir /opt/airflow/dbt_project

# ---- Verify Spark ----
RUN spark-submit --version
