-- Paso las brechas de SANDBOX a INTEGRATION, con una sola fila por brecha.
-- Uso MERGE para que sea idempotente: si la repito, no se duplica nada.
MERGE INTEGRATION.integration_prueba_tecnica AS destino
USING (
  SELECT
    Name AS breach_name,
    Title AS title,
    NULLIF(Domain, '') AS domain,
    BreachDate AS breach_date,
    AddedDate AS added_ts,
    ModifiedDate AS modified_ts,
    PwnCount AS pwn_count,
    DataClasses AS data_classes,
    'Passwords' IN UNNEST(DataClasses) AS has_passwords,
    IsVerified AS is_verified,
    ingestion_ts,
    CURRENT_DATE('UTC') AS transformation_date
  FROM SANDBOX_breach_pipeline.breaches_raw
  -- Si una brecha se cargó varias veces, me quedo con la más reciente.
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY Name
    ORDER BY ingestion_ts DESC
  ) = 1
) AS origen
ON destino.breach_name = origen.breach_name

-- Si la brecha ya existe, la actualizo solo si HIBP la ha modificado.
WHEN MATCHED AND origen.modified_ts > destino.modified_ts THEN
  UPDATE SET
    title = origen.title,
    domain = origen.domain,
    breach_date = origen.breach_date,
    added_ts = origen.added_ts,
    modified_ts = origen.modified_ts,
    pwn_count = origen.pwn_count,
    data_classes = origen.data_classes,
    has_passwords = origen.has_passwords,
    is_verified = origen.is_verified,
    ingestion_ts = origen.ingestion_ts,
    transformation_date = origen.transformation_date

-- Si la brecha es nueva, la inserto.
WHEN NOT MATCHED THEN
  INSERT (
    breach_name, title, domain, breach_date, added_ts, modified_ts,
    pwn_count, data_classes, has_passwords, is_verified, ingestion_ts,
    transformation_date
  )
  VALUES (
    origen.breach_name, origen.title, origen.domain, origen.breach_date,
    origen.added_ts, origen.modified_ts, origen.pwn_count,
    origen.data_classes, origen.has_passwords, origen.is_verified,
    origen.ingestion_ts, origen.transformation_date
  );
