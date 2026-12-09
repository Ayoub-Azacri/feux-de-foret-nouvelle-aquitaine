-- =============================================================================
-- DDL Silver Layer: Typed, Cleaned, and Standardized Schemas
-- Target: feux_foret_nouvelle_aquitaine.duckdb
-- Author: Youssef EL HAJJI (@Youssefelhajji49) - Quality & Compliance Lead
-- Convention: ISO 8601 UTC timestamps, strict typing, zero float Insee codes.
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS silver;

-- -----------------------------------------------------------------------------
-- 1. Cleaned Wildfire Incidents (BDIFF Gironde 2022-2026)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE silver.incendies_clean (
    id_incendie          VARCHAR PRIMARY KEY,
    annee                INTEGER NOT NULL,
    numero               VARCHAR NOT NULL,
    code_departement     VARCHAR(2) NOT NULL,
    code_insee           VARCHAR(5) NOT NULL,
    nom_commune          VARCHAR NOT NULL,
    date_alerte_utc      TIMESTAMPTZ NOT NULL,
    surface_brulee_ha    DOUBLE NOT NULL,
    surface_brulee_m2    DOUBLE NOT NULL,
    surface_foret_ha     DOUBLE,
    precision_surfaces   VARCHAR,
    type_peuplement      VARCHAR,
    nature               VARCHAR
);

-- -----------------------------------------------------------------------------
-- 2. Cleaned Hourly Weather Observations (Météo-France Gironde D033)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE silver.meteo_stations_clean (
    station_id           VARCHAR NOT NULL,
    nom_station          VARCHAR NOT NULL,
    latitude             DOUBLE,
    longitude            DOUBLE,
    altitude             DOUBLE,
    timestamp_utc        TIMESTAMPTZ NOT NULL,
    annee                INTEGER NOT NULL,
    mois                 INTEGER NOT NULL,
    jour                 INTEGER NOT NULL,
    heure                INTEGER NOT NULL,
    temperature_c        DOUBLE,
    humidite_pct         DOUBLE,
    vitesse_vent_ms      DOUBLE,
    vitesse_vent_kmh     DOUBLE,
    rafale_kmh           DOUBLE,
    PRIMARY KEY (station_id, timestamp_utc)
);

-- -----------------------------------------------------------------------------
-- 3. Cleaned Daily Forest Fire Danger Ratings (Météo des forêts 2024-2026)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE silver.vigilance_clean (
    date_jour            DATE NOT NULL,
    timestamp_utc        TIMESTAMPTZ NOT NULL,
    num_dep              VARCHAR(2) NOT NULL,
    nom_dep              VARCHAR NOT NULL,
    niveau_danger_j1     INTEGER NOT NULL,
    niveau_danger_j2     INTEGER NOT NULL,
    libelle_danger_j1    VARCHAR NOT NULL,
    libelle_danger_j2    VARCHAR NOT NULL,
    PRIMARY KEY (date_jour, num_dep)
);

-- -----------------------------------------------------------------------------
-- 4. Cleaned Forest Stand Composition & Maritime Pine Inventory (IGN BD Forêt V2)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE silver.foret_essences_clean (
    libelle_essence      VARCHAR NOT NULL,
    formation_vegetale   VARCHAR NOT NULL,
    nb_polygones         INTEGER NOT NULL,
    surface_totale_ha    DOUBLE NOT NULL,
    est_pin_maritime     BOOLEAN NOT NULL,
    PRIMARY KEY (libelle_essence, formation_vegetale)
);

-- -----------------------------------------------------------------------------
-- 5. Cleaned Daily Copernicus ERA5 Weather & Canadian FWI (Gironde 2016-2025)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE silver.copernicus_fwi_jour (
    date_jour            DATE PRIMARY KEY,
    num_dep              VARCHAR(2) NOT NULL,
    latitude             DOUBLE NOT NULL,
    longitude            DOUBLE NOT NULL,
    temperature_max_c    DOUBLE NOT NULL,
    humidite_min_pct     DOUBLE NOT NULL,
    vent_max_kmh         DOUBLE NOT NULL,
    pluie_mm             DOUBLE NOT NULL,
    ffmc                 DOUBLE NOT NULL,
    dmc                  DOUBLE NOT NULL,
    dc                   DOUBLE NOT NULL,
    isi                  DOUBLE NOT NULL,
    bui                  DOUBLE NOT NULL,
    fwi                  DOUBLE NOT NULL,
    classe_danger_effis  INTEGER NOT NULL,
    libelle_danger_effis VARCHAR NOT NULL
);

-- -----------------------------------------------------------------------------
-- 6. Official Spatial Bridge: Gironde Communes (code_insee <-> latitude, longitude)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TABLE silver.communes_geo_clean (
    code_insee           VARCHAR(5) PRIMARY KEY,
    nom_commune          VARCHAR NOT NULL,
    num_dep              VARCHAR(2) NOT NULL,
    latitude             DOUBLE NOT NULL,
    longitude            DOUBLE NOT NULL,
    surface_commune_ha   DOUBLE NOT NULL,
    population           INTEGER NOT NULL
);
