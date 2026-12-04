-- =============================================================================
-- SDIS 33 Wildfire Analytics: 5 Operational Decision KPIs
-- Target: feux_foret_nouvelle_aquitaine.duckdb
-- Author: Ayoub AZACRI (@Ayoub-Azacri) - Project Lead & Pipeline Integration
-- Reference: kpi/02_fiches_indicateurs.md (RNCP 36209 Niveau 7 · UE01.B / UE01.C)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- KPI 1: Taux de feux non anticipés (KPI Principal · Alerting Météo des forêts)
-- Objectif SMART: Plafonner à moins de 15% les feux > 5 ha survenus sous vigilance basse (< 3)
-- -----------------------------------------------------------------------------
WITH feux_estivaux AS (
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
)
SELECT 
    COUNT(*) AS total_feux_estivaux,
    SUM(est_feu_majeur) AS feux_majeurs_sup_5ha,
    SUM(est_non_anticipe) AS feux_non_anticipes,
    ROUND(COALESCE(SUM(est_non_anticipe)::DOUBLE / NULLIF(SUM(est_feu_majeur), 0) * 100.0, 0.0), 2) AS taux_feux_non_anticipes_pct,
    CASE 
        WHEN COALESCE(SUM(est_non_anticipe)::DOUBLE / NULLIF(SUM(est_feu_majeur), 0) * 100.0, 0.0) <= 15.0 THEN 'CONFORME (<= 15%)'
        ELSE 'ALERTE SEUIL DEPASSE (> 15%)'
    END AS evaluation_smart
FROM feux_estivaux;

-- -----------------------------------------------------------------------------
-- Garde-fou obligatoire: Taux de fausses alertes (Contrepoids Goodhart au KPI 1)
-- Objectif: Ne pas dépasser 35% de journées en alerte orange/rouge sans feu > 1 ha
-- -----------------------------------------------------------------------------
WITH jours_vigilance_haute AS (
    SELECT 
        d.date_jour,
        MAX(m.niveau_danger_mdf) AS max_niveau_mdf
    FROM gold.dim_meteo m
    JOIN gold.dim_calendrier d ON m.date_jour = d.date_jour
    WHERE d.est_ete = TRUE
      AND m.niveau_danger_mdf >= 3
    GROUP BY d.date_jour
),
feux_par_jour AS (
    SELECT 
        date_jour,
        COUNT(*) FILTER (WHERE surface_brulee_ha > 1.0) AS nb_feux_sup_1ha
    FROM gold.fait_feux
    GROUP BY date_jour
)
SELECT 
    COUNT(j.date_jour) AS jours_alerte_orange_rouge,
    COUNT(j.date_jour) FILTER (WHERE COALESCE(f.nb_feux_sup_1ha, 0) = 0) AS jours_sans_feu_majeur,
    ROUND(
        COUNT(j.date_jour) FILTER (WHERE COALESCE(f.nb_feux_sup_1ha, 0) = 0)::DOUBLE 
        / NULLIF(COUNT(j.date_jour), 0) * 100.0, 2
    ) AS taux_fausses_alertes_pct,
    CASE 
        WHEN COUNT(j.date_jour) FILTER (WHERE COALESCE(f.nb_feux_sup_1ha, 0) = 0)::DOUBLE / NULLIF(COUNT(j.date_jour), 0) * 100.0 <= 35.0 THEN 'ACCEPTABLE (<= 35%)'
        ELSE 'SUR-MOBILISATION CRITIQUE (> 35%)'
    END AS evaluation_garde_fou
FROM jours_vigilance_haute j
LEFT JOIN feux_par_jour f ON j.date_jour = f.date_jour;

-- -----------------------------------------------------------------------------
-- KPI 2: Vulnérabilité spatiale par massif forestier et statut d'interface (WUI)
-- -----------------------------------------------------------------------------
SELECT 
    c.zone_massif,
    c.statut_wui,
    COUNT(DISTINCT c.code_insee) AS nb_communes,
    COUNT(f.id_incendie) AS total_feux,
    ROUND(SUM(COALESCE(f.surface_brulee_ha, 0.0)), 1) AS surface_brulee_totale_ha,
    ROUND(AVG(COALESCE(f.surface_brulee_ha, 0.0)), 2) AS surface_moyenne_par_feu_ha
FROM gold.dim_communes c
LEFT JOIN gold.fait_feux f ON c.code_insee = f.code_insee
GROUP BY c.zone_massif, c.statut_wui
ORDER BY surface_brulee_totale_ha DESC;

-- -----------------------------------------------------------------------------
-- KPI 3: Concentration horaire sur le pic thermique (14h-18h UTC)
-- -----------------------------------------------------------------------------
SELECT 
    CASE 
        WHEN f.heure_alerte BETWEEN 14 AND 18 THEN '14h - 18h UTC (Pic thermique)'
        WHEN f.heure_alerte BETWEEN 10 AND 13 THEN '10h - 13h UTC (Matinée/Midi)'
        WHEN f.heure_alerte BETWEEN 19 AND 22 THEN '19h - 22h UTC (Soirée)'
        ELSE 'Nuit (23h - 09h UTC)'
    END AS tranche_horaire,
    COUNT(f.id_incendie) AS nb_feux,
    ROUND(COUNT(f.id_incendie)::DOUBLE / (SELECT COUNT(*) FROM gold.fait_feux) * 100.0, 1) AS part_feux_pct,
    ROUND(SUM(f.surface_brulee_ha), 1) AS surface_totale_ha,
    ROUND(AVG(m.temperature_max_c), 1) AS temp_max_moyenne_c,
    ROUND(AVG(m.humidite_min_pct), 1) AS humidite_min_moyenne_pct,
    ROUND(AVG(m.vitesse_vent_max_kmh), 1) AS vent_max_moyen_kmh
FROM gold.fait_feux f
JOIN gold.dim_meteo m ON f.station_id = m.station_id AND f.date_jour = m.date_jour
GROUP BY 1
ORDER BY nb_feux DESC;

-- -----------------------------------------------------------------------------
-- KPI 4: Bilan annuel comparatif des saisons feux de forêt en Gironde
-- -----------------------------------------------------------------------------
SELECT 
    d.annee,
    COUNT(f.id_incendie) AS nb_feux,
    COUNT(DISTINCT f.code_insee) AS nb_communes_touchees,
    ROUND(SUM(f.surface_brulee_ha), 1) AS surface_totale_brulee_ha,
    ROUND(SUM(f.surface_foret_ha), 1) AS surface_foret_perdue_ha,
    ROUND(MAX(f.surface_brulee_ha), 1) AS plus_grand_feu_ha
FROM gold.dim_calendrier d
JOIN gold.fait_feux f ON d.date_jour = f.date_jour
GROUP BY d.annee
ORDER BY d.annee;
