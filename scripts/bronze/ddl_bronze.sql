/*
=============================================================
DDL: Bronze Layer Schema Definition (4 Authority Sources)
=============================================================
Script Purpose:
    Defines the 4 raw tables in the 'bronze' schema:
    1. bronze.raw_bdiff          : BDIFF wildfire incidents
    2. bronze.raw_meteo_forets   : Météo des forêts daily danger archives
    3. bronze.raw_meteo_stations : Météo-France hourly stations (Gironde)
    4. bronze.raw_bdforet        : IGN BD Forêt V2 forest vegetation polygons
=============================================================
*/

-- 1. BDIFF Wildfire Incidents (Source 1)
CREATE TABLE IF NOT EXISTS bronze.raw_bdiff (
    "Année" VARCHAR,
    "Numéro" VARCHAR,
    "Département" VARCHAR,
    "Code INSEE" VARCHAR,
    "Nom de la commune" VARCHAR,
    "Date de première alerte" VARCHAR,
    "Surface parcourue (m2)" VARCHAR,
    "Surface forêt (m2)" VARCHAR,
    "Surface maquis garrigues (m2)" VARCHAR,
    "Autres surfaces naturelles hors forêt (m2)" VARCHAR,
    "Surfaces agricoles (m2)" VARCHAR,
    "Autres surfaces (m2)" VARCHAR,
    "Surface autres terres boisées (m2)" VARCHAR,
    "Surfaces non boisées naturelles (m2)" VARCHAR,
    "Surfaces non boisées artificialisées (m2)" VARCHAR,
    "Surfaces non boisées (m2)" VARCHAR,
    "Précision des surfaces" VARCHAR,
    "Type de peuplement" VARCHAR,
    "Nature" VARCHAR,
    "Décès ou bâtiments touchés" VARCHAR,
    "Nombre de décès" VARCHAR,
    "Nombre de bâtiments totalement détruits" VARCHAR,
    "Nombre de bâtiments partiellement détruits" VARCHAR,
    "Précision de la donnée" VARCHAR
);

-- 2. Météo des forêts daily danger archives (Source 2)
CREATE TABLE IF NOT EXISTS bronze.raw_meteo_forets (
    date VARCHAR,
    num_dep VARCHAR,
    niveau_j1 VARCHAR,
    niveau_j2 VARCHAR,
    nom_dep VARCHAR
);

-- 3. Météo-France hourly stations Gironde (Source 3)
CREATE TABLE IF NOT EXISTS bronze.raw_meteo_stations (
    NUM_POSTE VARCHAR,
    NOM_USUEL VARCHAR,
    LAT VARCHAR,
    LON VARCHAR,
    ALTI VARCHAR,
    AAAAMMJJHH VARCHAR,
    RR1 VARCHAR,
    QRR1 VARCHAR,
    DRR1 VARCHAR,
    QDRR1 VARCHAR,
    FF VARCHAR,
    QFF VARCHAR,
    DD VARCHAR,
    QDD VARCHAR,
    FXY VARCHAR,
    QFXY VARCHAR,
    DXY VARCHAR,
    QDXY VARCHAR,
    HXY VARCHAR,
    QHXY VARCHAR,
    FXI VARCHAR,
    QFXI VARCHAR,
    DXI VARCHAR,
    QDXI VARCHAR,
    HXI VARCHAR,
    QHXI VARCHAR,
    T VARCHAR,
    QT VARCHAR,
    TD VARCHAR,
    QTD VARCHAR,
    TN VARCHAR,
    QTN VARCHAR,
    HTN VARCHAR,
    QHTN VARCHAR,
    TX VARCHAR,
    QTX VARCHAR,
    HTX VARCHAR,
    QHTX VARCHAR,
    U VARCHAR,
    QU VARCHAR
);

-- 4. IGN BD Forêt V2 vegetation polygons (Source 4)
CREATE TABLE IF NOT EXISTS bronze.raw_bdforet (
    ID VARCHAR,
    CODE_TFV VARCHAR,
    TFV VARCHAR,
    TFV_G11 VARCHAR,
    ESSENCE VARCHAR
);

-- 5. Copernicus ERA5 Daily Reanalysis & Canadian FWI Gironde (Source 5, 2016-2025)
CREATE TABLE IF NOT EXISTS bronze.raw_copernicus_fwi (
    date_jour VARCHAR,
    num_dep VARCHAR,
    latitude VARCHAR,
    longitude VARCHAR,
    temperature_max_c VARCHAR,
    humidite_min_pct VARCHAR,
    vent_max_kmh VARCHAR,
    pluie_mm VARCHAR,
    ffmc VARCHAR,
    dmc VARCHAR,
    dc VARCHAR,
    isi VARCHAR,
    bui VARCHAR,
    fwi VARCHAR,
    classe_danger_effis VARCHAR,
    libelle_danger_effis VARCHAR
);

-- 6. Official Gironde Commune GPS Centroids (geo.api.gouv.fr, Spatial Bridge)
CREATE TABLE IF NOT EXISTS bronze.raw_communes_geo (
    code_insee VARCHAR,
    nom_commune VARCHAR,
    num_dep VARCHAR,
    latitude VARCHAR,
    longitude VARCHAR,
    surface_commune_ha VARCHAR,
    population VARCHAR
);
