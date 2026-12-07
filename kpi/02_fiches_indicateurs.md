# Jeu d'indicateurs v1, Mesure de reference, Bruit et Audit RACER

* **Commanditaire :** Direction departementale du SDIS 33 (Gironde, Nouvelle-Aquitaine)
* **Cadre academique :** HETIC Master MD5 · Module UE01.B Definition des KPI (Seance 3, Marine Prost)
* **Certification :** Titre RNCP 36209 Niveau 7 (Competence CC2.1)
* **Auteur :** Youssef EL HAJJI (`@Youssefelhajji49`, Responsable qualite et conformite)
* **Tickets associes :** Issue `#41` (v0) et Issue `#66` (extension Seance 3 : baseline, bruit, sensibilite, proxies)
* **Branche dediee :** `feature/kpi-mesure-attribution` (cible : `dev`)
* **Relecteurs :** `@Ayoub-Azacri`, `@Narodk1`, `@OmarHAKIK`

---

## 1. Fiche du KPI Principal : Taux de feux non anticipes (Alerting & Vigilance)

| Champ de specification | Description technique et operationnelle |
| :--- | :--- |
| **Questions decisionnelles servies** | Question Q2 (Fiabilite du seuil Meteo des forets) et Question Q4 (Departs sous vigilance moderee). |
| **Objectif SMART associe** | Objectif SMART 1 : ramener le taux de feux `> 5 ha` non anticipes de `80,0 % (4/5)` a `<= 15 %` sur la campagne estivale 2027. |
| **Role dans le jeu d'indicateurs** | KPI Principal conditionnant le calibrage du seuil de mobilisation departementale. |
| **Numerateur** | Nombre d'incendies en Gironde avec `surface_brulee_ha > 5.0` survenus un jour ou `niveau_danger_mdf < N` (alerte veille J+1). |
| **Denominateur** | Nombre total d'incendies en Gironde avec `surface_brulee_ha > 5.0` sur la periode estivale active (`est_ete = TRUE`). |
| **Unite et affichage** | Pourcentage (%) toujours accompagne de l'effectif reel `N` (`n / N`). |
| **Formule SQL (vue `gold.v_kpi_vigilance`)** | `ROUND(SUM(est_non_anticipe)::DOUBLE / NULLIF(SUM(est_feu_majeur), 0) * 100.0, 2)` |
| **Parametres ajustables** | Seuil critique `N` : `N = 3` (Orange, valeur par defaut) ou `N = 2` (Jaune). Seuil de gravite : `5,0 ha`. |
| **Perimetre, temporalite et exclusions** | Grain : departement Gironde (`33`), journalier. Periode commune : `1er juin - 30 septembre`, exercices `2024-2025` (`DEC-007`). Exclusions : feux hivernaux (`mois NOT IN (6,7,8,9)`), feux `<= 5,0 ha`. Regle multi-jours : rattachement exclusif a `date_alerte_utc`. |
| **Sources et faisabilite verifiee** | 100 % de la couche nettoyee `feux_foret_nouvelle_aquitaine.duckdb` (`554` feux `2024-2025`, `446` feux estivaux, `13/13` tests Pytest passes, zero valeur manquante sur les cles de jointure). |
| **Situation de reference (baseline `2024-2025`)** | `80,0 %` (`4/5` feux `> 5 ha`, sur `N = 446` feux estivaux : `0` feu `> 5 ha` en 2024, `5` en 2025). Surface brulee globale Gironde : moyenne `0,441 ha` vs mediane `0,030 ha` en 2025 (`N = 525`). |
| **Test de sensibilite (`N = 3` vs `N = 2`)** | En passant de `N = 3` (Orange) a `N = 2` (Jaune) sur la periode commune `2024-2025` (hors `2026` sans feux BDIFF), le taux chute de `80,0 % (4/5)` a `0,0 % (0/5)`, mais le garde-fou passe de `5` a `55` jours d'alerte (`40/55` fausses alertes, soit `72,73 %`). Decision : ne pas abaisser simplement `N` au niveau Jaune ; ajouter un correcteur physique local (vent/humidite). |
| **Historique retenu et bruit estime** | `2024-2025` (2 etes, ere officielle Meteo des forets). **Bruit inter-annuel : non estimable de facon robuste** sur 2 saisons (`0` feu `> 5 ha` en 2024, `5` en 2025 ; un seul feu deplace le taux de 20 points). Trace dans `DEC-009`. |
| **Seuil d'alerte raisonne et decision** | Plafond operationnel commanditaire `> 15 %` (declenche revision du correcteur local et revue CODIS). A recalibrer statistiquement apres integration de la saison `2026` et de l'archive BDIFF longue. |
| **Proxy et limites documentees** | Aucun proxy sur les champs (tous natifs). Biais de petit effectif (`N = 5` feux `> 5 ha`) : toujours lire avec le taux de feux `< 1 ha` et la surface mediane (`N = 446`). |

---

## 2. Garde-fou obligatoire du KPI Principal : Taux de fausses alertes

| Champ de specification | Description technique et operationnelle |
| :--- | :--- |
| **Role dans le jeu** | Garde-fou anti-Goodhart associe au KPI Principal (`gold.v_kpi_vigilance`). |
| **Numerateur** | Nombre de jours estivaux en Gironde avec `niveau_danger_mdf >= N` et `0` feu `> 1,0 ha`. |
| **Denominateur** | Nombre total de jours estivaux avec `niveau_danger_mdf >= N`. |
| **Unite et affichage** | Pourcentage (%) toujours accompagne de l'effectif reel `n / N` jours. |
| **Situation de reference (baseline `2024-2025`)** | `40,0 %` (`2/5` jours en vigilance Orange/Rouge sur les etes `2024-2025` sans feu `> 1 ha` : `1/1` en 2024 et `1/4` en 2025 ; les `14` jours Orange de `2026` sont exclus car BDIFF `2026` n'est pas charge, `DEC-009`). |
| **Sensibilite (`N = 3` vs `N = 2`)** | Passe de `40,0 % (2/5)` a `72,73 % (40/55)` si le seuil est abaisse au niveau Jaune (`N = 2`). |
| **Bruit estime et seuil d'alerte** | Bruit inter-annuel non estimable sur 2 etes (`DEC-009`). Plafond operationnel : `<= 35 %`. Au-dela de `35 %`, statut `SUR-MOBILISATION CRITIQUE` imposant de ne pas etendre la garde postee sans filtre vent/humidite local. |
| **Limite documentee** | Une journee d'alerte sans feu `> 1 ha` peut refleter l'effet dissuasif des patrouilles ou des feux maitrises a `0,01 ha` (surestimation possible de la « fausse alerte »). |

---

## 3. Fiches des KPI Secondaires : Deploiement spatial et Astreintes

### KPI Secondaire 1 : Exposition des massifs et proxy d'attaque initiale rapide

| Champ de specification | Description technique et operationnelle |
| :--- | :--- |
| **Questions et Objectif SMART** | Q1 et Q5 ; Objectif SMART 2 (viser une attaque `< 10 min` sur `85 %` des departs en zone critique). |
| **Champ manquant et proxy declare** | Le champ `heure_premiere_intervention` n'existe pas dans la BDIFF publique. Sur les donnees ouvertes, on suit deux proxies calcules dans DuckDB : (1) la concentration des surfaces brulees par massif et statut WUI (`gold.v_kpi_massifs`, `gold.v_kpi_communes_ranking`), et (2) la part des feux estivaux contenus sous `1,0 ha` (`surface_brulee_ha < 1.0`). |
| **Sens du biais du proxy** | Risque de **surestimation** de la rapidite d'intervention : un feu reste `< 1 ha` aussi bien grace a une attaque rapide que grace a une humidite elevee ou un sol peu combustible. Le delai reel en minutes sera mesure apres branchement aux mains courantes SDIS 33. |
| **Situation de reference (baseline `2024-2025`)** | Feux estivaux contenus `< 1 ha` : `72,0 %` (`18/25`) en 2024 et `88,4 %` (`372/421`) en 2025. Surface mediane estivale : `0,100 ha` en 2024 (`moyenne 0,475 ha`) et `0,050 ha` en 2025 (`moyenne 0,507 ha`). |
| **Bruit et seuil d'alerte** | Ecart `2024 -> 2025` de `+16,4 pts` sur `< 1 ha`, sur un effectif 2024 faible (`N = 25`). Bruit robuste a calculer sur l'archive BDIFF longue (`2006-2026`). Seuil d'alerte operationnel : tout massif depassant `15 %` de la surface departementale passe en ronde prioritaire. |
| **Garde-fou associe** | Plafond de latence maximale de `20 min` sur 100 % des communes hors massif (vignoble et periurbain) pour eviter tout delaissement territorial. |

### KPI Secondaire 2 : Concentration horaire (`14h-18h UTC`) et disponibilite des gardes

| Champ de specification | Description technique et operationnelle |
| :--- | :--- |
| **Question et Objectif SMART** | Q6 ; Objectif SMART 3 (garantir `>= 90 %` de disponibilite `< 3 min` sur `14h-18h UTC` en 2027). |
| **Champ manquant et proxy declare** | Les mains courantes d'astreinte internes du SDIS 33 ne sont pas publiques. Sur les donnees ouvertes (`gold.v_kpi_horaires`), on mesure le proxy d'exposition horaire : part des departs et part des surfaces brulees sur `14h-18h UTC`. |
| **Sens du biais du proxy** | Mesure le besoin d'intervention (demande) et non la capacite de reponse (offre). La disponibilite reelle `< 3 min` sera suivie dans le plan de mesure post-deploiement 2027. |
| **Situation de reference (baseline `2024-2025`, `N = 554`)** | `14h-18h UTC` : `50,5 %` des departs (`280/554`) et `59,0 %` des surfaces brulees (`144,4 ha / 244,8 ha`). `10h-13h UTC` : `17,1 %` (`95/554`), `22,5 %` surfaces. `19h-22h UTC` : `18,2 %` (`101/554`), `7,3 %` surfaces. `Nuit` : `14,1 %` (`78/554`), `11,2 %` surfaces. |
| **Bruit et seuil d'alerte** | Seuil d'alerte : si la part des surfaces sur `14h-18h UTC` reste `>= 50 %`, maintenir le decalage des vacations sur `12h-20h` ; si la part nocturne ou matinale depasse `30 %` des surfaces, reequilibrer les gardes. |
| **Garde-fou associe** | Plafonnement des heures supplementaires hors pic sous `15 %` du volume total des astreintes (forfait indicatif `11,50 EUR/h`, `368 EUR/jour/camion`, `DEC-006`). |

---

## 4. Grille d'evaluation RACER (v1 auditee Seance 3)

| Indicateur | Relevant | Accepted | Credible | Easy | Robust | Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Taux de feux `> 5 ha` non anticipes (`v_kpi_vigilance`) | 5/5 | 5/5 | 5/5 | 5/5 | 4/5 (`N=5` affiche) | 24/25 |
| Taux de fausses alertes (`v_kpi_vigilance`) | 5/5 | 5/5 | 4/5 | 5/5 | 4/5 (filtre `> 1 ha`) | 23/25 |
| Exposition massifs et proxy `< 1 ha` (`v_kpi_massifs`) | 5/5 | 4/5 | 4/5 (proxy explicite) | 5/5 | 5/5 (mediane + `N`) | 23/25 |
| Concentration horaire `14h-18h UTC` (`v_kpi_horaires`) | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 (`N=554`) | 25/25 |

---

## 5. Analyse Pre-Mortem (3 scenarios d'echec anticipes a 1 an)

| N | Scenario d'echec plausible | Probabilite | Gravite | Garde-fou preventif associe |
| :---: | :--- | :---: | :---: | :--- |
| 1 | Sur-mobilisation permanente : abaissement du seuil a Jaune (`N = 2`), faisant passer les alertes de `5` a `55` jours sur `2024-2025` (`72,73 %` fausses alertes) et epuisant les volontaires avant aout. | Elevee | Majeure | Plafond strict `<= 35 %` sur les fausses alertes, affichage cote a cote avec `n / N` sur Streamlit. |
| 2 | Delaissement des zones hors massif (vignoble et periurbain) lors d'un vent d'Est. | Moyenne | Critique | Plafond de latence maximale `< 20 min` sur 100 % des communes hors massif. |
| 3 | Sur-interpretation d'un petit effectif (`4/5 = 80 %`) ou d'une moyenne faussee par un mega-feu. | Elevee | Moyenne | Affichage obligatoire de `N` derriere chaque `%`, lecture prioritaire de la mediane, et attribution ex-ante face au groupe temoin (`kpi/03_attribution.md`). |
