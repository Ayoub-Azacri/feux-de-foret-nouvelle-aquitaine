-- =============================================================================
-- SQL Quality Checks: Gold Layer Referential Integrity & Star Schema Conformity
-- Target: feux_foret_nouvelle_aquitaine.duckdb
-- Author: Youssef DEKHAIL (@Narodk1) - Pipeline & Architecture Lead
-- Convention: Every query returns anomaly rows. PASS = 0 rows returned.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Gate G1: Referential Integrity - Orphan fires missing in dim_communes
-- -----------------------------------------------------------------------------
SELECT
    f.id_incendie,
    f.code_insee,
    'FAIL_G1_ORPHAN_FIRE_COMMUNE' AS error_type
FROM gold.fait_feux f
LEFT JOIN gold.dim_communes c ON f.code_insee = c.code_insee
WHERE c.code_insee IS NULL;

-- -----------------------------------------------------------------------------
-- Gate G1 (continued): Orphan fires missing in dim_calendrier
-- -----------------------------------------------------------------------------
SELECT
    f.id_incendie,
    f.date_jour,
    'FAIL_G1_ORPHAN_FIRE_CALENDAR' AS error_type
FROM gold.fait_feux f
LEFT JOIN gold.dim_calendrier d ON f.date_jour = d.date_jour
WHERE d.date_jour IS NULL;

-- -----------------------------------------------------------------------------
-- Gate G1 (continued): Orphan fires missing in dim_meteo
-- -----------------------------------------------------------------------------
SELECT
    f.id_incendie,
    f.station_id,
    f.date_jour,
    'FAIL_G1_ORPHAN_FIRE_METEO' AS error_type
FROM gold.fait_feux f
LEFT JOIN gold.dim_meteo m 
  ON f.station_id = m.station_id 
 AND f.date_jour = m.date_jour
WHERE m.station_id IS NULL;

-- -----------------------------------------------------------------------------
-- Gate G2: Primary Key Uniqueness on Fact and Dimensions
-- -----------------------------------------------------------------------------
SELECT
    id_incendie,
    COUNT(*) AS occurrence_count,
    'FAIL_G2_DUPLICATE_FAIT_FEUX_PK' AS error_type
FROM gold.fait_feux
GROUP BY id_incendie
HAVING COUNT(*) > 1;

SELECT
    code_insee,
    COUNT(*) AS occurrence_count,
    'FAIL_G2_DUPLICATE_DIM_COMMUNES_PK' AS error_type
FROM gold.dim_communes
GROUP BY code_insee
HAVING COUNT(*) > 1;

SELECT
    date_jour,
    COUNT(*) AS occurrence_count,
    'FAIL_G2_DUPLICATE_DIM_CALENDRIER_PK' AS error_type
FROM gold.dim_calendrier
GROUP BY date_jour
HAVING COUNT(*) > 1;

SELECT
    station_id,
    date_jour,
    COUNT(*) AS occurrence_count,
    'FAIL_G2_DUPLICATE_DIM_METEO_PK' AS error_type
FROM gold.dim_meteo
GROUP BY station_id, date_jour
HAVING COUNT(*) > 1;
