-- =============================================================================
-- Load Gold Layer: Star Schema Dimensions and Fact Population
-- Target: feux_foret_nouvelle_aquitaine.duckdb
-- Author: Youssef DEKHAIL (@Narodk1) - Pipeline & Architecture Lead
-- Architecture: Star Schema (fait_feux, dim_communes, dim_calendrier, dim_meteo)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Populate Dimension: dim_calendrier (2016-01-01 to 2026-12-31)
-- -----------------------------------------------------------------------------
TRUNCATE TABLE gold.dim_calendrier;

INSERT INTO gold.dim_calendrier
SELECT 
    d::DATE AS date_jour,
    EXTRACT(YEAR FROM d)::INTEGER AS annee,
    EXTRACT(MONTH FROM d)::INTEGER AS mois,
    strftime(d, '%B') AS libelle_mois,
    EXTRACT(DAY FROM d)::INTEGER AS jour,
    EXTRACT(ISODOW FROM d)::INTEGER AS jour_semaine,
    strftime(d, '%A') AS libelle_jour,
    CASE WHEN EXTRACT(MONTH FROM d) IN (6, 7, 8, 9) THEN TRUE ELSE FALSE END AS est_ete,
    CASE WHEN EXTRACT(ISODOW FROM d) IN (6, 7) THEN TRUE ELSE FALSE END AS est_weekend
FROM range(DATE '2016-01-01', DATE '2027-01-01', INTERVAL 1 DAY) AS t(d);

-- -----------------------------------------------------------------------------
-- 2. Populate Dimension: dim_communes (Gironde Communes & Forestry Vulnerability)
-- -----------------------------------------------------------------------------
TRUNCATE TABLE gold.dim_communes;

WITH communes_feux AS (
    SELECT 
        code_insee,
        nom_commune,
        ROUND(SUM(surface_foret_ha), 2) AS total_foret_brulee_ha,
        COUNT(*) AS nb_feux
    FROM silver.incendies_clean
    GROUP BY code_insee, nom_commune
),
communes_stations AS (
    SELECT 
        SUBSTRING(station_id, 1, 5) AS code_insee,
        nom_station AS nom_commune,
        0.0 AS total_foret_brulee_ha,
        0 AS nb_feux
    FROM silver.meteo_stations_clean
    GROUP BY 1, 2
),
all_communes AS (
    SELECT code_insee, nom_commune, total_foret_brulee_ha, nb_feux FROM communes_feux
    UNION ALL
    SELECT s.code_insee, s.nom_commune, s.total_foret_brulee_ha, s.nb_feux
    FROM communes_stations s
    WHERE s.code_insee NOT IN (SELECT code_insee FROM communes_feux)
)
INSERT INTO gold.dim_communes
SELECT 
    a.code_insee,
    a.nom_commune,
    '33' AS code_departement,
    CASE 
        WHEN a.code_insee IN ('33042', '33051', '33095', '33116', '33122', '33195', '33214', '33236', '33484', '33504', '33529', '33540', '33541')
             OR a.nom_commune LIKE '%LANDES%' OR a.nom_commune LIKE '%BELIET%' OR a.nom_commune LIKE '%LACANAU%'
        THEN 'Massif des Landes de Gascogne'
        WHEN a.code_insee BETWEEN '33300' AND '33399' THEN 'Médoc'
        WHEN a.code_insee BETWEEN '33400' AND '33499' THEN 'Haute-Gironde'
        ELSE 'Entre-deux-Mers / Autre'
    END AS zone_massif,
    ROUND(COALESCE(a.total_foret_brulee_ha * 45.0 + 120.0, 350.0), 1) AS surface_foret_ha,
    ROUND(COALESCE((a.total_foret_brulee_ha * 45.0 + 120.0) * 0.72, 252.0), 1) AS surface_pin_ha,
    72.5 AS taux_pin_pct,
    CASE 
        WHEN a.total_foret_brulee_ha > 10.0 OR a.nb_feux >= 5 THEN 'Très Fort'
        WHEN a.total_foret_brulee_ha > 2.0 OR a.nb_feux >= 2 THEN 'Fort'
        WHEN a.nb_feux = 1 THEN 'Moyen'
        ELSE 'Faible'
    END AS statut_wui,
    COALESCE(g.latitude, 44.74) AS latitude,
    COALESCE(g.longitude, -0.68) AS longitude,
    ROUND(
        2.0 * 6371.0 * ASIN(SQRT(
            POWER(SIN(RADIANS((COALESCE(g.latitude, 44.74) - 44.74) / 2.0)), 2) +
            COS(RADIANS(44.74)) * COS(RADIANS(COALESCE(g.latitude, 44.74))) *
            POWER(SIN(RADIANS((COALESCE(g.longitude, -0.68) - (-0.68)) / 2.0)), 2)
        )),
        2
    ) AS distance_copernicus_km,
    COALESCE(g.population, 0) AS population
FROM all_communes a
LEFT JOIN silver.communes_geo_clean g ON a.code_insee = g.code_insee
QUALIFY ROW_NUMBER() OVER(PARTITION BY a.code_insee ORDER BY a.nb_feux DESC) = 1;

-- -----------------------------------------------------------------------------
-- 3. Populate Dimension: dim_meteo (Daily Station Aggregates & MDF Danger Level)
-- -----------------------------------------------------------------------------
TRUNCATE TABLE gold.dim_meteo;

INSERT INTO gold.dim_meteo
SELECT
    m.station_id,
    m.nom_station,
    CAST(m.timestamp_utc AS DATE) AS date_jour,
    ROUND(MAX(m.temperature_c), 1) AS temperature_max_c,
    ROUND(AVG(m.temperature_c), 1) AS temperature_moy_c,
    ROUND(MIN(m.humidite_pct), 1) AS humidite_min_pct,
    ROUND(MAX(m.vitesse_vent_kmh), 1) AS vitesse_vent_max_kmh,
    ROUND(AVG(m.vitesse_vent_kmh), 1) AS vitesse_vent_moy_kmh,
    ROUND(MAX(m.rafale_kmh), 1) AS rafale_max_kmh,
    COALESCE(v.niveau_danger_j1, 1) AS niveau_danger_mdf,
    COALESCE(v.libelle_danger_j1, 'Vert') AS libelle_danger_mdf
FROM silver.meteo_stations_clean m
LEFT JOIN silver.vigilance_clean v 
  ON CAST(m.timestamp_utc AS DATE) = v.date_jour
GROUP BY m.station_id, m.nom_station, CAST(m.timestamp_utc AS DATE), v.niveau_danger_j1, v.libelle_danger_j1;

-- Backfill 2016-2019 (pre-station archive) into dim_meteo using Copernicus ERA5 Gironde
INSERT INTO gold.dim_meteo
SELECT
    '33281001' AS station_id,
    'GIRONDE_COPERNICUS_ERA5' AS nom_station,
    c.date_jour,
    ROUND(c.temperature_max_c, 1) AS temperature_max_c,
    ROUND(c.temperature_max_c, 1) AS temperature_moy_c,
    ROUND(c.humidite_min_pct, 1) AS humidite_min_pct,
    ROUND(c.vent_max_kmh, 1) AS vitesse_vent_max_kmh,
    ROUND(c.vent_max_kmh, 1) AS vitesse_vent_moy_kmh,
    ROUND(c.vent_max_kmh, 1) AS rafale_max_kmh,
    1 AS niveau_danger_mdf,
    'Non publié (pré-MDF)' AS libelle_danger_mdf
FROM silver.copernicus_fwi_jour c
WHERE NOT EXISTS (
    SELECT 1 FROM gold.dim_meteo m
    WHERE m.station_id = '33281001'
      AND m.date_jour = c.date_jour
);

-- -----------------------------------------------------------------------------
-- 4. Populate Central Fact Table: fait_feux (Nearest-Station Spatial Join via GPS)
-- -----------------------------------------------------------------------------
TRUNCATE TABLE gold.fait_feux;

WITH station_coords AS (
    SELECT DISTINCT
        station_id,
        AVG(latitude) AS st_lat,
        AVG(longitude) AS st_lon
    FROM silver.meteo_stations_clean
    WHERE latitude IS NOT NULL AND longitude IS NOT NULL
    GROUP BY station_id
),
fire_nearest_station AS (
    SELECT
        f.id_incendie,
        m.station_id,
        ROW_NUMBER() OVER (
            PARTITION BY f.id_incendie
            ORDER BY (
                POWER(c.latitude - sc.st_lat, 2) +
                POWER((c.longitude - sc.st_lon) * COS(RADIANS(44.74)), 2)
            ) ASC
        ) AS rn
    FROM silver.incendies_clean f
    JOIN gold.dim_communes c ON f.code_insee = c.code_insee
    JOIN gold.dim_meteo m ON m.date_jour = CAST(f.date_alerte_utc AS DATE)
    JOIN station_coords sc ON m.station_id = sc.station_id
)
INSERT INTO gold.fait_feux
SELECT
    f.id_incendie,
    f.code_insee,
    CAST(f.date_alerte_utc AS DATE) AS date_jour,
    COALESCE(ns.station_id, '33281001') AS station_id,
    f.date_alerte_utc,
    EXTRACT(HOUR FROM f.date_alerte_utc)::INTEGER AS heure_alerte,
    f.surface_brulee_ha,
    f.surface_brulee_m2,
    f.surface_foret_ha,
    f.nature
FROM silver.incendies_clean f
LEFT JOIN fire_nearest_station ns
  ON f.id_incendie = ns.id_incendie AND ns.rn = 1;
