# Architecture et ergonomie du dashboard décisionnel SDIS 33 (Streamlit et DuckDB)

## 1. Contexte opérationnel et finalité

Le tableau de bord décisionnel SDIS 33 assiste les officiers CODIS et chefs de centre (comme le capitaine Jean-Jacques à Belin-Béliet) dans leurs arbitrages quotidiens et annuels. Il exploite 10 années d'historique BDIFF (`2016-2025`, `1 380` feux de forêt en Gironde), la réanalyse **Copernicus ERA5 FWI** (`3 653` jours), les 31 stations Météo-France, Météo des forêts (`2024-2025`) et IGN BD Forêt V2.

L'application repose sur **Streamlit**, **Altair** et **DuckDB** en lecture seule sur les 10 vues analytiques Gold (`< 100 ms`).

---

## 2. Les 5 onglets décisionnels du dashboard

### Onglet 1 : Alerte et vigilance (`dataviz/tabs/tab_alerting.py`)
* Suivi temps réel du KPI 1 (`gold.v_kpi_vigilance`) et du garde-fou anti-sur-mobilisation sur `2024-2025`.
* Validation croisée **Copernicus ERA5 FWI contre Météo des forêts** (`gold.v_validation_copernicus_mdf` : `r = 0,995` sur `Tmax`, `r = 0,720` sur le danger).
* Courbe des 10 étés (`gold.v_kpi_vigilance_10y`, `2016-2025`, seuil calibré `FWI >= 30,0` ramenant les feux majeurs ratés à `12,8 %`, `DEC-013`).

### Onglet 2 : Vulnérabilité spatiale (`dataviz/tabs/tab_massifs.py`)
* Ciblage par massif forestier (Landes de Gascogne, Médoc, Haute-Gironde, Entre-deux-Mers) et statut d'interface forêt-habitat (WUI) via les filtres de la barre latérale (`gold.v_kpi_massifs`, `gold.v_kpi_communes_ranking`).

### Onglet 3 : Pic horaire et semaine (`dataviz/tabs/tab_horaires.py`)
* Concentration horaire (`gold.v_kpi_horaires`, pic `16h-20h` = `75,5 %` des surfaces) justifiant le décalage des vacations vers `12h-20h` (`98,8 %` des surfaces couvertes).
* Comparaison **Semaine contre Week-end (`gold.v_kpi_semaine_weekend`, `2016-2025`)** repliée en menu déroulant : fréquence quotidienne identique (`0,380` feu/jour en semaine contre `0,373` le week-end) et `97,32 %` des surfaces brûlées démarrées en semaine (`Lun-Ven`).

### Onglet 4 : Trajectoire 10 ans (`dataviz/tabs/tab_bilan.py`)
* Évolution annuelle `2016-2025` (`gold.v_kpi_bilan_annuel`) avec mise en évidence de la crise de 2022 (`28 728 ha`), surface annuelle médiane robuste et bruit inter-annuel (`écart-type`).
* Dynamique estivale mensuelle (`gold.v_kpi_dynamique_mensuelle`) et tableau détaillé des 10 étés Copernicus FWI.

### Onglet 5 : ROI et décision 2027 (`dataviz/tabs/tab_roi.py`)
* Encadré récapitulatif vert repliable, curseur décisionnel sur le **seuil FWI (`20` à `45`)** connecté à `gold.v_kpi_fwi_simulation`, graphique **Avant vs Après** + détail année par année (`2016-2025`, `-69%` à `-86%`), échéancier cumulé sur 3 ans (`2027-2029`) avec payback année 2 (`+123,0 %` en central), seuil critique (`17,93` journées-camions/an) et liste complète des coûts/bénéfices financiers et non financiers.

---

## 3. Lancement local

```bash
python -m src.main --skip-download
streamlit run dataviz/app.py
```
