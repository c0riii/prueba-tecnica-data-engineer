"""DAG de la tercera parte de la prueba técnica."""

from datetime import datetime, timedelta

# DummyOperator se eliminó en Airflow 3. EmptyOperator es su sustituto.
from airflow.providers.standard.operators.empty import EmptyOperator as DummyOperator
from airflow.sdk import DAG

N = 6  # Número de tareas task_n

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
    start = DummyOperator(task_id="start")
    end = DummyOperator(task_id="end")

    start >> end

    # Crea task_1, task_2... task_N.
    tasks = [DummyOperator(task_id=f"task_{n}") for n in range(1, N + 1)]

    # La lista empieza en la posición 0, así que task_1 está en tasks[0].
    odd_tasks = tasks[0::2]  # task_1, task_3, task_5...
    even_tasks = tasks[1::2]  # task_2, task_4, task_6...

    # Cada tarea par depende de todas las impares.
    for even_task in even_tasks:
        odd_tasks >> even_task

    # Las task_n se ejecutan entre start y end.
    start >> odd_tasks
    even_tasks >> end
