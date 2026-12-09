-- =============================================================================
-- Load Silver Layer: Data Cleaning, Deduplication, and Standardization
-- Target: feux_foret_nouvelle_aquitaine.duckdb
-- Author: Youssef EL HAJJI (@Youssefelhajji49) - Quality & Compliance Lead
-- Convention: Strict ISO 8601 UTC, filter Gironde, zero integer-to-float coercion.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Load silver.incendies_clean
-- -----------------------------------------------------------------------------
TRUNCATE TABLE silver.incendies_clean;

INSERT INTO silver.incendies_clean
SELECT 
    TRIM("Année") || '-' || LPAD(TRIM("Numéro"), 5, '0') AS id_incendie,
    CAST(TRIM("Année") AS INTEGER) AS annee,
    TRIM("Numéro") AS numero,
    '33' AS code_departement,
    LPAD(TRIM("Code INSEE"), 5, '0') AS code_insee,
    UPPER(TRIM("Nom de la commune")) AS nom_commune,
    strptime(TRIM("Date de première alerte"), '%Y-%m-%d %H:%M:%S')::TIMESTAMPTZ AS date_alerte_utc,
    ROUND(COALESCE(TRY_CAST(REPLACE(TRIM("Surface parcourue (m2)"), ' ', '') AS DOUBLE), 0.0) / 10000.0, 4) AS surface_brulee_ha,
    ROUND(COALESCE(TRY_CAST(REPLACE(TRIM("Surface parcourue (m2)"), ' ', '') AS DOUBLE), 0.0), 2) AS surface_brulee_m2,
    ROUND(COALESCE(TRY_CAST(REPLACE(TRIM("Surface forêt (m2)"), ' ', '') AS DOUBLE), 0.0) / 10000.0, 4) AS surface_foret_ha,
    TRIM("Précision des surfaces") AS precision_surfaces,
    TRIM("Type de peuplement") AS type_peuplement,
    TRIM("Nature") AS nature
FROM bronze.raw_bdiff
WHERE Département = '33'
  AND TRY_CAST(TRIM("Année") AS INTEGER) IS NOT NULL
  AND TRY_CAST(TRIM("Numéro") AS INTEGER) IS NOT NULL
  AND strptime(TRIM("Date de première alerte"), '%Y-%m-%d %H:%M:%S') IS NOT NULL
  AND TRIM("Code INSEE") IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY id_incendie ORDER BY date_alerte_utc) = 1;

-- -----------------------------------------------------------------------------
-- 2. Load silver.meteo_stations_clean (All observations 2020-2026)
-- -----------------------------------------------------------------------------
TRUNCATE TABLE silver.meteo_stations_clean;

INSERT INTO silver.meteo_stations_clean
SELECT
    TRIM(NUM_POSTE) AS station_id,
    UPPER(TRIM(NOM_USUEL)) AS nom_station,
    TRY_CAST(LAT AS DOUBLE) AS latitude,
    TRY_CAST(LON AS DOUBLE) AS longitude,
    TRY_CAST(ALTI AS DOUBLE) AS altitude,
    strptime(TRIM(AAAAMMJJHH), '%Y%m%d%H')::TIMESTAMPTZ AS timestamp_utc,
    CAST(SUBSTRING(TRIM(AAAAMMJJHH), 1, 4) AS INTEGER) AS annee,
    CAST(SUBSTRING(TRIM(AAAAMMJJHH), 5, 2) AS INTEGER) AS mois,
    CAST(SUBSTRING(TRIM(AAAAMMJJHH), 7, 2) AS INTEGER) AS jour,
    CAST(SUBSTRING(TRIM(AAAAMMJJHH), 9, 2) AS INTEGER) AS heure,
    TRY_CAST(T AS DOUBLE) AS temperature_c,
    TRY_CAST(U AS DOUBLE) AS humidite_pct,
    TRY_CAST(FF AS DOUBLE) AS vitesse_vent_ms,
    ROUND(TRY_CAST(FF AS DOUBLE) * 3.6, 2) AS vitesse_vent_kmh,
    ROUND(TRY_CAST(FXI AS DOUBLE) * 3.6, 2) AS rafale_kmh
FROM bronze.raw_meteo_stations
WHERE TRY_CAST(AAAAMMJJHH AS BIGINT) IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY station_id, timestamp_utc ORDER BY timestamp_utc) = 1;

-- -----------------------------------------------------------------------------
-- 3. Load silver.vigilance_clean
-- -----------------------------------------------------------------------------
TRUNCATE TABLE silver.vigilance_clean;

INSERT INTO silver.vigilance_clean
SELECT
    CAST(strptime(TRIM(date), '%Y-%m-%dT%H:%M:%SZ') AS DATE) AS date_jour,
    strptime(TRIM(date), '%Y-%m-%dT%H:%M:%SZ')::TIMESTAMPTZ AS timestamp_utc,
    TRIM(num_dep) AS num_dep,
    COALESCE(TRIM(nom_dep), 'Gironde') AS nom_dep,
    CAST(TRIM(niveau_j1) AS INTEGER) AS niveau_danger_j1,
    CAST(TRIM(niveau_j2) AS INTEGER) AS niveau_danger_j2,
    CASE CAST(TRIM(niveau_j1) AS INTEGER)
        WHEN 1 THEN 'Vert'
        WHEN 2 THEN 'Jaune'
        WHEN 3 THEN 'Orange'
        WHEN 4 THEN 'Rouge'
        ELSE 'Inconnu'
    END AS libelle_danger_j1,
    CASE CAST(TRIM(niveau_j2) AS INTEGER)
        WHEN 1 THEN 'Vert'
        WHEN 2 THEN 'Jaune'
        WHEN 3 THEN 'Orange'
        WHEN 4 THEN 'Rouge'
        ELSE 'Inconnu'
    END AS libelle_danger_j2
FROM bronze.raw_meteo_forets
WHERE num_dep = '33'
  AND TRY_CAST(TRIM(niveau_j1) AS INTEGER) IS NOT NULL
  AND TRY_CAST(TRIM(niveau_j2) AS INTEGER) IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY date_jour, num_dep ORDER BY timestamp_utc DESC) = 1;

-- -----------------------------------------------------------------------------
-- 4. Load silver.foret_essences_clean (IGN BD Forêt V2)
-- -----------------------------------------------------------------------------
INSTALL spatial; 
LOAD spatial;

TRUNCATE TABLE silver.foret_essences_clean;

INSERT INTO silver.foret_essences_clean
SELECT 
    COALESCE(NULLIF(TRIM(ESSENCE), ''), 'Autre') AS libelle_essence,
    COALESCE(NULLIF(TRIM(TFV_G11), ''), 'Non renseigné') AS formation_vegetale,
    COUNT(*) AS nb_polygones,
    ROUND(SUM(ST_Area(geom)) / 10000.0, 2) AS surface_totale_ha,
    CASE WHEN TRIM(ESSENCE) = 'Pin maritime' THEN TRUE ELSE FALSE END AS est_pin_maritime
FROM ST_Read('data/raw/bd_foret/BDFORET_2-0__SHP_LAMB93_D033_2017-05-10/BDFORET/1_DONNEES_LIVRAISON/BDF_2-0_SHP_LAMB93_D033/FORMATION_VEGETALE.shp')
GROUP BY 1, 2, 5;

-- -----------------------------------------------------------------------------
-- 5. Load silver.copernicus_fwi_jour (Gironde 2016-2025)
-- -----------------------------------------------------------------------------
TRUNCATE TABLE silver.copernicus_fwi_jour;

INSERT INTO silver.copernicus_fwi_jour
SELECT
    CAST(TRIM(date_jour) AS DATE) AS date_jour,
    TRIM(num_dep) AS num_dep,
    CAST(latitude AS DOUBLE) AS latitude,
    CAST(longitude AS DOUBLE) AS longitude,
    CAST(temperature_max_c AS DOUBLE) AS temperature_max_c,
    CAST(humidite_min_pct AS DOUBLE) AS humidite_min_pct,
    CAST(vent_max_kmh AS DOUBLE) AS vent_max_kmh,
    CAST(pluie_mm AS DOUBLE) AS pluie_mm,
    CAST(ffmc AS DOUBLE) AS ffmc,
    CAST(dmc AS DOUBLE) AS dmc,
    CAST(dc AS DOUBLE) AS dc,
    CAST(isi AS DOUBLE) AS isi,
    CAST(bui AS DOUBLE) AS bui,
    CAST(fwi AS DOUBLE) AS fwi,
    CAST(classe_danger_effis AS INTEGER) AS classe_danger_effis,
    TRIM(libelle_danger_effis) AS libelle_danger_effis
FROM bronze.raw_copernicus_fwi
WHERE TRY_CAST(TRIM(date_jour) AS DATE) IS NOT NULL
  AND TRY_CAST(fwi AS DOUBLE) IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY CAST(TRIM(date_jour) AS DATE) ORDER BY date_jour) = 1;

-- -----------------------------------------------------------------------------
-- 6. Load silver.communes_geo_clean (geo.api.gouv.fr, 534 Gironde communes)
-- -----------------------------------------------------------------------------
TRUNCATE TABLE silver.communes_geo_clean;

INSERT INTO silver.communes_geo_clean
SELECT
    LPAD(TRIM(code_insee), 5, '0') AS code_insee,
    UPPER(TRIM(nom_commune)) AS nom_commune,
    TRIM(num_dep) AS num_dep,
    CAST(latitude AS DOUBLE) AS latitude,
    CAST(longitude AS DOUBLE) AS longitude,
    COALESCE(TRY_CAST(surface_commune_ha AS DOUBLE), 0.0) AS surface_commune_ha,
    COALESCE(TRY_CAST(population AS INTEGER), 0) AS population
FROM bronze.raw_communes_geo
WHERE TRY_CAST(latitude AS DOUBLE) IS NOT NULL
  AND TRY_CAST(longitude AS DOUBLE) IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY LPAD(TRIM(code_insee), 5, '0') ORDER BY code_insee) = 1;
