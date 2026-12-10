# Préparation opérationnelle face au risque feux de forêt en Gironde (SDIS 33 · Saison 2027)

Système d'aide à la décision et entrepôt analytique (DuckDB + Medallion + Streamlit) conçu pour la Direction départementale du **SDIS 33** afin de calibrer le seuil d'alerte estival (`FWI >= 30`), réduire les fausses alertes qui épuisent les volontaires, et recaler les gardes sur le pic thermique `16h-20h`.

* **Établissement :** HETIC, Promotion Master MD5 (2026-2027)
* **Modules :** UE01.A Modélisation et pipelines de données · UE01.B Définition des KPI et DataViz décisionnelle
* **Enseignante :** Marine PROST
* **Certification :** Titre RNCP 36209 Niveau 7, Expert en transformation digitale et technologique (Compétence CC2.1)
* **Release actuelle :** `v1.8` (`main`, 16/16 contrôles qualité Pytest verts, 10 vues Gold, 5 onglets Streamlit)

---

## 1. Démarrage rapide : comment exécuter le projet

### Prérequis
* Python `3.11+` (`python3`, `venv`, `pip`)
* Connexion Internet au premier lancement pour télécharger les 6 sources ouvertes officielles (aucune clé API requise)

### Étape 1 : Cloner et installer les dépendances
```bash
git clone https://github.com/Ayoub-Azacri/feux-de-foret-nouvelle-aquitaine.git
cd feux-de-foret-nouvelle-aquitaine

python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows PowerShell

pip install -r requirements.txt
```

### Étape 2 : Lancer le pipeline complet (Ingestion -> Bronze -> Silver -> Gold -> Tests)
```bash
python -m src.main
```
*(Attention : ne pas ajouter `.py` après `src.main` avec l'option `-m`.)*

Si vous avez déjà exécuté une ancienne version du projet et que votre dossier local `data/raw/` contient d'anciens fichiers (par exemple un BDIFF sans l'année 2025), forcez le re-téléchargement propre :
```bash
python -m src.main --force
```

Ce script exécute automatiquement en une seule commande :
1. Le téléchargement des 6 sources ouvertes dans `data/raw/` (`BDIFF 2016-2025`, `Météo des forêts`, `31 stations Météo-France`, `BD Forêt V2`, `Copernicus ERA5 FWI`, `geo.api.gouv.fr`).
2. La construction de l'entrepôt DuckDB `feux_foret_nouvelle_aquitaine.duckdb` (`Bronze` -> `Silver` -> `Gold`, 4 tables en étoile + 10 vues analytiques).
3. L'exécution des **16 tests bloquants Pytest** (`tests/test_quality_gates.py`, dont les gates `R1` à `R6` et `G1` à `G3`).
4. L'affichage console des KPI clés du SDIS 33.

### Étape 3 : Lancer le tableau de bord Streamlit (5 onglets)
```bash
streamlit run dataviz/app.py
```
Ouvrez ensuite `http://localhost:8501` dans votre navigateur.

### Commandes utiles complémentaires
* **Relancer uniquement les contrôles qualité Pytest :**
  ```bash
  pytest -v tests/test_quality_gates.py
  ```
* **Explorer l'entrepôt DuckDB en interface web en parallèle de Streamlit (sans verrouiller la base) :**
  ```bash
  duckdb -readonly -ui feux_foret_nouvelle_aquitaine.duckdb
  ```
* **Recalculer les scénarios ROI (Prudent / Central / Optimiste) en CLI :**
  ```bash
  python -m src.analytics.compute_roi_scenarios
  ```

---

## 2. Résultats clés (Release `v1.8`)

* **Historique consolidé sur 10 ans (`2016-2025`) :** `1 380` feux de forêt en Gironde (`31 793,3 ha` brûlés, dont `28 728 ha` en 2022 ; médiane annuelle `274,4 ha`), croisés avec `3 653` jours Copernicus ERA5 FWI (`0,51 °C` d'écart moyen face aux 31 stations de Gironde) et `534` communes géolocalisées (`geo.api.gouv.fr`).
* **Comparatif Avant vs Après (recommandation Rang 1) :**
  * Sur `2024-2025` (240 jours d'été communs), Météo des forêts Orange seule n'anticipe que `1/4` gros feu (`> 5 ha`, `5,8 ha` couverts). Le seuil calibré **`FWI >= 30`** anticipe **`4/4` gros feux (`100 %`, `74,5 ha` couverts)**.
  * Sur 10 étés (`2016-2025`, `39` feux `> 5 ha`), **`FWI >= 30`** ramène les gros feux non anticipés à **`12,8 %` (`5/39 <= 15 %`)** tout en réduisant les jours de fausses alertes de **`31,4` à `8,9` jours/été (`-72 %`)**.
  * Le décalage des gardes postées sur **`12h-20h` (7j/7)** couvre **`98,8 %`** des surfaces brûlées (dont **`75,5 %`** sur le pic thermique `16h-20h`).
* **Rentabilité prévisionnelle (scénario Central, 2027-2029) :** `16 500 EUR` de coût total sur 3 ans pour `36 800 EUR` de coûts évités (`40` journées-camions/an à `368 EUR/j`), soit **`+20 300 EUR` nets (`ROI +123,0 %`)**, remboursé dès l'**Année 2 (2028)**, rentable dès `17,93` journées-camions évitées/an.

---

## 3. Cartographie des livrables

### Dossier d'évaluation KPI (`kpi/`)
| Document | Contenu |
| :--- | :--- |
| [kpi/01_diagnostic_objectifs.md](kpi/01_diagnostic_objectifs.md) | Diagnostic territorial 4 niveaux, 3 objectifs SMART chiffrés et matrice d'utilité. |
| [kpi/02_fiches_indicateurs.md](kpi/02_fiches_indicateurs.md) | Fiches RACER des KPI, garde-fous anti-Goodhart et bruit inter-annuel 10 ans. |
| [kpi/03_attribution.md](kpi/03_attribution.md) | Plan d'attribution causale ex-ante avant la saison 2027. |
| [kpi/04_classement_et_roi.md](kpi/04_classement_et_roi.md) | Classement Impact x Coût, reports assumés (Phase 2) et dossier ROI 3 scénarios. |
| [kpi/05_decisions_et_glossaire.md](kpi/05_decisions_et_glossaire.md) | Glossaire KPI et pointeur vers le journal maître des décisions. |

### Architecture, gouvernance et sources (`docs/`)
| Document | Contenu |
| :--- | :--- |
| [docs/specification.md](docs/specification.md) | Spécification complète d'architecture (14 sections, jalon `spec-v1`). |
| [docs/architecture.md](docs/architecture.md) | Schéma Mermaid des couches Medallion et choix DuckDB / Streamlit. |
| [docs/data_catalog.md](docs/data_catalog.md) | Catalogue complet des 4 tables Gold, tables Silver clés et 10 vues analytiques. |
| [docs/journal-des-decisions.md](docs/journal-des-decisions.md) | Journal maître des décisions `DEC-001` à `DEC-014` (biais et arbitrages assumés). |
| [docs/glossaire.md](docs/glossaire.md) | Glossaire métier officiel (BDIFF, DFCI, FWI/IFM, WUI, Météo des forêts). |
| [docs/Dashboard_Streamlit_SDIS33.md](docs/Dashboard_Streamlit_SDIS33.md) | Guide fonctionnel des 5 onglets du tableau de bord Streamlit. |
| [docs/sources/](docs/sources/) | Fiches d'identité des 6 sources (`BDIFF`, `Météo des forêts`, `Stations météo`, `BD Forêt V2`, `Copernicus ERA5 FWI`, `geo.api.gouv.fr`) et matrice de confrontation. |

---

## 4. Composition de l'équipe et responsabilités par couche

| Membre | Rôle officiel | Périmètre technique | GitHub |
| :--- | :--- | :--- | :--- |
| **Ayoub AZACRI** | Chef de projet | Cadrage, gouvernance (`DEC-001..014`), diagnostic & ROI (`kpi/01`, `kpi/04`), Streamlit (`dataviz/`), coordination Git | [@Ayoub-Azacri](https://github.com/Ayoub-Azacri) |
| **Omar HAKIK** | Responsable sources & Bronze | Ingestion automatisée (`src/ingestion/`), couche **Bronze** (`scripts/bronze/`), glossaire et fiches sources initiales | [@OmarHAKIK](https://github.com/OmarHAKIK) |
| **Youssef EL HAJJI** | Responsable qualité & Silver | Couche **Silver** (`scripts/silver/`), 16 Quality Gates (`tests/test_quality_gates.py`), fiches indicateurs (`kpi/02`) et catalogue (`docs/data_catalog.md`) | [@Youssefelhajji49](https://github.com/Youssefelhajji49) |
| **Youssef DEKHAIL** | Responsable pipeline & Gold | Modèle en étoile et vues **Gold** (`scripts/gold/`), moteur ROI (`src/analytics/compute_roi_scenarios.py`), architecture | [@Narodk1](https://github.com/Narodk1) |

---

## 5. Architecture technique (Medallion sous DuckDB)

```text
Sources ouvertes (6) ────► Bronze (brut immuable) ────► Silver (nettoyé + Pytest R1-R6)
(BDIFF, MDF, Stations,     (data/raw/ + tables          (UTC, dédoublonnage, FWI 10 ans,
 IGN, Copernicus, GeoAPI)   bronze.raw_*)                pont spatial 534 communes)
                                                                  │
                                                                  ▼
Dashboard Streamlit (5 onglets) ◄─── Gold Vues (10 vues KPI) ◄─── Gold Étoile (fait_feux + 3 dims)
(Alerte, Carte GPS, Horaires,        (v_kpi_*, v_validation_*,    (jointure station la plus proche,
 Trajectoire 10 ans, Simulateur FWI)  v_kpi_fwi_simulation)        30 stations reliées)
```

---

## 6. Sources ouvertes, licences et cadre d'usage

* **BDIFF (2016-2025) :** IGN / Ministère de l'Agriculture, Licence Ouverte v2.0 (Etalab).
* **Météo des forêts (2024-2026) :** Météo-France, Licence Ouverte v2.0 (Etalab).
* **Stations météo horaires de Gironde (31 stations) :** Météo-France (`meteo.data.gouv.fr`), données publiques.
* **BD Forêt V2 :** IGN, Licence Ouverte v2.0 (Etalab).
* **Copernicus ERA5 (calcul FWI Van Wagner 1987) :** ECMWF / Open-Meteo Archive (`models=era5`), Licence CC BY 4.0.
* **Référentiel communes de Gironde (`geo.api.gouv.fr`) :** DINUM / IGN / INSEE, Licence Ouverte v2.0 (Etalab).

Projet académique non commercial réalisé dans le cadre du Titre RNCP 36209 Niveau 7 (HETIC Master MD5). Les tables et indicateurs produits sont des données dérivées ; les droits des données sources restent réservés à leurs producteurs officiels. Pour le détail technique d'ingestion, voir [data/README.md](data/README.md).
