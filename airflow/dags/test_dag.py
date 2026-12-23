"""Tercera parte de la prueba técnica: DAG de Airflow."""

from datetime import datetime, timedelta, timezone

# En Airflow 3 ya no existe DummyOperator, así que uso su sustituto.
from airflow.providers.standard.operators.empty import EmptyOperator as DummyOperator
from airflow.sdk import DAG, BaseOperator

N = 6  # Número de tareas task_n, se puede cambiar

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(1900, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(seconds=5)
}


class TimeDiff(BaseOperator):
    """Muestra en el log la diferencia entre diff_date y el momento actual."""

    def __init__(self, diff_date: datetime, **kwargs) -> None:
        super().__init__(**kwargs)
        self.diff_date = diff_date

    def execute(self, context) -> None:
        diff_date = self.diff_date
        if diff_date.tzinfo is None:  # Si no trae zona horaria, asumo UTC
            diff_date = diff_date.replace(tzinfo=timezone.utc)

        diff = datetime.now(timezone.utc) - diff_date
        verb = "Han pasado" if diff >= timedelta(0) else "Faltan"
        self.log.info("%s %s respecto a %s", verb, abs(diff), diff_date)


with DAG(
    dag_id="test",
    default_args=default_args,
    schedule="0 3 * * *",  # Cada día a las 03:00 UTC
    catchup=False,  # Para que no ejecute todos los días desde 1900
) as dag:
    start = DummyOperator(task_id="start")
    end = DummyOperator(task_id="end")

    start >> end

    # Creo task_1, task_2... task_N.
    tasks = [DummyOperator(task_id=f"task_{n}") for n in range(1, N + 1)]

    # La lista empieza en 0, así que las impares están en 0, 2, 4...
    odd_tasks = tasks[0::2]  # task_1, task_3, task_5...
    even_tasks = tasks[1::2]  # task_2, task_4, task_6...

    # Cada tarea par depende de todas las impares.
    for even_task in even_tasks:
        odd_tasks >> even_task

    # Coloco las task_n entre start y end.
    start >> odd_tasks
    even_tasks >> end

    time_diff = TimeDiff(task_id="time_diff", diff_date=datetime(2026, 1, 1))
    start >> time_diff >> end

# Apartado 5) ¿Qué es un Hook? ¿En qué se diferencia de una conexión?
#
# El hook es la interfaz que permite interactuar a los operadores (son como los "usuarios"
# del hook a través de la conexión) en código de alto nivel (sin que tengan que utilizar API). 
# Al final es código. Es una clase de Python que lee una conexión (ahora explico lo que es)
#  y se conecta al sistema, ofreciendo métodos para trabajar con él.
#
#  Una conexión es como la llave que te permite acceder. El hook la usa para saber donde
# acceder. Son datos: host, usuario, contraseña... para acceder a un sistema externo. 
# Por sí sola no hace nada. Necesita un hook.
#
# Por ejemplo, para el caso de Google BigQueryHook lee la conexión "google_cloud_default" 
# y permite lanzar consultas en BigQuery.
#
# Como analogía podría decirse que el hook es un cajero automático. La conexión es la 
# tarjeta de crédito, que permite identificar al usuario que quiere sacar o introducir 
# dinero en su cuenta. Y la persona o usuario que saca el dinero sería el operador. 
