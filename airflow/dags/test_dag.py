"""DAG de la tercera parte de la prueba técnica."""

from datetime import datetime, timedelta

from airflow.sdk import DAG

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(1900, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(seconds=5)
}

with DAG(
    dag_id="test",
    default_args=default_args,
    schedule="0 3 * * *",  # Cada día a las 03:00 UTC
    catchup=False,  # Sin esto, ejecutaría todos los días desde 1900
) as dag:
    pass
