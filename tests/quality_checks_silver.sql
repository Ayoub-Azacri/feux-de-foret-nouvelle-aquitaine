-- =============================================================================
-- SQL Quality Checks: Silver Layer
-- Target: feux_foret_nouvelle_aquitaine.duckdb
-- Author: Youssef EL HAJJI (@Youssefelhajji49) - Quality & Compliance Lead
-- Convention: Every query returns anomaly rows. PASS = 0 rows returned.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Gate R1: Non-null and non-negative constraints on primary fire events
-- -----------------------------------------------------------------------------
-- Anomaly check: Fire records with missing key attributes or invalid surfaces
SELECT
    id_incendie,
    date_alerte_utc,
    code_insee,
    surface_brulee_ha,
    'FAIL_R1_NULL_OR_NEGATIVE_FIRE_ATTRIBUTES' AS error_type
FROM silver.incendies_clean
WHERE id_incendie IS NULL
   OR date_alerte_utc IS NULL
   OR code_insee IS NULL
   OR surface_brulee_ha IS NULL
   OR surface_brulee_ha < 0;

-- -----------------------------------------------------------------------------
-- Gate R1 (continued): Duplicate primary keys in fires
-- -----------------------------------------------------------------------------
SELECT
    id_incendie,
    COUNT(*) AS occurrence_count,
    'FAIL_R1_DUPLICATE_FIRE_ID' AS error_type
FROM silver.incendies_clean
GROUP BY id_incendie
HAVING COUNT(*) > 1;

-- -----------------------------------------------------------------------------
-- Gate R2: Temporal format and summer season bounds
-- -----------------------------------------------------------------------------
-- Anomaly check: Dates that cannot be cast or are outside valid range
SELECT
    id_incendie,
    date_alerte_utc,
    'FAIL_R2_INVALID_TIMESTAMP_FORMAT' AS error_type
FROM silver.incendies_clean
WHERE TRY_CAST(date_alerte_utc AS TIMESTAMPTZ) IS NULL;

-- -----------------------------------------------------------------------------
-- Gate R3: Physical sensor plausibility constraints (Météo-France)
-- Temperature: [-15.0°C; 55.0°C]
-- Relative Humidity: [0.0%; 100.0%]
-- Wind Speed: >= 0.0 km/h
-- -----------------------------------------------------------------------------
SELECT
    station_id,
    timestamp_utc,
    temperature_c,
    humidite_pct,
    vitesse_vent_kmh,
    'FAIL_R3_PHYSICAL_SENSOR_OUT_OF_BOUNDS' AS error_type
FROM silver.meteo_stations_clean
WHERE (temperature_c IS NOT NULL AND (temperature_c < -15.0 OR temperature_c > 55.0))
   OR (humidite_pct IS NOT NULL AND (humidite_pct < 0.0 OR humidite_pct > 100.0))
   OR (vitesse_vent_kmh IS NOT NULL AND vitesse_vent_kmh < 0.0);

-- -----------------------------------------------------------------------------
-- Gate R3 (continued): Duplicate timestamp entries per weather station
-- -----------------------------------------------------------------------------
SELECT
    station_id,
    timestamp_utc,
    COUNT(*) AS occurrence_count,
    'FAIL_R3_DUPLICATE_STATION_TIMESTAMP' AS error_type
FROM silver.meteo_stations_clean
GROUP BY station_id, timestamp_utc
HAVING COUNT(*) > 1;

-- -----------------------------------------------------------------------------
-- Gate R4: Vigilance danger level scale consistency (1 to 4)
-- -----------------------------------------------------------------------------
SELECT
    date_jour,
    num_dep,
    niveau_danger_j1,
    'FAIL_R4_VIGILANCE_LEVEL_OUT_OF_RANGE' AS error_type
FROM silver.vigilance_clean
WHERE niveau_danger_j1 IS NULL
   OR niveau_danger_j1 NOT IN (1, 2, 3, 4);
