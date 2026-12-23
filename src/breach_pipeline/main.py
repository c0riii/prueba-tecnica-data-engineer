"""Descarga las brechas de HIBP y las carga en el dataset SANDBOX."""

import logging

from breach_pipeline.api_client import BreachApiClient
from breach_pipeline.bigquery_loader import BigQueryLoader

DATASET = "SANDBOX_breach_pipeline"
TABLE = "breaches_raw"


def main() -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )

    breaches = BreachApiClient().fetch()
    logging.info("Descargadas %d brechas", len(breaches))

    loader = BigQueryLoader(DATASET, TABLE)
    loader.create_dataset()
    loaded = loader.load(breaches)
    logging.info("Cargadas %d filas en %s", loaded, loader.table_id)


if __name__ == "__main__":
    main()
