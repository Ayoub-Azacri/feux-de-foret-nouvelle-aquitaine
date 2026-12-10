# Catalogue de données et lignage de l'entrepôt (SDIS 33)

Ce document recense les 4 tables du schéma en étoile Gold, la table Silver `silver.copernicus_fwi_jour` (issue de `bronze.raw_copernicus_fwi`) et les 10 vues analytiques de la couche `gold` dans l'entrepôt `feux_foret_nouvelle_aquitaine.duckdb`. Chaque nom de table, de colonne, de type et de règle métier est vérifié directement sur `scripts/bronze/`, `scripts/silver/` et `scripts/gold/`.

## Vue d'ensemble du schema en etoile

L'entrepot repose sur une table de faits centrale (`gold.fait_feux`) reliee a trois dimensions (`gold.dim_calendrier`, `gold.dim_communes`, `gold.dim_meteo`).

| Objet | Type | Grain | Cle primaire |
| :--- | :--- | :--- | :--- |
| `gold.fait_feux` | Table de faits | 1 ligne par incendie BDIFF en Gironde | `id_incendie` |
| `gold.dim_calendrier` | Dimension | 1 ligne par jour du `2016-01-01` au `2026-12-31` | `date_jour` |
| `gold.dim_communes` | Dimension | 1 ligne par commune de Gironde (`code_departement = '33'`) | `code_insee` |
| `gold.dim_meteo` | Dimension | 1 ligne par station Meteo-France et par jour (`2020-2026`) + rétro-remplissage Copernicus ERA5 (`2016-2019`) | `(station_id, date_jour)` |
| `silver.copernicus_fwi_jour` | Table Silver (lignage 10 ans) | 1 ligne par jour en Gironde (`44.74, -0.68`) du `2016-01-01` au `2025-12-31` (`3 653` jours) | `date_jour` |
| `silver.communes_geo_clean` | Table Silver (pont spatial) | 1 ligne par commune de Gironde (`534` communes, `geo.api.gouv.fr`) reliant `code_insee` à `(latitude, longitude)` | `code_insee` |

## Tables de la couche Gold

### `gold.fait_feux`

Table de faits centrale regroupant chaque incendie nettoye depuis `silver.incendies_clean`.

| Colonne | Type DuckDB | Contrainte | Description metier |
| :--- | :--- | :--- | :--- |
| `id_incendie` | `VARCHAR` | `PRIMARY KEY` | Identifiant unique de l'incendie issu de BDIFF |
| `code_insee` | `VARCHAR(5)` | `NOT NULL` (FK -> `gold.dim_communes.code_insee`) | Code INSEE a 5 caracteres de la commune touchee |
| `date_jour` | `DATE` | `NOT NULL` (FK -> `gold.dim_calendrier.date_jour`) | Date calendaire de la premiere alerte (UTC) |
| `station_id` | `VARCHAR` | `NOT NULL` (FK -> `gold.dim_meteo.station_id`) | Identifiant de la station meteo associee a l'incendie |
| `date_alerte_utc` | `TIMESTAMPTZ` | `NOT NULL` | Horodatage complet de la premiere alerte en UTC |
| `heure_alerte` | `INTEGER` | `NOT NULL` | Heure entiere extraite de `date_alerte_utc` (0 a 23 UTC) |
| `surface_brulee_ha` | `DOUBLE` | `NOT NULL` | Surface totale parcourue exprimee en hectares |
| `surface_brulee_m2` | `DOUBLE` | `NOT NULL` | Surface totale parcourue exprimee en metres carres |
| `surface_foret_ha` | `DOUBLE` | `NOT NULL` | Part forestiere brulee en hectares |
| `nature` | `VARCHAR` | Nullable | Nature ou cause declaree du depart de feu (note : `type_peuplement` a ete retire de Gold car vide a 100 % sur les 1 380 feux de Gironde) |

Regle de rattachement meteo (`scripts/gold/load_gold.sql`, `DEC-014`) : pour chaque incendie, la requete joint `gold.dim_communes` (centroide GPS WGS84 issu de `geo.api.gouv.fr`) aux coordonnees des 31 stations Meteo-France actives a la meme `date_jour` et rattache le feu a la station la plus proche par distance geographique (`30` stations distinctes reliees). En l'absence de station active (archive 2016-2019), le repli s'effectue sur `33281001` (retro-remplissage Copernicus ERA5).

### `gold.dim_calendrier`

Dimension temporelle generee de maniere continue entre `2016-01-01` et `2026-12-31` (`range(DATE '2016-01-01', DATE '2027-01-01', INTERVAL 1 DAY)`).

| Colonne | Type DuckDB | Contrainte | Description metier |
| :--- | :--- | :--- | :--- |
| `date_jour` | `DATE` | `PRIMARY KEY` | Date calendaire au format ISO `YYYY-MM-DD` |
| `annee` | `INTEGER` | `NOT NULL` | Annee civile (2020 a 2026) |
| `mois` | `INTEGER` | `NOT NULL` | Numero du mois (1 a 12) |
| `libelle_mois` | `VARCHAR` | `NOT NULL` | Nom du mois produit par `strftime(d, '%B')` |
| `jour` | `INTEGER` | `NOT NULL` | Jour du mois (1 a 31) |
| `jour_semaine` | `INTEGER` | `NOT NULL` | Jour ISO de la semaine (1 = lundi a 7 = dimanche) |
| `libelle_jour` | `VARCHAR` | `NOT NULL` | Nom du jour produit par `strftime(d, '%A')` |
| `est_ete` | `BOOLEAN` | `NOT NULL` | `TRUE` pour les mois de juin a septembre (`mois IN (6, 7, 8, 9)`), `FALSE` sinon |
| `est_weekend` | `BOOLEAN` | `NOT NULL` | `TRUE` pour samedi et dimanche (`jour_semaine IN (6, 7)`), `FALSE` sinon |

### `gold.dim_communes`

Dimension territoriale consolidant les communes presentes dans `silver.incendies_clean` et `silver.meteo_stations_clean`, dedoublonnee par `code_insee` via `QUALIFY ROW_NUMBER()`.

| Colonne | Type DuckDB | Contrainte | Description metier |
| :--- | :--- | :--- | :--- |
| `code_insee` | `VARCHAR(5)` | `PRIMARY KEY` | Code INSEE officiel sur 5 caracteres |
| `nom_commune` | `VARCHAR` | `NOT NULL` | Libelle de la commune ou de la station associee |
| `code_departement` | `VARCHAR(2)` | `NOT NULL DEFAULT '33'` | Code du departement (Gironde : `'33'`) |
| `zone_massif` | `VARCHAR` | `NOT NULL` | Secteur forestier (`Massif des Landes de Gascogne`, `Medoc`, `Haute-Gironde`, `Entre-deux-Mers / Autre`) |
| `surface_foret_ha` | `DOUBLE` | `NOT NULL DEFAULT 0.0` | Estimation de surface forestiere communale en hectares |
| `surface_pin_ha` | `DOUBLE` | `NOT NULL DEFAULT 0.0` | Estimation de surface en pin maritime en hectares |
| `taux_pin_pct` | `DOUBLE` | `NOT NULL DEFAULT 0.0` | Part estimee de pin maritime en pourcentage (`72.5` par defaut au chargement) |
| `statut_wui` | `VARCHAR` | `NOT NULL` | Niveau d'exposition interface foret-habitat (`Tres Fort`, `Fort`, `Moyen`, `Faible`) calcule sur la sinistralite |
| `latitude` | `DOUBLE` | `NOT NULL` | Latitude WGS84 du centroïde géométrique communal (`geo.api.gouv.fr` champ `centre`, et non la mairie, `DEC-014`) |
| `longitude` | `DOUBLE` | `NOT NULL` | Longitude WGS84 du centroïde géométrique communal (`geo.api.gouv.fr` champ `centre`, et non la mairie, `DEC-014`) |
| `distance_copernicus_km` | `DOUBLE` | `NOT NULL` | Distance Haversine en km entre la commune et le centroïde Copernicus (`44.74, -0.68`) |
| `population` | `INTEGER` | `NOT NULL` | Population municipale officielle issue de `geo.api.gouv.fr` |

### `gold.dim_meteo`

Dimension meteorologique quotidienne construite par agregation de `silver.meteo_stations_clean` et jointure gauche sur `silver.vigilance_clean` par `date_jour`.

| Colonne | Type DuckDB | Contrainte | Description metier |
| :--- | :--- | :--- | :--- |
| `station_id` | `VARCHAR` | `PRIMARY KEY` (composant 1) | Identifiant de la station Meteo-France (ex. `33281001`) |
| `nom_station` | `VARCHAR` | `NOT NULL` | Nom usuel de la station meteorologique |
| `date_jour` | `DATE` | `PRIMARY KEY` (composant 2) | Jour d'observation (UTC) |
| `temperature_max_c` | `DOUBLE` | Nullable | Temperature maximale journaliere en degres Celsius |
| `temperature_moy_c` | `DOUBLE` | Nullable | Temperature moyenne journaliere en degres Celsius |
| `humidite_min_pct` | `DOUBLE` | Nullable | Humidite relative minimale journaliere en pourcentage |
| `vitesse_vent_max_kmh` | `DOUBLE` | Nullable | Vitesse de vent maximale journaliere en km/h |
| `vitesse_vent_moy_kmh` | `DOUBLE` | Nullable | Vitesse de vent moyenne journaliere en km/h |
| `rafale_max_kmh` | `DOUBLE` | Nullable | Rafale maximale journaliere en km/h |
| `niveau_danger_mdf` | `INTEGER` | Nullable | Niveau Meteo des forets J+1 (1 = Vert a 4 = Rouge, `COALESCE(..., 1)` au chargement) |
| `libelle_danger_mdf` | `VARCHAR` | Nullable | Libelle du niveau Meteo des forets (`'Vert'` par defaut si absent) |

## Vues analytiques de la couche Gold

Les 10 vues suivantes sont définies dans `scripts/gold/views_gold.sql` et interrogées en lecture seule par `dataviz/data_loader.py`.

### 1. `gold.v_kpi_vigilance`

Evalue la fiabilite de la vigilance estivale (`est_ete = TRUE`) sur deux axes : les feux majeurs (`surface_brulee_ha > 5.0`) survenus sous niveau faible (`niveau_danger_mdf < 3`), et le taux de fausses alertes les jours en vigilance haute (`niveau_danger_mdf >= 3`) sans feu superieur a `1.0` ha.

- Sources : `gold.fait_feux`, `gold.dim_calendrier`, `gold.dim_meteo`.
- Colonnes exposees : `total_feux_estivaux`, `feux_majeurs_sup_5ha`, `feux_non_anticipes`, `taux_feux_non_anticipes_pct`, `evaluation_kpi1` (`CONFORME (<= 15%)` ou `ALERTE SEUIL DEPASSE (> 15%)`), `jours_alerte_vigilance_haute`, `jours_sans_feu_majeur`, `taux_fausses_alertes_pct`, `evaluation_garde_fou` (`ACCEPTABLE (<= 35%)` ou `SUR-MOBILISATION CRITIQUE (> 35%)`).

### 2. `gold.v_kpi_massifs`

Mesure l'exposition territoriale par massif forestier (`zone_massif`) et statut d'interface foret-habitat (`statut_wui`), triee par surface brulee decroissante.

- Sources : `gold.dim_communes` (`LEFT JOIN` `gold.fait_feux`).
- Colonnes exposees : `zone_massif`, `statut_wui`, `nb_communes`, `total_feux`, `surface_brulee_totale_ha`, `surface_moyenne_par_feu_ha`, `taux_pin_moyen_pct`, `part_surface_pct`.

### 3. `gold.v_kpi_horaires`

Regroupe les incendies en 4 tranches horaires d'été (`16h - 20h (Pic thermique)`, `12h - 16h (Midi / Garde)`, `21h - 00h (Soirée)`, `01h - 11h (Nuit / Matin)`) avec les moyennes météorologiques associées (le stockage brut/Silver reste en ISO 8601 UTC).

- Sources : `gold.fait_feux`, `gold.dim_meteo`.
- Colonnes exposees : `tranche_horaire`, `nb_feux`, `part_feux_pct`, `surface_totale_ha`, `part_surface_pct`, `temp_max_moyenne_c`, `humidite_min_moyenne_pct`, `vent_max_moyen_kmh`.

### 4. `gold.v_kpi_communes_ranking`

Classe les communes sinistrees sans trou de rang via `DENSE_RANK() OVER (ORDER BY surface_totale_ha DESC)` et calcule leur part dans la surface brulee departementale.

- Sources : `gold.dim_communes`, `gold.fait_feux`.
- Colonnes exposees : `rang`, `code_insee`, `nom_commune`, `zone_massif`, `statut_wui`, `total_feux`, `surface_totale_ha`, `surface_moyenne_ha`, `plus_grand_feu_ha`, `part_surface_departementale_pct`.

### 5. `gold.v_kpi_bilan_annuel`

Fournit la trajectoire pluriannuelle des feux et surfaces brulees par annee civile (`ORDER BY d.annee ASC`).

- Sources : `gold.dim_calendrier`, `gold.fait_feux`.
- Colonnes exposees : `annee`, `nb_feux`, `nb_communes_touchees`, `surface_totale_brulee_ha`, `surface_foret_perdue_ha`, `surface_moyenne_ha`, `plus_grand_feu_ha`.

### 6. `gold.v_kpi_dynamique_mensuelle`

Ventile la campagne estivale (`est_ete = TRUE`) par mois (`Juin`, `Juillet`, `Aout`, `Septembre`) avec la part relative de chaque mois dans la surface estivale totale.

- Sources : `gold.dim_calendrier`, `gold.fait_feux`.
- Colonnes exposees : `mois`, `mois_fr`, `nb_feux`, `surface_totale_brulee_ha`, `surface_foret_perdue_ha`, `surface_moyenne_ha`, `plus_grand_feu_ha`, `part_surface_estivale_pct`.

### 7. `gold.v_validation_copernicus_mdf`

Compare jour par jour sur la période estivale commune `2024-2025` (`240` jours) l'indice Copernicus ERA5 FWI, les niveaux Météo des forêts (`niveau_danger_j1`), la moyenne des 31 stations Météo-France de Gironde et les feux réels BDIFF (`DEC-013`).

- Lignage : `bronze.raw_copernicus_fwi` -> `silver.copernicus_fwi_jour`, `silver.vigilance_clean`, `gold.dim_meteo`, `gold.fait_feux`.
- Colonnes exposées : `date_jour`, `annee`, `niveau_mdf`, `libelle_mdf`, `copernicus_fwi`, `classe_danger_effis`, `libelle_danger_effis`, `copernicus_tmax_c`, `copernicus_rhmin_pct`, `copernicus_vent_max_kmh`, `copernicus_pluie_mm`, `station_tmax_c`, `station_rhmin_pct`, `station_vent_max_kmh`, `nb_feux`, `nb_feux_sup_1ha`, `nb_feux_sup_5ha`, `surface_totale_ha`.

### 8. `gold.v_kpi_vigilance_10y`

Calcule sur 10 étés complets (`2016-2025`, `1 003` feux estivaux, `39` feux `> 5 ha`) le bruit inter-annuel, les feux majeurs non anticipés sous FWI High+ (`classe_danger_effis >= 4`) et les fausses alertes annuelles.

- Lignage : `silver.copernicus_fwi_jour`, `gold.dim_calendrier`, `gold.fait_feux`.
- Colonnes exposées : `annee`, `total_feux_estivaux`, `feux_majeurs_sup_5ha`, `feux_sup_5ha_non_anticipes`, `taux_non_anticipes_pct`, `jours_fwi_high_plus`, `jours_fausses_alertes`, `taux_fausses_alertes_pct`, `surface_estivale_ha`.

### 9. `gold.v_kpi_semaine_weekend`

Compare la fréquence quotidienne des feux et la répartition des surfaces brûlées entre la semaine (`Lun-Ven`) et le week-end (`Sam-Dim`) sur 10 ans (`2016-2025`, `1 380` feux de forêt).

- Lignage : `gold.fait_feux`, `gold.dim_calendrier`.
- Colonnes exposées : `periode_semaine`, `est_weekend`, `nb_jours_periode`, `nb_feux`, `part_feux_pct`, `feux_par_jour`, `nb_feux_sup_5ha`, `surface_totale_ha`, `part_surface_pct`, `surface_mediane_ha`.

### 10. `gold.v_kpi_fwi_simulation`

Expose les `1 220` jours d'été (`2016-2025`, juin à septembre) avec l'indice Copernicus ERA5 FWI et le décompte quotidien des feux (`nb_feux`, `nb_feux_sup_5ha`) pour alimenter le curseur décisionnel du seuil FWI dans l'onglet ROI de Streamlit.

- Lignage : `silver.copernicus_fwi_jour`, `gold.dim_calendrier`, `gold.fait_feux`.
- Colonnes exposées : `date_jour`, `annee`, `fwi`, `nb_feux`, `nb_feux_sup_5ha`.
