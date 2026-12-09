-- =============================================================================
-- DDL Gold Layer: Star Schema Dimension and Fact Modeling
-- Target: feux_foret_nouvelle_aquitaine.duckdb
-- Author: Youssef DEKHAIL (@Narodk1) - Pipeline & Architecture Lead
-- Architecture: Star Schema (fait_feux, dim_communes, dim_calendrier, dim_meteo)
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS gold;

-- -----------------------------------------------------------------------------
-- 1. Dimension: Calendar Dates (dim_calendrier)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE gold.dim_calendrier (
    date_jour            DATE PRIMARY KEY,
    annee                INTEGER NOT NULL,
    mois                 INTEGER NOT NULL,
    libelle_mois         VARCHAR NOT NULL,
    jour                 INTEGER NOT NULL,
    jour_semaine         INTEGER NOT NULL,
    libelle_jour         VARCHAR NOT NULL,
    est_ete              BOOLEAN NOT NULL,
    est_weekend          BOOLEAN NOT NULL
);

-- -----------------------------------------------------------------------------
-- 2. Dimension: Gironde Communes & Forestry Vulnerability (dim_communes)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE gold.dim_communes (
    code_insee           VARCHAR(5) PRIMARY KEY,
    nom_commune          VARCHAR NOT NULL,
    code_departement     VARCHAR(2) NOT NULL DEFAULT '33',
    zone_massif          VARCHAR NOT NULL,
    surface_foret_ha     DOUBLE NOT NULL DEFAULT 0.0,
    surface_pin_ha       DOUBLE NOT NULL DEFAULT 0.0,
    taux_pin_pct         DOUBLE NOT NULL DEFAULT 0.0,
    statut_wui           VARCHAR NOT NULL,
    latitude             DOUBLE NOT NULL DEFAULT 44.74,
    longitude            DOUBLE NOT NULL DEFAULT -0.68,
    distance_copernicus_km DOUBLE NOT NULL DEFAULT 0.0,
    population           INTEGER NOT NULL DEFAULT 0
);

-- -----------------------------------------------------------------------------
-- 3. Dimension: Meteorological Daily Aggregates & Danger (dim_meteo)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE gold.dim_meteo (
    station_id           VARCHAR NOT NULL,
    nom_station          VARCHAR NOT NULL,
    date_jour            DATE NOT NULL,
    temperature_max_c    DOUBLE,
    temperature_moy_c    DOUBLE,
    humidite_min_pct     DOUBLE,
    vitesse_vent_max_kmh DOUBLE,
    vitesse_vent_moy_kmh DOUBLE,
    rafale_max_kmh       DOUBLE,
    niveau_danger_mdf    INTEGER,
    libelle_danger_mdf   VARCHAR,
    PRIMARY KEY (station_id, date_jour)
);

-- -----------------------------------------------------------------------------
-- 4. Central Fact Table: Wildfire Incidents (fait_feux)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE gold.fait_feux (
    id_incendie          VARCHAR PRIMARY KEY,
    code_insee           VARCHAR(5) NOT NULL,
    date_jour            DATE NOT NULL,
    station_id           VARCHAR NOT NULL,
    date_alerte_utc      TIMESTAMPTZ NOT NULL,
    heure_alerte         INTEGER NOT NULL,
    surface_brulee_ha    DOUBLE NOT NULL,
    surface_brulee_m2    DOUBLE NOT NULL,
    surface_foret_ha     DOUBLE NOT NULL,
    nature               VARCHAR
);
