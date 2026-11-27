FROM apache/airflow:2.10.5-python3.11
RUN pip install --no-cache-dir 'apache-airflow==2.10.5' pandas==2.2.3 psycopg2-binary==2.9.10
