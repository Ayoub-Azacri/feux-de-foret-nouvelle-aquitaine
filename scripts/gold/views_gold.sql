-- =============================================================================
-- Gold Views: Pre-Computed Analytical Views for Decision Support & DataViz
-- Target: feux_foret_nouvelle_aquitaine.duckdb
-- Author: SDIS 33 Data Engineering Team (RNCP 36209 Niveau 7 · UE01.B / UE01.C)
-- Standards: Dimensional Modeling (Kimball), CTE 3-Tier Layering, Window Functions
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS gold;

-- -----------------------------------------------------------------------------
-- 1. View: gold.v_kpi_vigilance (KPI 1 Alerting Météo & Garde-fou de sur-mobilisation)
-- Purpose: Evaluate warning accuracy for fires > 5 ha and false alarm rate under orange/red alert
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_vigilance AS
WITH base_feux_ete AS (
    SELECT 
        f.id_incendie,
        f.surface_brulee_ha,
        m.niveau_danger_mdf,
        CASE WHEN f.surface_brulee_ha > 5.0 THEN 1 ELSE 0 END AS est_feu_majeur,
        CASE WHEN f.surface_brulee_ha > 5.0 AND m.niveau_danger_mdf < 3 THEN 1 ELSE 0 END AS est_non_anticipe
    FROM gold.fait_feux f
    JOIN gold.dim_calendrier d ON f.date_jour = d.date_jour
    JOIN gold.dim_meteo m ON f.station_id = m.station_id AND f.date_jour = m.date_jour
    WHERE d.est_ete = TRUE
      AND d.annee IN (SELECT DISTINCT EXTRACT(YEAR FROM date_jour)::INTEGER FROM silver.vigilance_clean)
),
aggregat_feux AS (
    SELECT 
        COUNT(*) AS total_feux_estivaux,
        SUM(est_feu_majeur) AS feux_majeurs_sup_5ha,
        SUM(est_non_anticipe) AS feux_non_anticipes,
        ROUND(COALESCE(SUM(est_non_anticipe)::DOUBLE / NULLIF(SUM(est_feu_majeur), 0) * 100.0, 0.0), 2) AS taux_feux_non_anticipes_pct,
        CASE 
            WHEN COALESCE(SUM(est_non_anticipe)::DOUBLE / NULLIF(SUM(est_feu_majeur), 0) * 100.0, 0.0) <= 15.0 THEN 'CONFORME (<= 15%)'
            ELSE 'ALERTE SEUIL DEPASSE (> 15%)'
        END AS evaluation_kpi1
    FROM base_feux_ete
),
base_jours_vigilance AS (
    SELECT 
        d.date_jour,
        MAX(m.niveau_danger_mdf) AS max_niveau_mdf
    FROM gold.dim_meteo m
    JOIN gold.dim_calendrier d ON m.date_jour = d.date_jour
    WHERE d.est_ete = TRUE
      AND m.niveau_danger_mdf >= 3
      AND d.annee IN (SELECT DISTINCT EXTRACT(YEAR FROM date_jour)::INTEGER FROM gold.fait_feux)
      AND d.annee IN (SELECT DISTINCT EXTRACT(YEAR FROM date_jour)::INTEGER FROM silver.vigilance_clean)
    GROUP BY d.date_jour
),
feux_par_jour AS (
    SELECT 
        date_jour,
        COUNT(*) FILTER (WHERE surface_brulee_ha > 1.0) AS nb_feux_sup_1ha
    FROM gold.fait_feux
    GROUP BY date_jour
),
aggregat_garde_fou AS (
    SELECT 
        COUNT(j.date_jour) AS jours_alerte_vigilance_haute,
        COUNT(j.date_jour) FILTER (WHERE COALESCE(f.nb_feux_sup_1ha, 0) = 0) AS jours_sans_feu_majeur,
        ROUND(
            COUNT(j.date_jour) FILTER (WHERE COALESCE(f.nb_feux_sup_1ha, 0) = 0)::DOUBLE 
            / NULLIF(COUNT(j.date_jour), 0) * 100.0, 2
        ) AS taux_fausses_alertes_pct,
        CASE 
            WHEN COUNT(j.date_jour) FILTER (WHERE COALESCE(f.nb_feux_sup_1ha, 0) = 0)::DOUBLE / NULLIF(COUNT(j.date_jour), 0) * 100.0 <= 35.0 THEN 'ACCEPTABLE (<= 35%)'
            ELSE 'SUR-MOBILISATION CRITIQUE (> 35%)'
        END AS evaluation_garde_fou
    FROM base_jours_vigilance j
    LEFT JOIN feux_par_jour f ON j.date_jour = f.date_jour
)
SELECT 
    af.total_feux_estivaux,
    af.feux_majeurs_sup_5ha,
    af.feux_non_anticipes,
    af.taux_feux_non_anticipes_pct,
    af.evaluation_kpi1,
    ag.jours_alerte_vigilance_haute,
    ag.jours_sans_feu_majeur,
    ag.taux_fausses_alertes_pct,
    ag.evaluation_garde_fou
FROM aggregat_feux af
CROSS JOIN aggregat_garde_fou ag;

-- -----------------------------------------------------------------------------
-- 2. View: gold.v_kpi_massifs (KPI 2 Vulnérabilité territoriale & Interface forêt-habitat)
-- Purpose: Magnitude & Part-to-Whole analysis by forest massif and WUI interface status
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_massifs AS
WITH massifs_aggregation AS (
    SELECT 
        c.zone_massif,
        c.statut_wui,
        COUNT(DISTINCT c.code_insee) AS nb_communes,
        COUNT(f.id_incendie) AS total_feux,
        ROUND(COALESCE(SUM(f.surface_brulee_ha), 0.0), 1) AS surface_brulee_totale_ha,
        ROUND(COALESCE(AVG(f.surface_brulee_ha), 0.0), 2) AS surface_moyenne_par_feu_ha,
        ROUND(AVG(c.taux_pin_pct), 1) AS taux_pin_moyen_pct
    FROM gold.dim_communes c
    LEFT JOIN gold.fait_feux f ON c.code_insee = f.code_insee
    GROUP BY c.zone_massif, c.statut_wui
)
SELECT 
    zone_massif,
    statut_wui,
    nb_communes,
    total_feux,
    surface_brulee_totale_ha,
    surface_moyenne_par_feu_ha,
    taux_pin_moyen_pct,
    ROUND(
        surface_brulee_totale_ha / NULLIF(SUM(surface_brulee_totale_ha) OVER (), 0) * 100.0, 1
    ) AS part_surface_pct
FROM massifs_aggregation
ORDER BY surface_brulee_totale_ha DESC;

-- -----------------------------------------------------------------------------
-- 3. View: gold.v_kpi_horaires (KPI 3 Pic opérationnel thermique 16h-20h heure française)
-- Purpose: Temporal concentration analysis in French local summer time (UTC+2) for shift alignment
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_horaires AS
WITH base_incidents AS (
    SELECT 
        f.id_incendie,
        f.surface_brulee_ha,
        m.temperature_max_c,
        m.humidite_min_pct,
        m.vitesse_vent_max_kmh,
        CASE 
            WHEN f.heure_alerte BETWEEN 14 AND 18 THEN '16h - 20h (Pic thermique)'
            WHEN f.heure_alerte BETWEEN 10 AND 13 THEN '12h - 16h (Midi / Garde)'
            WHEN f.heure_alerte BETWEEN 19 AND 22 THEN '21h - 00h (Soirée)'
            ELSE '01h - 11h (Nuit / Matin)'
        END AS tranche_horaire,
        CASE 
            WHEN f.heure_alerte BETWEEN 14 AND 18 THEN 1
            WHEN f.heure_alerte BETWEEN 10 AND 13 THEN 2
            WHEN f.heure_alerte BETWEEN 19 AND 22 THEN 3
            ELSE 4
        END AS ordre_affichage
    FROM gold.fait_feux f
    JOIN gold.dim_meteo m ON f.station_id = m.station_id AND f.date_jour = m.date_jour
),
aggregats_horaires AS (
    SELECT 
        tranche_horaire,
        ordre_affichage,
        COUNT(id_incendie) AS nb_feux,
        ROUND(SUM(surface_brulee_ha), 1) AS surface_totale_ha,
        ROUND(AVG(temperature_max_c), 1) AS temp_max_moyenne_c,
        ROUND(AVG(humidite_min_pct), 1) AS humidite_min_moyenne_pct,
        ROUND(AVG(vitesse_vent_max_kmh), 1) AS vent_max_moyen_kmh
    FROM base_incidents
    GROUP BY tranche_horaire, ordre_affichage
)
SELECT 
    tranche_horaire,
    nb_feux,
    ROUND(nb_feux::DOUBLE / NULLIF(SUM(nb_feux) OVER (), 0) * 100.0, 1) AS part_feux_pct,
    surface_totale_ha,
    ROUND(surface_totale_ha / NULLIF(SUM(surface_totale_ha) OVER (), 0) * 100.0, 1) AS part_surface_pct,
    temp_max_moyenne_c,
    humidite_min_moyenne_pct,
    vent_max_moyen_kmh
FROM aggregats_horaires
ORDER BY ordre_affichage;

-- -----------------------------------------------------------------------------
-- 4. View: gold.v_kpi_communes_ranking (Classement sans trou des communes sinistrées)
-- Purpose: Window ranking function DENSE_RANK() for targeted preventive prevention
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_communes_ranking AS
WITH agregat_communes AS (
    SELECT 
        c.code_insee,
        c.nom_commune,
        c.zone_massif,
        c.statut_wui,
        c.latitude,
        c.longitude,
        c.distance_copernicus_km,
        COUNT(f.id_incendie) AS total_feux,
        ROUND(SUM(f.surface_brulee_ha), 1) AS surface_totale_ha,
        ROUND(AVG(f.surface_brulee_ha), 2) AS surface_moyenne_ha,
        ROUND(MAX(f.surface_brulee_ha), 1) AS plus_grand_feu_ha
    FROM gold.dim_communes c
    JOIN gold.fait_feux f ON c.code_insee = f.code_insee
    GROUP BY c.code_insee, c.nom_commune, c.zone_massif, c.statut_wui, c.latitude, c.longitude, c.distance_copernicus_km
)
SELECT 
    DENSE_RANK() OVER (ORDER BY surface_totale_ha DESC) AS rang,
    code_insee,
    nom_commune,
    zone_massif,
    statut_wui,
    latitude,
    longitude,
    distance_copernicus_km,
    total_feux,
    surface_totale_ha,
    surface_moyenne_ha,
    plus_grand_feu_ha,
    ROUND(surface_totale_ha / NULLIF(SUM(surface_totale_ha) OVER (), 0) * 100.0, 2) AS part_surface_departementale_pct
FROM agregat_communes
ORDER BY rang ASC;

-- -----------------------------------------------------------------------------
-- 5. View: gold.v_kpi_bilan_annuel (KPI 4 Trajectoire pluriannuelle des feux)
-- Purpose: Multi-year trend analysis (2020-2026) for departmental reporting
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_bilan_annuel AS
SELECT 
    d.annee,
    COUNT(f.id_incendie) AS nb_feux,
    COUNT(DISTINCT f.code_insee) AS nb_communes_touchees,
    ROUND(SUM(f.surface_brulee_ha), 1) AS surface_totale_brulee_ha,
    ROUND(SUM(f.surface_foret_ha), 1) AS surface_foret_perdue_ha,
    ROUND(AVG(f.surface_brulee_ha), 2) AS surface_moyenne_ha,
    ROUND(MAX(f.surface_brulee_ha), 1) AS plus_grand_feu_ha
FROM gold.dim_calendrier d
JOIN gold.fait_feux f ON d.date_jour = f.date_jour
GROUP BY d.annee
ORDER BY d.annee ASC;

-- -----------------------------------------------------------------------------
-- 6. View: gold.v_kpi_dynamique_mensuelle (KPI 4bis Dynamique mensuelle estivale 2025)
-- Purpose: Monthly breakdown during summer campaign (June-September 2025)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_dynamique_mensuelle AS
SELECT 
    d.mois,
    CASE d.mois 
        WHEN 6 THEN 'Juin'
        WHEN 7 THEN 'Juillet'
        WHEN 8 THEN 'Août'
        WHEN 9 THEN 'Septembre'
        ELSE d.libelle_mois
    END AS mois_fr,
    COUNT(f.id_incendie) AS nb_feux,
    ROUND(SUM(f.surface_brulee_ha), 1) AS surface_totale_brulee_ha,
    ROUND(SUM(f.surface_foret_ha), 1) AS surface_foret_perdue_ha,
    ROUND(AVG(f.surface_brulee_ha), 2) AS surface_moyenne_ha,
    ROUND(MAX(f.surface_brulee_ha), 1) AS plus_grand_feu_ha,
    ROUND(SUM(f.surface_brulee_ha) / NULLIF(SUM(SUM(f.surface_brulee_ha)) OVER (), 0) * 100.0, 1) AS part_surface_estivale_pct
FROM gold.dim_calendrier d
JOIN gold.fait_feux f ON d.date_jour = f.date_jour
WHERE d.est_ete = TRUE
GROUP BY d.mois, d.libelle_mois
ORDER BY d.mois ASC;

-- -----------------------------------------------------------------------------
-- 7. View: gold.v_validation_copernicus_mdf (Cross-validation 2024-2025)
-- Purpose: Compare Copernicus ERA5 FWI, Météo des forêts, and Météo-France stations
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_validation_copernicus_mdf AS
WITH meteo_jour AS (
    SELECT
        date_jour,
        ROUND(AVG(temperature_max_c), 2) AS station_tmax_c,
        ROUND(AVG(humidite_min_pct), 2) AS station_rhmin_pct,
        ROUND(AVG(vitesse_vent_max_kmh), 2) AS station_vent_max_kmh
    FROM gold.dim_meteo
    WHERE nom_station <> 'GIRONDE_COPERNICUS_ERA5'
    GROUP BY date_jour
),
feux_jour AS (
    SELECT
        date_jour,
        COUNT(*) AS nb_feux,
        COUNT(*) FILTER (WHERE surface_brulee_ha > 1.0) AS nb_feux_sup_1ha,
        COUNT(*) FILTER (WHERE surface_brulee_ha > 5.0) AS nb_feux_sup_5ha,
        ROUND(SUM(surface_brulee_ha), 2) AS surface_totale_ha
    FROM gold.fait_feux
    GROUP BY date_jour
)
SELECT
    v.date_jour,
    EXTRACT(YEAR FROM v.date_jour)::INTEGER AS annee,
    v.niveau_danger_j1 AS niveau_mdf,
    v.libelle_danger_j1 AS libelle_mdf,
    c.fwi AS copernicus_fwi,
    c.classe_danger_effis,
    c.libelle_danger_effis,
    c.temperature_max_c AS copernicus_tmax_c,
    c.humidite_min_pct AS copernicus_rhmin_pct,
    c.vent_max_kmh AS copernicus_vent_max_kmh,
    c.pluie_mm AS copernicus_pluie_mm,
    m.station_tmax_c,
    m.station_rhmin_pct,
    m.station_vent_max_kmh,
    COALESCE(f.nb_feux, 0) AS nb_feux,
    COALESCE(f.nb_feux_sup_1ha, 0) AS nb_feux_sup_1ha,
    COALESCE(f.nb_feux_sup_5ha, 0) AS nb_feux_sup_5ha,
    COALESCE(f.surface_totale_ha, 0.0) AS surface_totale_ha
FROM silver.vigilance_clean v
JOIN silver.copernicus_fwi_jour c ON v.date_jour = c.date_jour
LEFT JOIN meteo_jour m ON v.date_jour = m.date_jour
LEFT JOIN feux_jour f ON v.date_jour = f.date_jour
WHERE EXTRACT(YEAR FROM v.date_jour)::INTEGER IN (
    SELECT DISTINCT EXTRACT(YEAR FROM date_jour)::INTEGER FROM gold.fait_feux
)
ORDER BY v.date_jour ASC;

-- -----------------------------------------------------------------------------
-- 8. View: gold.v_kpi_vigilance_10y (10-Year Summer Vigilance 2016-2025, FWI >= 21.3 High)
-- Purpose: Measure inter-annual noise across 10 summers using Copernicus ERA5 FWI
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_vigilance_10y AS
WITH feux_jour AS (
    SELECT
        date_jour,
        COUNT(*) AS nb_feux,
        COUNT(*) FILTER (WHERE surface_brulee_ha > 1.0) AS nb_feux_sup_1ha,
        COUNT(*) FILTER (WHERE surface_brulee_ha > 5.0) AS nb_feux_sup_5ha,
        ROUND(SUM(surface_brulee_ha), 2) AS surface_totale_ha
    FROM gold.fait_feux
    GROUP BY date_jour
),
base_ete AS (
    SELECT
        d.annee,
        c.date_jour,
        c.fwi,
        c.classe_danger_effis,
        COALESCE(f.nb_feux, 0) AS nb_feux,
        COALESCE(f.nb_feux_sup_1ha, 0) AS nb_feux_sup_1ha,
        COALESCE(f.nb_feux_sup_5ha, 0) AS nb_feux_sup_5ha,
        COALESCE(f.surface_totale_ha, 0.0) AS surface_totale_ha
    FROM silver.copernicus_fwi_jour c
    JOIN gold.dim_calendrier d ON c.date_jour = d.date_jour
    LEFT JOIN feux_jour f ON c.date_jour = f.date_jour
    WHERE d.est_ete = TRUE
)
SELECT
    annee,
    SUM(nb_feux) AS total_feux_estivaux,
    SUM(nb_feux_sup_5ha) AS feux_majeurs_sup_5ha,
    SUM(CASE WHEN classe_danger_effis < 4 THEN nb_feux_sup_5ha ELSE 0 END) AS feux_sup_5ha_non_anticipes,
    ROUND(
        SUM(CASE WHEN classe_danger_effis < 4 THEN nb_feux_sup_5ha ELSE 0 END)::DOUBLE
        / NULLIF(SUM(nb_feux_sup_5ha), 0) * 100.0,
        2
    ) AS taux_non_anticipes_pct,
    COUNT(*) FILTER (WHERE classe_danger_effis >= 4) AS jours_fwi_high_plus,
    COUNT(*) FILTER (WHERE classe_danger_effis >= 4 AND nb_feux_sup_1ha = 0) AS jours_fausses_alertes,
    ROUND(
        COUNT(*) FILTER (WHERE classe_danger_effis >= 4 AND nb_feux_sup_1ha = 0)::DOUBLE
        / NULLIF(COUNT(*) FILTER (WHERE classe_danger_effis >= 4), 0) * 100.0,
        2
    ) AS taux_fausses_alertes_pct,
    ROUND(SUM(surface_totale_ha), 1) AS surface_estivale_ha
FROM base_ete
GROUP BY annee
ORDER BY annee ASC;

-- -----------------------------------------------------------------------------
-- 9. View: gold.v_kpi_semaine_weekend (Weekday vs Weekend Analysis, 2016-2025)
-- Purpose: Compare fire frequency and burned area between weekdays and weekends
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_semaine_weekend AS
WITH jours_calendrier AS (
    SELECT
        est_weekend,
        COUNT(*) AS nb_jours_periode
    FROM gold.dim_calendrier
    WHERE annee BETWEEN 2016 AND 2025
    GROUP BY est_weekend
),
feux_agreges AS (
    SELECT
        d.est_weekend,
        COUNT(f.id_incendie) AS nb_feux,
        COUNT(f.id_incendie) FILTER (WHERE f.surface_brulee_ha > 5.0) AS nb_feux_sup_5ha,
        ROUND(SUM(f.surface_brulee_ha), 1) AS surface_totale_ha,
        ROUND(MEDIAN(f.surface_brulee_ha), 4) AS surface_mediane_ha
    FROM gold.fait_feux f
    JOIN gold.dim_calendrier d ON f.date_jour = d.date_jour
    GROUP BY d.est_weekend
)
SELECT
    CASE WHEN f.est_weekend THEN 'Week-end (Sam-Dim)' ELSE 'Semaine (Lun-Ven)' END AS periode_semaine,
    f.est_weekend,
    j.nb_jours_periode,
    f.nb_feux,
    ROUND(f.nb_feux::DOUBLE / NULLIF(SUM(f.nb_feux) OVER (), 0) * 100.0, 2) AS part_feux_pct,
    ROUND(f.nb_feux::DOUBLE / NULLIF(j.nb_jours_periode, 0), 3) AS feux_par_jour,
    f.nb_feux_sup_5ha,
    f.surface_totale_ha,
    ROUND(f.surface_totale_ha / NULLIF(SUM(f.surface_totale_ha) OVER (), 0) * 100.0, 2) AS part_surface_pct,
    f.surface_mediane_ha
FROM feux_agreges f
JOIN jours_calendrier j ON f.est_weekend = j.est_weekend
ORDER BY f.est_weekend ASC;

-- -----------------------------------------------------------------------------
-- 10. View: gold.v_kpi_fwi_simulation (Daily Summer FWI & Fires, 2016-2025)
-- Purpose: Power the interactive FWI threshold decision slider in Streamlit Tab 5
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW gold.v_kpi_fwi_simulation AS
WITH feux_jour AS (
    SELECT
        date_jour,
        COUNT(*) AS nb_feux,
        COUNT(*) FILTER (WHERE surface_brulee_ha > 5.0) AS nb_feux_sup_5ha
    FROM gold.fait_feux
    GROUP BY date_jour
)
SELECT
    c.date_jour,
    d.annee,
    c.fwi,
    COALESCE(f.nb_feux, 0) AS nb_feux,
    COALESCE(f.nb_feux_sup_5ha, 0) AS nb_feux_sup_5ha
FROM silver.copernicus_fwi_jour c
JOIN gold.dim_calendrier d ON c.date_jour = d.date_jour
LEFT JOIN feux_jour f ON c.date_jour = f.date_jour
WHERE d.est_ete = TRUE
  AND d.annee BETWEEN 2016 AND 2025
  AND c.fwi IS NOT NULL
ORDER BY c.date_jour ASC;


