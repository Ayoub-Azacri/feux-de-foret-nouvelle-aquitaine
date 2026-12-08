# Classement des objectifs et dossier de ROI previsionnel (SDIS 33)

* Commanditaire : Direction departementale du SDIS 33 (Gironde, Nouvelle-Aquitaine)
* Cadre : HETIC Master MD5, Module UE01.B Definition des KPI (Marine Prost)
* Auteur : Ayoub AZACRI (`@Ayoub-Azacri`, Chef de projet)
* Relecteurs : `@Narodk1`, `@Youssefelhajji49`, `@OmarHAKIK`
* Ticket associe : Issue `#69` (branche `feature/kpi-prioritization-roi`)
* Calcul reproductible associe : `src/analytics/compute_roi_scenarios.py`

## 1. Hierarchisation des objectifs (Methode en 2 etapes)

Conformement a la methode de classement, on applique d'abord un filtre strict sur la disponibilite des donnees (dependances), puis on lit l'impact et le cout ensemble dans une matrice Impact x Cout sans jamais diviser l'impact par le cout.

### Etape 1 : Filtre des dependances et matrice Impact x Cout

| Rang | Objectif et Question | Donnees disponibles aujourd'hui | Impact attendu (avec reserve) | Cout (initial + recurrent) | Quadrant matrice | Decision |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| **1** | **Objectif SMART 1 (`Q2 / Q4`)** : Fiabiliser l'alerte precoce (`<= 15 %` feux `> 5 ha` rates, `<= 35 %` fausses alertes) et recalibrer les gardes sur le pic `14h-18h UTC` | **100 % disponibles** (`BDIFF`, `Meteo des forets`, `stations horaires` dans DuckDB) | **Fort** (reduction directe des fausses alertes et de l'usure SPV ; benefice en euros reste une **hypothese** avant deploiement 2027) | **Faible** (`6 000 EUR` initial + `3 500 EUR/an` recurrent et cache, outils open source) | **Quick Win** | **Retenu en priorite (dossier ROI ci-dessous)** |
| **2** | **Objectif SMART 3 (`Q6`)** : Garantir `>= 90 %` de disponibilite `< 3 min` sur `14h-18h UTC` | **Partielles** (besoin horaire prouve sur `v_kpi_horaires` : `59,0 %` des surfaces ; mais **mains courantes d'astreinte SDIS absentes**) | **Moyen a fort** (meilleure couverture de l'apres-midi, benefice au statut **hypothese**) | **Moyen** (negociation RH + conventions employeurs `L.723-11` + extraction SI RH) | **Big Bet (dependance interne)** | **Volet horaire couple au Rang 1 ; mesure `< 3 min` reportee au deploiement 2027** |
| **3** | **Objectif SMART 2 (`Q1 / Q5`)** : Attaque initiale `< 10 min` sur `85 %` des departs en zone pin maritime | **Insuffisantes** (`heure_premiere_intervention` **absent de BDIFF** ; BD Foret V2 datee de `2012-2015`) | **Fort** sur le terrain (attaque precoce avant `1 ha`), mais non mesurable directement aujourd'hui | **Eleve** (interfacage temps reel CTA-CODIS + mise a jour SIG forestiere) | **Big Bet (donnee manquante)** | **Reporte en phase 2 (2028+)** |

### Objectifs reportes : ce qu'on reporte, pourquoi, et ce que ca coute

1. **Report partiel de l'Objectif SMART 3 (`mesure disponibilite < 3 min`)** : les mains courantes internes d'astreinte ne sont pas publiques. **Cout du report :** impossibilite de verifier la disponibilite reelle en minutes avant l'ete 2027 ; on pilote en attendant sur le proxy public `gold.v_kpi_horaires` (`280/554 = 50,5 %` des departs, `59,0 %` des surfaces) et on deploie le recalage `12h-20h` des 2027. Decision tracee dans `kpi/05_decisions_et_glossaire.md` (`DEC-011`).
2. **Report en phase 2 de l'Objectif SMART 2 (`delai d'attaque < 10 min`)** : la BDIFF ne contient pas l'heure d'arrivee du premier camion (`heure_premiere_intervention`). **Cout du report :** on conserve le risque de delais eleves dans les secteurs isoles tant que le lien CTA-CODIS n'est pas ouvert ; on attenue ce risque des 2027 par le pre-positionnement sur les massifs prioritaires (`gold.v_kpi_massifs`) et le proxy `< 1 ha`. Decision tracee dans `kpi/05_decisions_et_glossaire.md` (`DEC-012`).

---

## 2. Dossier de ROI previsionnel : Objectif de rang 1 (`Q2 / Q4`)

Rappel methodologique : la recommandation n'est pas encore deployee. Ce dossier ne prouve pas un gain passe ; il explicite **ce qui doit etre vrai** pour que le dispositif vaille son cout sur un **horizon ecrit de 3 ans (`2027-2029`)**, avec le statut obligatoire (`source`, `estime`, `hypothese`) sur chaque chiffre.

### A. Les couts incrementaux (uniquement ce que le projet ajoute par rapport a ne rien faire)

Les salaires fixes des officiers et les camions CCF deja existants ne sont pas comptes dans le ROI (ils sont payes meme sans le projet). Seuls les couts ajoutes entrent dans le calcul (`cout total = initial + (recurrent + cache) x 3 ans`).

| Famille | Poste de cout | Montant (Central) | Regle de calcul | Statut |
| :--- | :--- | :---: | :--- | :---: |
| **Initial** (1 fois, avant juin 2027) | Deploiement DSI (hebergement interne DuckDB/Streamlit, securisation pipeline) | `4 000 EUR` | `8` jours-hommes x `500 EUR/j` (ordre de grandeur ingenieur data secteur public) | `estime` |
| **Initial** (1 fois, avant juin 2027) | Formation des officiers CODIS / chefs de CIS a la lecture 06h00 | `2 000 EUR` | `4` jours-hommes x `500 EUR/j` (supports + sessions pilotes) | `estime` |
| **Recurrent** (chaque annee) | Maintenance pipeline, tests Pytest et mise a jour annuelle BDIFF/MDF | `1 500 EUR/an` | `3` jours-hommes/an x `500 EUR/j` | `estime` |
| **Recurrent** (chaque annee) | **Cout de mesurer les indicateurs** et suivre le plan d'attribution (`03_attribution.md`) | `1 000 EUR/an` | `2` jours-hommes/an x `500 EUR/j` (audit annuel BDIFF + groupe temoin) | `estime` |
| **Cache** (chaque annee) | Temps de lecture matinale a 06h00 et conduite du changement terrain | `1 000 EUR/an` | `15 min/jour x 122 jours d'ete x ~30 EUR/h` (`~915 EUR/an`, arrondi a `1 000 EUR/an`) | `estime` |
| **Total couts sur 3 ans (`2027-2029`)** | `6 000 + (2 500 + 1 000) x 3` | **`16 500 EUR`** | Somme des couts initiaux, recurrents et caches sur 3 saisons | `estime` |

### B. Les benefices (3 familles) et plafond calcule sur DuckDB

Pour un SDIS (sans recette commerciale a encaisser), le benefice monetaire est un **cout evite**, complete par des benefices **non monetaires** jamais convertis artificiellement en euros.

#### Plafond empirique du benefice (calcule sur `feux_foret_nouvelle_aquitaine.duckdb`, `2024-2025` hors `2026`)
* Sur la periode commune `2024-2025`, le seuil Orange (`N = 3`) genere `2` jours de fausses alertes sur `5` (`1,0` jour/an), et le seuil Jaune (`N = 2`) genere `40` jours de fausses alertes sur `55` (`20,0` jours/an, `source` : `gold.v_kpi_vigilance` / `compute_kpi_baselines.py`).
* Cout d'un camion CCF en garde postee (4 SPV x 8 h) : **`280,64 EUR/jour`** au plancher legal sapeur (`8,77 EUR/h`, `source` : arrete ministeriel SPV) et **`368,00 EUR/jour`** en equipage mixte (`11,50 EUR/h`, `estime`, `DEC-006`).
* **Plafond annuel theorique** (si 100 % des `20` jours de fausses alertes Jaune etaient evites pour `10` camions) : `20 x 10 x 368 = 73 600 EUR/an` (`56 128 EUR/an` au plancher legal `8,77 EUR/h`). Ce plafond borne le calcul pour interdire toute promesse irrealiste.

| Famille | Benefice attendu | Valeur annuelle en regime de croisiere (Central) | Statut | Indicateur du jeu qui le mesurera |
| :--- | :--- | :---: | :---: | :--- |
| **Direct** | Gain de temps d'arbitrage a 06h00 et re-allocation des gardes sur `12h-20h` | Non monetise separement (absorbe dans le cout cache net) | `hypothese` | `gold.v_kpi_horaires` (`part_surface_pct` sur `14h-18h UTC`) |
| **Evite (monetisable)** | Journees-camions de sur-mobilisation evitees grace au calibrage vigilance + correcteur vent/humidite | **`14 720 EUR/an`** (`40` journees-camions/an, soit `4` jours x `10` camions = `20 %` du plafond Jaune, x `368 EUR/j`) | `hypothese` (volume) x `estime` (tarif) | `gold.v_kpi_vigilance` (`taux_fausses_alertes_pct` et `jours_sans_feu_majeur`) |
| **Evite (monetisable secondaire)** | Carburant et usure d'engins CCF evites sur sorties inutiles | Non chiffre dans le ROI central (marge de prudence, faute de bareme interne SDIS) | `hypothese` | Comptabilite flotte interne SDIS 33 (post-deploiement) |
| **Non monetaire** | Fatigue evitee pour les pompiers volontaires, maintien des accords employeurs (`L.723-11`), hectares de pin maritime proteges et securite des campings | Conserve en **unites physiques** (heures de garde preservees, hectares brules medians), **jamais converti en faux euros** | `hypothese` | `gold.v_kpi_vigilance` (`taux_feux_non_anticipes_pct`) et `gold.v_kpi_bilan_annuel` (surface mediane) |

### C. Echeancier sur 3 ans (`2027-2029`) et delai de retour (Scenario Central)

Hypothese de montee en charge realiste : en Annee 1 (`2027`, saison de rodage), seul **`50 %`** du benefice annuel est atteint (`7 360 EUR`, soit `20` journees-camions evitees), puis **`100 %`** (`14 720 EUR/an`) en Annees 2 et 3 (`2028` et `2029`).

| Annee | Couts initiaux | Couts recurrents + caches | Total couts | Benefices evites | Flux net annuel | Cumul net |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2027 (Annee 1 - rodage 50 %)** | `6 000 EUR` | `3 500 EUR` | `9 500 EUR` | `7 360 EUR` | `-2 140 EUR` | **`-2 140 EUR`** |
| **2028 (Annee 2 - 100 %)** | `0 EUR` | `3 500 EUR` | `3 500 EUR` | `14 720 EUR` | `+11 220 EUR` | **`+9 080 EUR`** |
| **2029 (Annee 3 - 100 %)** | `0 EUR` | `3 500 EUR` | `3 500 EUR` | `14 720 EUR` | `+11 220 EUR` | **`+20 300 EUR`** |
| **Total Horizon 3 ans** | **`6 000 EUR`** | **`10 500 EUR`** | **`16 500 EUR`** | **`36 800 EUR`** | **`+20 300 EUR`** | **`+20 300 EUR`** |

* **ROI Central a 3 ans :** `(36 800 - 16 500) / 16 500 = +123,0 %` (gain net `+20 300 EUR`).
* **Delai de retour (Payback) :** **Annee 2 (`2028`)** (le cumul net passe au-dessus de zero des le debut de la 2e saison estivale).

### D. Trois scenarios : Prudent, Central, Optimiste (Horizon 3 ans)

| Scenario | Parametres retenus | Total couts 3 ans | Total benefices 3 ans | ROI 3 ans | Delai de retour |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Prudent** (benefices bas, couts hauts) | `8 000 EUR` init, `4 500 EUR/an` opex, `20` j-camions/an au plancher legal `280,64 EUR/j` (`8,77 EUR/h`), rodage `50 %` An 1 | `21 500 EUR` | `14 032 EUR` | **`-34,7 %`** | **Non atteint (> 3 ans)** |
| **Central** (valeurs retenues) | `6 000 EUR` init, `3 500 EUR/an` opex, `40` j-camions/an a `368,00 EUR/j` (`11,50 EUR/h`), rodage `50 %` An 1 | `16 500 EUR` | `36 800 EUR` | **`+123,0 %`** | **Annee 2 (`2028`)** |
| **Optimiste** (benefices hauts, couts bas) | `4 500 EUR` init, `2 700 EUR/an` opex, `60` j-camions/an a `368,00 EUR/j`, rodage `75 %` An 1 | `12 600 EUR` | `60 720 EUR` | **`+381,9 %`** | **Annee 1 (`2027`)** |

### E. Sensibilite (1 parametre a la fois) et hypothese critique

En faisant varier **un seul parametre a la fois** autour du scenario Central pour trouver le point mort (`ROI = 0 %`, cumul net = `0 EUR` a 3 ans) :

| Parametre teste | Statut | Valeur Centrale | Seuil de bascule (`ROI = 0 %`) | Variation requise pour basculer |
| :--- | :---: | :---: | :---: | :---: |
| **Journees-camions evitees par an (regime croisiere)** | `hypothese` | `40` j-camions/an | **`17,93` j-camions/an** | **`-55,2 %`** |
| Cout journalier par camion (tarif horaire SPV) | `estime` (plancher legal `280,64 EUR`) | `368,00 EUR/j` | `165,00 EUR/j` *(impossible sous le plancher legal)* | `-55,2 %` |
| Couts recurrents + caches annuels | `estime` | `3 500 EUR/an` | `10 266,67 EUR/an` | `+193,3 %` |
| Cout initial de deploiement | `estime` | `6 000 EUR` | `26 300,00 EUR` | `+338,3 %` |

* **Hypothese critique identifiee par le calcul :** le **nombre de journees-camions de sur-mobilisation evitees par ete** (`truck_days_full`, statut `hypothese`). C'est le seul parametre realiste dont la baisse (`-55,2 %`, sous `18` journees-camions/an) fait basculer le projet en ROI negatif. Les couts devraient quasiment tripler (`+193 %`) ou quadrupler (`+338 %`) pour annuler la rentabilite.

### F. Phrase de synthese TL;DR pour le comite de direction

> **TL;DR :** A trois ans (`2027-2029`), le projet est rentable (rembourse des la 2e saison) si le dispositif evite au moins **`18` journees-camions de mobilisation inutile par ete** (soit moins de `2` journees d'alerte departementale de `10` camions), meme au plancher legal des indemnites SPV, tout en apportant des benefices non monetaires majeurs (fatigue volontaires et massif protege).

### G. Lien direct avec le plan d'attribution (`kpi/03_attribution.md`)

Ce qui devra etre observe en fin d'ete `2027` et `2028` pour **confirmer le ROI** :
1. Sur `gold.v_kpi_vigilance`, observer une baisse des fausses alertes (`jours_sans_feu_majeur`) permettant d'eviter au moins `18` journees-camions/an (cible centrale `40` j-camions/an), sans degrader le taux de feux majeurs `> 5 ha` non anticipes (objectif `<= 15 %`).
2. Verifier par la regle Difference-in-Differences de `kpi/03_attribution.md` (`Evolution Gironde 33 - Evolution Landes 40 / Dordogne 24 / Lot-et-Garonne 47`) que l'amelioration sur la sinistralite mediane et le taux d'anticipation depasse l'evolution climatique commune aux departements temoins.
