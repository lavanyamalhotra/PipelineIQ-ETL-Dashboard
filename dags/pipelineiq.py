from datetime import datetime,timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys
sys.path.insert(0,'/app/scripts')
from etl import run
import os
with DAG('pipelineiq_ingest',start_date=datetime(2024,1,1),schedule='@daily',catchup=False,default_args={'retries':1,'retry_delay':timedelta(minutes=1)},max_active_runs=1) as dag:
    csv=PythonOperator(task_id='csv_etl',python_callable=run,op_args=['/app/data/dataset.csv'])
    def api_ingest():
        source=os.environ.get('SOURCE_API_URL','')
        if source: return run(source)
        return 'API not configured'
    api=PythonOperator(task_id='api_etl',python_callable=api_ingest)
    csv >> api
