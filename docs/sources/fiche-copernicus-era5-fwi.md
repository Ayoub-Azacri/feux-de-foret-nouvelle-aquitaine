# Fiche d'identité de source : Copernicus ERA5 Reanalysis et Canadian FWI (Gironde, 2016-2025)

* Auteur de la fiche : Youssef EL HAJJI (`@Youssefelhajji49`)
* Rôle : Responsable qualité et conformité
* Date d'exploration : 8 décembre 2026
* URL de la source : https://archive-api.open-meteo.com/v1/archive (`models=era5`, données issues de la réanalyse européenne ECMWF / Copernicus C3S ERA5)

| Rubrique | Valeur constatée |
| :--- | :--- |
| **Propriétaire et système** | Copernicus Climate Change Service (C3S / ECMWF ERA5), exposé via Open-Meteo Historical Archive API sans clé API, couplé au calcul standardisé du Canadian Fire Weather Index (Van Wagner 1987 / classes EFFIS). |
| **Mode d'accès et format** | Requête HTTPS JSON automatisée dans `src/ingestion/download_sources.py --source copernicus_era5`, exportée en CSV plat (`data/raw/copernicus_era5_fwi_33_2016_2025.csv`). |
| **Grain (une ligne = ?)** | Une ligne représente une journée météorologique complète et son indice de danger incendie (`fwi`, `classe_danger_effis`) pour le centroïde forestier de la Gironde (`44.74, -0.68`, département `33`). |
| **Emprise géographique** | Département de la Gironde (`num_dep = 33`), point forestier représentatif du Massif des Landes de Gascogne (secteur Cestas / Sud-Gironde). |
| **Période réellement couverte** | Du `2016-01-01` au `2025-12-31` sans aucun trou (10 années civiles complètes, soit `3 653` jours consécutifs). |
| **Fréquence de mise à jour** | Quotidienne avec latence de consolidation ERA5 (~5 jours) ; extraction reproductible à la demande en ~1 seconde. |
| **Volumétrie** | `3 653` lignes (plus 1 ligne d'en-tête), `16` colonnes, ~310 Ko en CSV brut. |
| **Colonnes retenues** | `date_jour`, `num_dep`, `latitude`, `longitude`, `temperature_max_c`, `humidite_min_pct`, `vent_max_kmh`, `pluie_mm`, `ffmc`, `dmc`, `dc`, `isi`, `bui`, `fwi`, `classe_danger_effis` (1 à 6), `libelle_danger_effis` (`Very Low` à `Extreme`). |
| **Clés disponibles** | Clé temporelle `date_jour` (`DATE` ISO 8601, clé primaire dans `silver.copernicus_fwi_jour`) et clé départementale `num_dep = '33'`. |
| **Données personnelles** | Non. Aucune donnée personnelle (100 % conforme RGPD). |
| **Licence** | Copernicus C3S ERA5 License + CC BY 4.0 (Open-Meteo) : réutilisation ouverte avec mention de paternité. |
| **Questions de l'analyse couvertes** | Questions Q2 et Q4 sur série longue 10 ans (`2016-2025`), validation croisée avec Météo des forêts (`2024-2025`), estimation du bruit inter-annuel et calibrage statistique des seuils (`DEC-013`). |

## Validation croisée (`2024-2025`) et analyse critique

* **Validation météo contre les 31 stations Météo-France de Gironde (`240` jours d'été communs) :**
  * Température maximale : corrélation `r = 0,995`, erreur moyenne absolue `MAE = 0,51 °C`.
  * Humidité minimale : corrélation `r = 0,966`, `MAE = 3,38 pts`.
  * Vent maximal : corrélation `r = 0,874`, `MAE = 3,80 km/h`.
* **Validation danger feu contre Météo des forêts (`2024-2025`) :**
  * Corrélation `r = 0,720` entre `niveau_danger_j1` et `fwi` (FWI médian : `11,22` en Vert, `39,53` en Jaune, `46,31` en Orange).
  * Sur les `4` feux de forêt `> 5 ha` inclus dans le périmètre commun de validation croisée `2024-2025` (`240` jours d'été communs, contre `5` feux `> 5 ha` et `72,73 %` de fausses alertes Jaune sur l'ensemble des jours estivaux de `gold.v_kpi_vigilance`), `FWI >= 38,0` (Very High+) anticipe `4/4` feux (`0 %` ratés) en `34` jours d'alerte (`61,8 %` fausses alertes), contre `55` jours (`76,4 %` fausses alertes) pour Météo des forêts Jaune.
* **Limites documentées :**
  1. Point spatial unique (`44.74, -0.68`) représentant le cœur forestier girondin : ne remplace pas les 31 stations terrestres pour détecter une rafale micro-locale sur le Médoc ou le littoral.
  2. Le FWI est calculé à partir des agrégats journaliers ERA5 (`Tmax`, `RHmin`, `WindMax`, `Rain`) plutôt qu'à partir du relevé fixe de 12h00 UTC, ce qui explique des valeurs de FWI légèrement plus hautes en pic de chaleur (d'où la calibration explicite sur `2024-2025` et `2016-2025`).
* **Verdict d'exploitabilité :**
  **Exploitable et retenu comme source officielle 10 ans (`DEC-013`).** Complète parfaitement la Météo des forêts (limitée à `2024-2025`) avec `100 %` de complétude (`3 653/3 653` jours) et `0` anomalie aux tests qualité `R5` et `G3`.
