"""Carga las brechas en BigQuery tal como llegan de la API."""

from datetime import datetime, timezone

from google.cloud import bigquery

# Defino el esquema a mano para no depender de la detección automática.
SCHEMA = [
    bigquery.SchemaField("Name", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("Title", "STRING"),
    bigquery.SchemaField("Domain", "STRING"),
    bigquery.SchemaField("BreachDate", "DATE"),
    bigquery.SchemaField("AddedDate", "TIMESTAMP"),
    bigquery.SchemaField("ModifiedDate", "TIMESTAMP"),
    bigquery.SchemaField("PwnCount", "INTEGER"),
    bigquery.SchemaField("Description", "STRING"),
    bigquery.SchemaField("LogoPath", "STRING"),
    bigquery.SchemaField("Attribution", "STRING"),
    bigquery.SchemaField("DisclosureUrl", "STRING"),
    bigquery.SchemaField("DataClasses", "STRING", mode="REPEATED"),
    bigquery.SchemaField("IsVerified", "BOOLEAN"),
    bigquery.SchemaField("IsFabricated", "BOOLEAN"),
    bigquery.SchemaField("IsSensitive", "BOOLEAN"),
    bigquery.SchemaField("IsRetired", "BOOLEAN"),
    bigquery.SchemaField("IsSpamList", "BOOLEAN"),
    bigquery.SchemaField("IsMalware", "BOOLEAN"),
    bigquery.SchemaField("IsSubscriptionFree", "BOOLEAN"),
    bigquery.SchemaField("IsStealerLog", "BOOLEAN"),
    bigquery.SchemaField("ingestion_ts", "TIMESTAMP", mode="REQUIRED"),
]


class BigQueryLoader:
    """Crea el dataset si no existe y añade cada descarga a la tabla."""

    def __init__(self, dataset: str, table: str, location: str = "EU") -> None:
        self.client = bigquery.Client(location=location)
        self.dataset_id = f"{self.client.project}.{dataset}"
        self.table_id = f"{self.dataset_id}.{table}"
        self.location = location

    def create_dataset(self) -> None:
        """Crea el dataset. Si ya existe, no hace nada."""
        dataset = bigquery.Dataset(self.dataset_id)
        dataset.location = self.location
        self.client.create_dataset(dataset, exists_ok=True)

    def load(self, breaches: list[dict]) -> int:
        """Añade las brechas a la tabla y devuelve las filas cargadas."""
        # Uso la misma marca de tiempo para todas las filas de una carga.
        ingestion_ts = datetime.now(timezone.utc).isoformat()
        rows = [{**breach, "ingestion_ts": ingestion_ts} for breach in breaches]

        job_config = bigquery.LoadJobConfig(
            schema=SCHEMA,
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
            ignore_unknown_values=True,
        )
        job = self.client.load_table_from_json(
            rows, self.table_id, job_config=job_config
        )
        job.result()  # Espero a que termine para detectar si falla
        return job.output_rows
