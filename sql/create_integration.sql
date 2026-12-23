-- Creo aquí la tabla de destino porque el MERGE necesita que ya exista.
-- Con IF NOT EXISTS puedo ejecutarlo varias veces sin borrar nada.
SET @@location = 'EU';

CREATE SCHEMA IF NOT EXISTS INTEGRATION
OPTIONS (location = 'EU');

CREATE TABLE IF NOT EXISTS INTEGRATION.integration_prueba_tecnica (
  breach_name STRING NOT NULL OPTIONS (description = 'Clave natural: identificador de HIBP'),
  title STRING,
  domain STRING,
  breach_date DATE,
  added_ts TIMESTAMP,
  modified_ts TIMESTAMP OPTIONS (description = 'Última modificación en HIBP'),
  pwn_count INT64 OPTIONS (description = 'Cuentas afectadas'),
  data_classes ARRAY<STRING>,
  has_passwords BOOL,
  is_verified BOOL,
  ingestion_ts TIMESTAMP OPTIONS (description = 'Carga de la que procede la fila'),
  transformation_date DATE OPTIONS (description = 'Día en que se insertó o actualizó la fila'),
  PRIMARY KEY (breach_name) NOT ENFORCED
);
