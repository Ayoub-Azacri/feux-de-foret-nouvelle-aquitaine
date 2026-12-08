# Jeu d'indicateurs complet, mesure de référence, audit RACER et indicateurs écartés

| Élément | Détail |
| :--- | :--- |
| Commanditaire | Direction départementale du SDIS 33 (Gironde, Nouvelle-Aquitaine) |
| Cadre | HETIC Master MD5, module UE01.B Définition des KPI (RNCP 36209 Niveau 7, compétence CC2.1) |
| Auteur | Youssef EL HAJJI (`@Youssefelhajji49`, responsable qualité et conformité) |
| Tickets associés | Issues `#41`, `#66`, `#69` et `#72` |
| Branche dédiée | `feature/historical-bdiff-copernicus-fwi` (cible : `dev`, puis `main`) |
| Relecteurs | `@Ayoub-Azacri`, `@Narodk1`, `@OmarHAKIK` |

---

## 1. Fiche du KPI principal : taux de feux non anticipés (vigilance)

| Champ de spécification | Description technique et opérationnelle |
| :--- | :--- |
| Questions décisionnelles servies | Question Q2 (fiabilité du seuil Météo des forêts) et question Q4 (départs sous vigilance modérée). |
| Objectif SMART associé | Objectif SMART 1 : ramener le taux de feux `> 5 ha` non anticipés de `80,0 % (4/5)` à `<= 15 %` sur la campagne estivale 2027. |
| Rôle dans le jeu d'indicateurs | KPI principal conditionnant le calibrage du seuil de mobilisation départementale. |
| Propriétaire | Calcul automatique par le responsable data engineering (`@Narodk1`) après chaque mise à jour BDIFF/MDF. Relecture opérationnelle chaque lundi d'été par le chef de salle CODIS 33 et le responsable qualité (`@Youssefelhajji49`). |
| Numérateur | Nombre d'incendies en Gironde avec `surface_brulee_ha > 5.0` survenus un jour où `niveau_danger_mdf < N` (alerte veille J+1). |
| Dénominateur | Nombre total d'incendies en Gironde avec `surface_brulee_ha > 5.0` sur la période estivale active (`est_ete = TRUE`). |
| Unité et affichage | Pourcentage (%) toujours accompagné de l'effectif réel `N` (`n / N`). |
| Formule SQL (vue `gold.v_kpi_vigilance`) | `ROUND(SUM(est_non_anticipe)::DOUBLE / NULLIF(SUM(est_feu_majeur), 0) * 100.0, 2)` |
| Paramètres ajustables | Seuil critique `N` : `N = 3` (Orange, valeur par défaut) ou `N = 2` (Jaune). Seuil de gravité : `5,0 ha`. |
| Périmètre, temporalité et exclusions | Grain : département Gironde (`33`), journalier. Période commune : `1er juin - 30 septembre`, exercices `2024-2025` (`DEC-007`). Exclusions : feux hivernaux (`mois NOT IN (6,7,8,9)`), feux `<= 5,0 ha`. Règle multi-jours : rattachement exclusif à `date_alerte_utc`. |
| Sources et faisabilité vérifiée | 100 % issu de `feux_foret_nouvelle_aquitaine.duckdb` (`554` feux `2024-2025`, `446` feux estivaux, `13/13` tests Pytest passés, aucune valeur manquante sur les clés de jointure). |
| Situation de référence (baseline `2024-2025`) | `80,0 %` (`4/5` feux `> 5 ha`, sur `N = 446` feux estivaux : `0` feu `> 5 ha` en 2024, `5` en 2025). Surface brûlée globale Gironde : moyenne `0,441 ha` contre médiane `0,030 ha` en 2025 (`N = 525`). |
| Test de sensibilité (`N = 3` contre `N = 2`) | En passant de `N = 3` (Orange) à `N = 2` (Jaune) sur la période commune `2024-2025` (hors `2026` sans feux BDIFF), le taux chute de `80,0 % (4/5)` à `0,0 % (0/5)`, mais le garde-fou passe de `5` à `55` jours d'alerte (`40/55` fausses alertes, soit `72,73 %`). Décision : ne pas abaisser simplement `N` au niveau Jaune, mais ajouter un correcteur physique local (vent et humidité). |
| Historique retenu et bruit estimé | **Série réglementaire MDF :** `2024-2025` (2 étés, bruit non estimable sur 2 saisons, `DEC-009`). **Série longue calibrée (`DEC-013`, `gold.v_kpi_vigilance_10y`, Copernicus ERA5 FWI + BDIFF `2016-2025`, 10 étés, `N = 1 003` feux d'été, `39` feux `> 5 ha`) :** `100,3 ± 55,0` feux/été (médiane `101,0`), `3,9 ± 5,0` feux `> 5 ha`/été (médiane `2,5`), surface estivale médiane `94,8 ha` (moyenne `2 992,9 ha` tirée par `2022`). |
| Source de dangerosité retenue (`DEC-013`) | Après validation croisée sur `2024-2025` (`r = 0,995` sur `Tmax`, `r = 0,720` entre FWI et MDF), **Copernicus ERA5 FWI** est retenu comme définition officielle de dangerosité pour l'analyse 10 ans (`gold.v_kpi_vigilance_10y`, seuil calibré `FWI >= 30,0` donnant `12,8 %` soit `5/39` feux `> 5 ha` ratés), tandis que `gold.v_kpi_vigilance` conserve l'audit réglementaire MDF `2024-2025`. |
| Seuil d'alerte raisonné et décision | Plafond opérationnel commanditaire `> 15 %` (déclenche une révision du correcteur local et une revue CODIS). Calibré sur 10 étés via Copernicus ERA5 FWI (`FWI >= 30,0` donnant `12,8 %` soit `5/39` feux `> 5 ha` ratés, `DEC-013`) et à actualiser après clôture de la saison `2026`. |
| Détournement possible | Un opérateur ou un décideur peut faire tomber le taux à `0 %` en abaissant le seuil d'alerte au niveau Jaune (`N = 2`) ou en déclenchant une pré-alerte tous les jours secs. Effet : l'indicateur devient vert sur le papier, mais les pompiers volontaires s'épuisent en fausses gardes. |
| Garde-fou associé | Taux de fausses alertes (`<= 35 %` des jours d'alerte sans feu `> 1 ha`), affiché côte à côte avec `n / N`. |
| Risque résiduel | Le garde-fou surveille le volume de fausses alertes, mais il ne mesure ni la fatigue humaine cumulée des pompiers volontaires sur un mois chaud, ni la baisse réelle de la surface brûlée si un feu éclate malgré une alerte. |
| Proxy et limites documentées | Aucun proxy sur les champs (tous natifs). Biais de petit effectif (`N = 5` feux `> 5 ha`) : toujours lire avec le taux de feux `< 1 ha` et la surface médiane (`N = 446`). |

---

## 2. Garde-fou obligatoire du KPI principal : taux de fausses alertes

| Champ de spécification | Description technique et opérationnelle |
| :--- | :--- |
| Rôle dans le jeu | Garde-fou anti-Goodhart associé au KPI principal (`gold.v_kpi_vigilance`). |
| Propriétaire | Calcul automatique par `@Narodk1` via `src/analytics/compute_kpi_baselines.py`. Relecture mensuelle par le contrôle de gestion du SDIS 33 et le responsable qualité (`@Youssefelhajji49`). |
| Numérateur | Nombre de jours estivaux en Gironde avec `niveau_danger_mdf >= N` et `0` feu `> 1,0 ha`. |
| Dénominateur | Nombre total de jours estivaux avec `niveau_danger_mdf >= N`. |
| Unité et affichage | Pourcentage (%) toujours accompagné de l'effectif réel `n / N` jours. |
| Situation de référence (baseline `2024-2025`) | `40,0 %` (`2/5` jours en vigilance Orange/Rouge sur les étés `2024-2025` sans feu `> 1 ha` : `1/1` en 2024 et `1/4` en 2025 ; les `14` jours Orange de `2026` sont exclus car BDIFF `2026` n'est pas chargé, `DEC-009`). |
| Sensibilité (`N = 3` contre `N = 2`) | Passe de `40,0 % (2/5)` à `72,73 % (40/55)` si le seuil est abaissé au niveau Jaune (`N = 2`). |
| Bruit estimé et seuil d'alerte | Sur 2 étés MDF (`DEC-009`), bruit non estimable. Sur 10 étés Copernicus FWI (`2016-2025`, `gold.v_kpi_vigilance_10y`), le taux de fausses alertes FWI High+ (`>= 21,3`) vaut `79,4 %` en moyenne (`écart-type = 8,2 pts`, `médiane = 80,3 %`), et `70,0 %` au seuil calibré `FWI >= 30,0` avant filtrage local vent/humidité. Plafond opérationnel cible après filtre local : `<= 35 %`. |
| Détournement possible | Un gestionnaire peut abaisser artificiellement le taux de fausses alertes en relevant le seuil d'alerte à Rouge (`N = 4`) ou en comptant les micro-feux `< 0,05 ha` comme des « vrais feux » pour justifier la garde. Effet : les fausses alertes baissent en apparence, mais les feux majeurs passent sans alerte. |
| Risque résiduel | Une journée d'alerte sans feu `> 1 ha` peut refléter l'effet dissuasif des patrouilles ou des feux éteints dès `0,01 ha`. L'indicateur ne distingue pas un jour calme sans risque réel d'un jour dangereux où la prévention a empêché le départ. |

---

## 3. Fiches des KPI secondaires : déploiement spatial et astreintes

### KPI secondaire 1 : exposition des massifs et proxy d'attaque initiale rapide

| Champ de spécification | Description technique et opérationnelle |
| :--- | :--- |
| Questions et objectif SMART | Q1 et Q5 ; objectif SMART 2 (viser une attaque `< 10 min` sur `85 %` des départs en zone critique). |
| Propriétaire | Calcul automatique par `@Narodk1` sur `gold.v_kpi_massifs` et `gold.v_kpi_communes_ranking`. Relecture semestrielle (avant et après été) par le groupement opérations du SDIS 33. |
| Champ manquant et proxy déclaré | Le champ `heure_premiere_intervention` n'existe pas dans la BDIFF publique. Sur les données ouvertes, on suit deux proxies calculés dans DuckDB : (1) la concentration des surfaces brûlées par massif et statut WUI, et (2) la part des feux estivaux contenus sous `1,0 ha` (`surface_brulee_ha < 1.0`). |
| Sens du biais du proxy | Risque de surestimation de la rapidité d'intervention : un feu reste `< 1 ha` aussi bien grâce à une attaque rapide que grâce à une humidité élevée ou un sol peu combustible. Le délai réel en minutes sera mesuré après branchement aux mains courantes SDIS 33. |
| Situation de référence (baseline `2024-2025`) | Feux estivaux contenus `< 1 ha` : `72,0 %` (`18/25`) en 2024 et `88,4 %` (`372/421`) en 2025. Surface médiane estivale : `0,100 ha` en 2024 (moyenne `0,475 ha`) et `0,050 ha` en 2025 (moyenne `0,507 ha`). |
| Bruit et seuil d'alerte | Écart `2024 -> 2025` de `+16,4 pts` sur `< 1 ha`, sur un effectif 2024 faible (`N = 25`) ; l'archive BDIFF `2016-2025` intégrée (`1 003` feux d'été) permet désormais de suivre la stabilité de ce proxy sur 10 étés. Seuil d'alerte opérationnel : tout massif dépassant `15 %` de la surface départementale passe en ronde prioritaire. |
| Détournement possible | Concentrer tous les camions uniquement sur les 2 ou 3 grands massifs landais pour afficher un excellent taux `< 1 ha` dans la zone suivie, au prix d'un abandon des communes périurbaines ou viticoles. |
| Garde-fou associé | Plafond de latence maximale de `20 min` sur 100 % des communes hors massif (vignoble et périurbain) pour éviter tout délaissement territorial. |
| Risque résiduel | Le garde-fou protège le temps de trajet hors massif, mais il ne dit pas si les moyens envoyés sur place suffisent à stopper un feu qui touche des habitations (zone WUI). |

### KPI secondaire 2 : concentration horaire (`14h-18h UTC`) et disponibilité des gardes

| Champ de spécification | Description technique et opérationnelle |
| :--- | :--- |
| Question et objectif SMART | Q6 ; objectif SMART 3 (garantir `>= 90 %` de disponibilité `< 3 min` sur `14h-18h UTC` en 2027). |
| Propriétaire | Calcul automatique par `@Narodk1` sur `gold.v_kpi_horaires`. Relecture en fin de saison par le service RH / planification des gardes du SDIS 33. |
| Champ manquant et proxy déclaré | Les mains courantes d'astreinte internes du SDIS 33 ne sont pas publiques. Sur les données ouvertes, on mesure le proxy d'exposition horaire : part des départs et part des surfaces brûlées sur `14h-18h UTC`. |
| Sens du biais du proxy | Mesure le besoin d'intervention (demande) plutôt que la capacité de réponse (offre). La disponibilité réelle `< 3 min` sera suivie dans le plan de mesure post-déploiement 2027. |
| Situation de référence (baseline `2024-2025`, `N = 554`) | `14h-18h UTC` : `50,5 %` des départs (`280/554`) et `59,0 %` des surfaces brûlées (`144,4 ha / 244,8 ha`). `10h-13h UTC` : `17,1 %` (`95/554`), `22,5 %` surfaces. `19h-22h UTC` : `18,2 %` (`101/554`), `7,3 %` surfaces. Nuit : `14,1 %` (`78/554`), `11,2 %` surfaces. |
| Bruit et seuil d'alerte | Seuil d'alerte : si la part des surfaces sur `14h-18h UTC` reste `>= 50 %`, maintenir le décalage des vacations sur `12h-20h` ; si la part nocturne ou matinale dépasse `30 %` des surfaces, rééquilibrer les gardes. Complément 10 ans (`gold.v_kpi_semaine_weekend`, `N = 1 380` feux `2016-2025`) : la fréquence quotidienne est quasi identique en semaine (`0,380` feu/jour, `71,81 %` des feux, `97,32 %` des surfaces) et le week-end (`0,373` feu/jour, `28,19 %`), confirmant la nécessité de maintenir la garde `12h-20h` toute la semaine. |
| Détournement possible | Faire basculer systématiquement les volontaires en heures supplémentaires le soir pour maintenir un taux de disponibilité élevé l'après-midi, ce qui fait exploser le budget d'astreinte et décourage les employeurs privés des volontaires. |
| Garde-fou associé | Plafonnement des heures supplémentaires hors pic sous `15 %` du volume total des astreintes (forfait indicatif `11,50 EUR/h`, `368 EUR/jour/camion`, `DEC-006`). |
| Risque résiduel | Le plafond budgétaire contrôle le coût des heures hors pic, mais il ne détecte pas un départ nocturne atypique (orage sec ou vent nocturne) qui arriverait sur un créneau allégé. |

---

## 4. Grille d'évaluation RACER (avec justification par critère)

| Indicateur | Relevant | Accepted | Credible | Easy | Robust | Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Taux de feux `> 5 ha` non anticipés (`v_kpi_vigilance`) | 5/5 | 5/5 | 5/5 | 5/5 | 4/5 (`N=5` affiché) | 24/25 |
| Taux de fausses alertes (`v_kpi_vigilance`) | 5/5 | 5/5 | 4/5 | 5/5 | 4/5 (filtre `> 1 ha`) | 23/25 |
| Exposition massifs et proxy `< 1 ha` (`v_kpi_massifs`) | 5/5 | 4/5 | 4/5 (proxy explicite) | 5/5 | 5/5 (médiane + `N`) | 23/25 |
| Concentration horaire `14h-18h UTC` (`v_kpi_horaires`) | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 (`N=554`) | 25/25 |

### Jugement en une phrase par critère

* **Relevant (pertinent) :** Chaque indicateur répond directement à une décision concrète du CODIS 33 (calibrage du seuil d'alerte, prépositionnement spatial ou décalage des vacations), sans métrique décorative.
* **Accepted (accepté) :** Les quatre définitions reprennent le vocabulaire métier du SDIS 33 (vigilance Orange/Jaune, feux `> 5 ha`, créneau `14h-18h UTC`) et incluent des garde-fous explicites contre l'épuisement des volontaires.
* **Credible (crédible) :** Tous les chiffres sont reproductibles par requête SQL sur BDIFF et Météo des forêts ; la note baisse à `4/5` pour le taux de fausses alertes (effet dissuasif invisible) et pour le proxy `< 1 ha` (remplace un délai d'attaque absent des données ouvertes).
* **Easy (facile à produire) :** Les quatre vues `gold` sont déjà automatisées dans DuckDB et recalculables en quelques secondes sans saisie manuelle.
* **Robust (robuste) :** Les indicateurs horaires (`N = 554`) et spatiaux résistent bien aux valeurs extrêmes grâce à la médiane, tandis que le KPI principal (`N = 5` feux `> 5 ha`) et son garde-fou (`N = 5` jours Orange) restent sensibles aux petits effectifs et exigent l'affichage systématique de `n / N`.

---

## 5. Analyse pré-mortem (3 scénarios d'échec anticipés à 1 an)

| N | Scénario d'échec plausible | Probabilité | Gravité | Garde-fou préventif associé |
| :---: | :--- | :---: | :---: | :--- |
| 1 | Sur-mobilisation permanente : abaissement du seuil à Jaune (`N = 2`), faisant passer les alertes de `5` à `55` jours sur `2024-2025` (`72,73 %` fausses alertes) et épuisant les volontaires avant août. | Élevée | Majeure | Plafond strict `<= 35 %` sur les fausses alertes, affichage côte à côte avec `n / N` sur Streamlit. |
| 2 | Délaissement des zones hors massif (vignoble et périurbain) lors d'un vent d'Est. | Moyenne | Critique | Plafond de latence maximale `< 20 min` sur 100 % des communes hors massif. |
| 3 | Sur-interprétation d'un petit effectif (`4/5 = 80 %`) ou d'une moyenne faussée par un méga-feu. | Élevée | Moyenne | Affichage obligatoire de `N` derrière chaque `%`, lecture prioritaire de la médiane, et attribution ex-ante face au groupe témoin (`kpi/03_attribution.md`). |

---

## 6. Indicateurs écartés (test du doublement)

Règle appliquée : si la valeur de l'indicateur double demain, qui fait quoi différemment ? Si personne ne peut agir autrement ou si la donnée est impossible à calculer proprement, l'indicateur est écarté.

| Indicateur envisagé | Test du doublement : si la valeur double, qui fait quoi différemment ? | Raison de l'écartement |
| :--- | :--- | :--- |
| Vitesse de propagation du feu (`ha/h`) | Personne ne peut agir dessus de façon fiable : l'heure d'extinction n'existe pas dans la BDIFF publique (`DEC-005`), donc le chiffre ne peut même pas être calculé sans inventer une durée. | Donnée source absente et non mesurable dans le périmètre open data. |
| Nombre brut d'appels 18/112 sans filtre de surface | Si les appels doublent un week-end de vent parce que des riverains signalent des fumées agricoles ou des micro-départs de `10 m2`, le CODIS ne change pas le calibrage des camions forestiers. | Bruit opérationnel élevé, aucune décision claire sur le dispositif forêt. |
| Surface brûlée moyenne seule (sans médiane) | Si la moyenne double d'un été à l'autre à cause d'un seul feu extrême de `26,3 ha` (comme en 2025 où la moyenne vaut `0,441 ha` contre une médiane de `0,030 ha`), cela ne dit pas si les petits départs quotidiens dérapent. | Indicateur écrasé par les extrêmes ; remplacé par la médiane + le taux de feux `< 1 ha`. |
