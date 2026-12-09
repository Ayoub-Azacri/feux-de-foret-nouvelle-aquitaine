/*
=============================================================
Load Script: Bronze Layer (Raw Files -> Bronze Schema)
=============================================================
Script Purpose:
    Loads raw data from files in 'data/raw/' directly into
    the 4 'bronze' schema tables within DuckDB:
    1. bronze.raw_bdiff          : Incendies.csv (BDIFF)
    2. bronze.raw_meteo_forets   : mdf_*.csv.gz (Météo des forêts)
    3. bronze.raw_meteo_stations : H_33_*.csv.gz (31 stations Gironde)
    4. bronze.raw_bdforet        : FORMATION_VEGETALE.shp (IGN BD Forêt V2)
=============================================================
*/

-- 1. Load BDIFF Incendies (Skip 3 metadata header lines on 2016-2025 export, semicolon delimited)
TRUNCATE bronze.raw_bdiff;
INSERT INTO bronze.raw_bdiff
SELECT * FROM read_csv('data/raw/Incendies.csv',
    header=true,
    skip=3,
    delim=';',
    quote='"',
    escape='"',
    strict_mode=false,
    ignore_errors=true);

-- 2. Load Météo des forêts archives (2024-2026, schema reconciliation via union_by_name)
TRUNCATE bronze.raw_meteo_forets;
INSERT INTO bronze.raw_meteo_forets
SELECT date, num_dep, niveau_j1, niveau_j2, nom_dep
FROM read_csv_auto('data/raw/mdf_*.csv.gz', union_by_name=true);

-- 3. Load Météo-France 31 hourly stations Gironde (2020-2026)
TRUNCATE bronze.raw_meteo_stations;
INSERT INTO bronze.raw_meteo_stations
SELECT 
    NUM_POSTE, NOM_USUEL, LAT, LON, ALTI, AAAAMMJJHH,
    RR1, QRR1, DRR1, QDRR1, FF, QFF, DD, QDD, FXY, QFXY,
    DXY, QDXY, HXY, QHXY, FXI, QFXI, DXI, QDXI, HXI, QHXI,
    T, QT, TD, QTD, TN, QTN, HTN, QHTN, TX, QTX, HTX, QHTX,
    U, QU
FROM read_csv('data/raw/H_33_*.csv.gz',
    delim=';',
    header=true,
    ignore_errors=true);

-- 4. Load IGN BD Forêt V2 vegetation polygons (Shapefile via spatial extension)
INSTALL spatial;
LOAD spatial;
TRUNCATE bronze.raw_bdforet;
INSERT INTO bronze.raw_bdforet
SELECT ID, CODE_TFV, TFV, TFV_G11, ESSENCE
FROM ST_Read('data/raw/bd_foret/BDFORET_2-0__SHP_LAMB93_D033_2017-05-10/BDFORET/1_DONNEES_LIVRAISON/BDF_2-0_SHP_LAMB93_D033/FORMATION_VEGETALE.shp');

-- 5. Load Copernicus ERA5 Daily FWI Gironde (2016-2025)
TRUNCATE bronze.raw_copernicus_fwi;
INSERT INTO bronze.raw_copernicus_fwi
SELECT * FROM read_csv('data/raw/copernicus_era5_fwi_33_2016_2025.csv',
    header=true,
    delim=',',
    all_varchar=true);

-- 6. Load Official Gironde Commune GPS Centroids (geo.api.gouv.fr)
TRUNCATE bronze.raw_communes_geo;
INSERT INTO bronze.raw_communes_geo
SELECT * FROM read_csv('data/raw/communes_gironde_33_geo.csv',
    header=true,
    delim=',',
    all_varchar=true);
