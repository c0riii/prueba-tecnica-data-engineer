# Prueba técnica · Data Engineer (GCP)

El objetivo de este pipeline es descargar el catálogo mundial de brechas de
seguridad de la API pública Have I Been Pwned y cargarlo en BigQuery. Después,
con una consulta SQL, elimino los duplicados y dejo los datos listos para
consultar.

## Flujo de datos

Have I Been Pwned (API) -> `SANDBOX_breach_pipeline` -> `INTEGRATION.integration_prueba_tecnica`

- **SANDBOX:** datos crudos, con la fecha y hora de cada carga. Puede contener
  la misma brecha varias veces.
- **INTEGRATION:** datos transformados, con una sola fila por brecha.

## Estado

| Parte | Apartado | Estado |
|---|---|---|
| 1 | Repositorio GitHub | Hecho |
| 2.1 | Script Python: API y BigQuery | Hecho |
| 2.2 | Carga en SANDBOX | Hecho |
| 2.3 | Transformación SQL | Hecho |
| 3 | DAG de Airflow | Hecho |

## Fuente de los datos

Los datos son de [Have I Been Pwned](https://haveibeenpwned.com), con licencia
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Solo uso el catálogo
de brechas: no descargo emails ni contraseñas.

## Credenciales

No he incluido ninguna clave en el repositorio. El script la lee de la variable
`GOOGLE_APPLICATION_CREDENTIALS`.

## Segunda parte: Python + GCP + BigQuery

### 1. Script de Python

Descarga las brechas de la API y las sube a BigQuery. Tiene dos clases:

- `BreachApiClient`, en `src/breach_pipeline/api_client.py`: descarga los datos.
- `BigQueryLoader`, en `src/breach_pipeline/bigquery_loader.py`: los sube a
  BigQuery.

Para ejecutarlo:

```bash
pip install -r requirements.txt
export GOOGLE_APPLICATION_CREDENTIALS="/ruta/a/la/clave.json"
PYTHONPATH=src python -m breach_pipeline.main
```

### 2. Carga en BigQuery

Los datos se cargan en `SANDBOX_breach_pipeline.breaches_raw`. El fichero que
genera la tabla es `src/breach_pipeline/bigquery_loader.py`.

![Tabla breaches_raw en BigQuery](docs/bigquery_sandbox.png)

### 3. Transformación

`sql/transform.sql` lee los datos de SANDBOX, elimina los duplicados, añade la
fecha de la transformación e inserta el resultado en
`INTEGRATION.integration_prueba_tecnica`. Uso un `MERGE` para que si lo ejecuto varias veces, no se generen duplicados.

Antes de la primera ejecución hay que crear la tabla de destino con
`sql/create_integration.sql`.

## Tercera parte: Airflow

El DAG `test` está en `airflow/dags/test_dag.py` e incluye todos los apartados:

1. Ejecución diaria a las 03:00 UTC con los argumentos por defecto indicados.
2. Tareas `start` y `end`.
3. Lista de tareas `task_n`, donde cada par depende de todas las impares.
4. Operador `TimeDiff` y una tarea que lo usa.
5. Respuesta sobre los Hooks, en un comentario al final del archivo.

Lo he probado con Airflow 3.4.1. Como en esa versión ya no existe
`DummyOperator`, uso su sustituto, `EmptyOperator`.
