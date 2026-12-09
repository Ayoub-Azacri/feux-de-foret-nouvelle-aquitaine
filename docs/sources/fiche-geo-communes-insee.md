# Fiche d'identité de source : Référentiel géographique des communes de Gironde (`geo.api.gouv.fr`)

* Auteur de la fiche : Youssef EL HAJJI (`@Youssefelhajji49`)
* Rôle : Responsable qualité et conformité
* Date d'exploration : 9 décembre 2026
* URL de la source : https://geo.api.gouv.fr/departements/33/communes?fields=code,nom,centre,surface,population&format=json

| Rubrique | Valeur constatée |
| :--- | :--- |
| **Propriétaire et système** | État français (DINUM / IGN / INSEE, API Découpage Administratif officielle `geo.api.gouv.fr`). |
| **Mode d'accès et format** | Requête HTTPS JSON sans clé API automatisée dans `src/ingestion/download_sources.py --source geo_communes`, exportée en CSV (`data/raw/communes_gironde_33_geo.csv`). |
| **Grain (une ligne = ?)** | Une ligne représente une commune officielle de Gironde (`33`) avec son `code_insee` et les coordonnées GPS WGS84 (`latitude`, `longitude`) de son centroïde officiel. |
| **Emprise géographique** | Département de la Gironde (`num_dep = '33'`), `534` communes officielles. |
| **Volumétrie** | `534` lignes (plus 1 ligne d'en-tête), `7` colonnes, ~32 Ko en CSV brut. |
| **Colonnes retenues** | `code_insee`, `nom_commune`, `num_dep`, `latitude`, `longitude`, `surface_commune_ha`, `population`. |
| **Clé de jointure** | Pont officiel entre `code_insee` (BDIFF / `gold.dim_communes`) et `(latitude, longitude)` (31 stations Météo-France et point Copernicus ERA5 `44.74, -0.68`). |
| **Données personnelles** | Non. Aucune donnée nominative (100 % conforme RGPD). |
| **Licence** | Licence Ouverte / Open Licence 2.0 (Etalab). |

## Rôle dans le pipeline (`DEC-014`)

* Résout proprement la différence de grain géographique entre la BDIFF (`code_insee` sans GPS) et les sources météo/Copernicus (`latitude / longitude` sans `code_insee`).
* Permet de rattacher chaque incendie dans `gold.fait_feux` à sa **station Météo-France géographiquement la plus proche** (`30` stations distinctes reliées au lieu d'un repli par défaut sur Bordeaux-Mérignac), de calculer la distance réelle (`distance_copernicus_km`) au point Copernicus, et d'afficher la carte GPS des communes sinistrées dans l'Onglet 2 de Streamlit.
* Validé par le test qualité bloquant **`R6`** (`tests/test_quality_gates.py`, `534` communes dans la boîte englobante de la Gironde, `0` coordonnée nulle).

## Point de référence GPS et biais spatial documenté

* **Définition exacte du point :** les coordonnées `latitude` et `longitude` fournies par le champ `centre` de `geo.api.gouv.fr` correspondent au **centroïde géométrique du polygone communal** (et non à la mairie ni au point exact d'allumage du feu).
* **Biais assumé :** sur les grandes communes forestières des Landes de Gascogne (ex. La Teste-de-Buch, Landiras, Hostens), un départ de feu peut se situer à plusieurs kilomètres du centroïde communal. Ce choix reste cohérent avec l'échelle météorologique du projet (maille ERA5 de ~25 km et réseau de 31 stations Météo-France en Gironde), et toute analyse parcellaire fine nécessiterait des coordonnées exactes de départ de feu issues du CTA-CODIS.
