# Conventions de nommage DuckDB et projet SDIS 33

Ce document fixe le standard de nommage applique dans l'entrepot `feux_foret_nouvelle_aquitaine.duckdb`, les scripts SQL du dossier `scripts/` et la gouvernance Git du projet.

## Schemas de l'architecture Medallion

Trois schemas sont initialises dans `scripts/init_database.sql` :

- `bronze` : donnees brutes chargees a l'identique des fichiers sources.
- `silver` : donnees nettoyees, typees et normalisees en UTC.
- `gold` : modele dimensionnel en etoile et vues analytiques pre-calculees pour Streamlit.

## Nommage des tables et vues par couche

| Couche | Regle de nommage | Objets actifs dans l'entrepot |
| :--- | :--- | :--- |
| Bronze | `bronze.raw_<source>` | `bronze.raw_bdiff`, `bronze.raw_meteo_forets`, `bronze.raw_meteo_stations`, `bronze.raw_bdforet` |
| Silver | `silver.<domaine>_clean` | `silver.incendies_clean`, `silver.meteo_stations_clean`, `silver.vigilance_clean`, `silver.foret_essences_clean` |
| Gold (faits) | `gold.fait_<domaine>` | `gold.fait_feux` |
| Gold (dimensions) | `gold.dim_<entite>` | `gold.dim_calendrier`, `gold.dim_communes`, `gold.dim_meteo` |
| Gold (vues KPI) | `gold.v_kpi_<sujet>` | `gold.v_kpi_vigilance`, `gold.v_kpi_massifs`, `gold.v_kpi_horaires`, `gold.v_kpi_communes_ranking`, `gold.v_kpi_bilan_annuel`, `gold.v_kpi_dynamique_mensuelle` |

## Regles de nommage des colonnes et types

### Couche Bronze

Les colonnes conservent exactement les en-tetes des sources officielles (`"Code INSEE"`, `"Surface parcourue (m2)"`, `NUM_POSTE`, `AAAAMMJJHH`, `CODE_TFV`) et restent typees en `VARCHAR` pour eviter toute perte silencieuse a l'ingestion.

### Couches Silver et Gold

Toutes les colonnes utilisent le format `snake_case` en minuscules sans accents ni espaces. Les unites et natures de colonnes suivent des prefixes et suffixes explicites :

| Motif | Usage | Exemples actifs |
| :--- | :--- | :--- |
| `id_*` / `*_id` | Identifiant technique ou de station | `id_incendie`, `station_id` |
| `code_*` | Code administratif stocke en `VARCHAR` (jamais en `INTEGER` ni `DOUBLE`) | `code_insee` (`VARCHAR(5)`), `code_departement` (`VARCHAR(2)`) |
| `date_*` / `timestamp_utc` | Dates `DATE` et horodatages `TIMESTAMPTZ` en UTC | `date_jour`, `date_alerte_utc`, `timestamp_utc` |
| `est_*` | Indicateur booleen (`BOOLEAN`) | `est_ete`, `est_weekend`, `est_pin_maritime` |
| `nb_*` / `total_*` | Compteur entier | `nb_feux`, `nb_communes`, `total_feux_estivaux` |
| `*_ha` / `*_m2` | Surface en hectares ou metres carres (`DOUBLE`) | `surface_brulee_ha`, `surface_brulee_m2`, `surface_foret_ha` |
| `*_pct` | Pourcentage sur base 100 (`DOUBLE`) | `humidite_min_pct`, `taux_pin_pct`, `part_surface_pct` |
| `*_c` | Temperature en degres Celsius (`DOUBLE`) | `temperature_c`, `temperature_max_c`, `temperature_moy_c` |
| `*_kmh` / `*_ms` | Vitesse de vent en km/h ou m/s (`DOUBLE`) | `vitesse_vent_max_kmh`, `rafale_max_kmh`, `vitesse_vent_ms` |
| `niveau_*` / `libelle_*` | Echelle numerique et libelle lisible associe | `niveau_danger_mdf`, `libelle_danger_mdf`, `libelle_mois` |

## Organisation des scripts SQL

Les scripts SQL sont ranges par couche dans `scripts/` selon trois roles fixes :

- `ddl_<couche>.sql` : definition des schemas et structures de tables (`ddl_bronze.sql`, `ddl_silver.sql`, `ddl_gold.sql`).
- `load_<couche>.sql` : chargement et transformation idempotente (`load_bronze.sql`, `load_silver.sql`, `load_gold.sql`).
- `views_<couche>.sql` : creation des vues analytiques (`views_gold.sql`).
- `init_database.sql` : creation initiale des schemas `bronze`, `silver` et `gold`.

## Gouvernance Git et commits

- Branches : `feature/<scope>` creees depuis `dev`, fusionnees dans `dev` apres revue collegiale, puis publiees vers `main` lors des jalons de release.
- Commits : format Conventional Commits en anglais `<type>(<scope>): <description> (#<ticket>)` avec `feat`, `fix`, `docs`, `refactor`, `test`, `chore` ou `data`.
- Exclusions Git : les fichiers bruts (`data/raw/`), la base generee (`feux_foret_nouvelle_aquitaine.duckdb`) et l'environnement virtuel (`.venv/`) restent hors suivi Git via `.gitignore`.
