# Decisions KPI et Glossaire du dossier `kpi/` (SDIS 33)

* Commanditaire : Direction departementale du SDIS 33 (Gironde, Nouvelle-Aquitaine)
* Cadre : HETIC Master MD5, Module UE01.B Definition des KPI (Marine Prost)
* Auteur : Omar HAKIK (`@OmarHAKIK`, Responsable sources et domaine operationnel)
* Ticket associe : Issue `#69` (branche `feature/kpi-prioritization-roi`)
* Objet : Regrouper directement dans `kpi/` le glossaire des concepts KPI et un récapitulatif des décisions clés. Le journal de décisions officiel et complet (`DEC-001` à `DEC-013`) reste à sa place d'origine dans `docs/journal-des-decisions.md` (conformément à la consigne de Marine Prost).

---

## 1. Journal des decisions du dossier KPI

| ID | Date | Nature | Sujet | Decision retenue et justification | Cout analytique ou risque assume |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **DEC-005** | 18/11/2026 | Renoncer | Vitesse de propagation (ha/h) | Ecarter l'indicateur car l'heure d'extinction est absente de BDIFF. | Suivi sur la surface brulee finale et la mediane au lieu de la cinetique horaire. |
| **DEC-006** | 18/11/2026 | Approximer | Cout horaire SPV | Retenir le bareme legal SPV (`8,77 EUR` sapeur a `13,21 EUR/h` officier, source : arrete ministeriel) et une moyenne mixte `11,50 EUR/h` (`368 EUR/jour/camion`) faute de comptabilite interne publique. | Le tarif `11,50 EUR/h` porte le statut `estime` ; le scenario Prudent du ROI teste le plancher legal `8,77 EUR/h`. |
| **DEC-007** | 21/11/2026 | Integrer | Periode commune `2024-2025` | Aligner l'entrepot Gold sur l'ere officielle Meteo des forets (`2024-2025`, `554` feux en Gironde, `446` estivaux). | Deux saisons consolidees seulement avant cloture administrative de `2026`. |
| **DEC-009** | 07/12/2026 | Corriger | Bug temporel `2026` et bruit KPI 1 | Exclure `2026` (sans feux BDIFF) de `gold.v_kpi_vigilance` (`2/5 = 40,0 %` fausses alertes Orange au lieu de `16/19 = 84,21 %`), afficher `N` et la mediane (`0,030 ha`), et declarer le bruit KPI 1 **non estimable** sur 2 etes. | Seuils `<= 15 %` / `<= 35 %` maintenus comme plafonds operationnels jusqu'a integration de BDIFF longue (`2016-2025`) et `2026`. |
| **DEC-010** | 07/12/2026 | Figer | Groupe de comparaison 2027 | Figer en amont les Landes (`40`, comparateur principal, meme massif pin maritime), la Dordogne (`24`) et le Lot-et-Garonne (`47`) pour `kpi/03_attribution.md`. | Sensible a un orage sec strictement localise ou a un changement d'outil chez un departement temoin. |
| **DEC-011** | 08/12/2026 | Reporter | Objectif SMART 3 (`dispo < 3 min`) et proxy Copernicus | Coupler le volet horaire (`12h-20h`) au Rang 1 mais reporter la mesure `< 3 min` au deploiement 2027 (mains courantes SDIS non publiques). Planifier l'audit d'un historique long (`BDIFF 2016-2025` + proxy Copernicus EFFIS FWI) en phase suivante. | Impossibilite de verifier la disponibilite reelle en minutes avant 2027 ; pilotage par le proxy public `gold.v_kpi_horaires` (`59,0 %` surfaces sur `14h-18h UTC`). |
| **DEC-012** | 08/12/2026 | Reporter | Objectif SMART 2 (`attaque < 10 min`) | Reporter en phase 2 (`2028+`) car `heure_premiere_intervention` est absent de BDIFF et BD Foret V2 date de `2012-2015`. | Maintien du risque de delais eleves dans les secteurs isoles tant que le lien temps reel CTA-CODIS n'est pas ouvert ; attenuation par proxy `< 1 ha` et `gold.v_kpi_massifs`. |
| **DEC-013** | 08/12/2026 | Trancher | Dangerosite du feu sur 10 ans (`2016-2025`) | Apres validation croisee sur les `240` jours d'ete communs `2024-2025` (`r = 0,995` sur `Tmax`, `r = 0,720` entre FWI et MDF ; `FWI >= 38,0` anticipe `4/4` feux `> 5 ha` en `34` jours contre `55` jours pour MDF Jaune), retenir **Copernicus ERA5 FWI** comme definition officielle de dangerosite pour le pilotage 10 ans (`gold.v_kpi_vigilance_10y`), tout en gardant `gold.v_kpi_vigilance` pour l'audit reglementaire MDF (`2024-2025`). | Le FWI est calcule sur le centroide forestier de Gironde (`44.74, -0.68`) ; les 31 stations locales restent indispensables pour capter les rafales micro-locales. |

---

## 2. Glossaire des concepts KPI et termes metriques

### Concepts de mesure, bruit, attribution et ROI

* **Situation de reference (Baseline) :** Valeur mesuree d'un indicateur avant le deploiement de la recommandation, sur une periode equivalente, toujours accompagnee de l'effectif `N` (ex. `80,0 %` sur `4/5` feux `> 5 ha` en etes `2024-2025`).
* **Saisonnalite :** Motif de variation recurrent a intervalle regulier (mois d'ete vs hiver, heure de la journee `14h-18h UTC`). Impose de comparer uniquement des periodes equivalentes.
* **Tendance :** Evolution de fond a long terme d'une serie sur plusieurs annees (hausse, baisse, stagnation), distincte des cycles saisonniers. Non affirmable sur 2 etes seuls.
* **Residu et bruit historique :** Variation naturelle qui reste apres retrait de la tendance et de la saisonnalite. Mesure l'amplitude habituelle des ecarts d'un ete a l'autre sans changement d'organisation. Declare « non estimable » sur 2 saisons MDF (`DEC-009`).
* **Seuil d'alerte raisonne :** Valeur charniere placee au-dela du bruit habituel (ou plafond operationnel trace) et liee a une decision ecrite. Distinct de la cible de l'objectif.
* **Attribution (Causalite) :** Raisonnement isolant l'effet reellement cause par l'action au-dela du climat, du bruit ou d'un changement de mesure, via la difference de differences (`kpi/03_attribution.md`).
* **Groupe de comparaison :** Territoires non traites comparables (region, climat, pin maritime), figes en amont avant de voir les resultats (`40` Landes, `24` Dordogne, `47` Lot-et-Garonne, `DEC-010`).
* **Proxy et sens du biais :** Variable de remplacement mesurable quand un champ ideal manque, avec son sens de biais declare (ex. `< 1 ha` comme proxy d'attaque `< 10 min`, biais de surestimation de la rapidite).
* **Statistique robuste (Mediane) :** Valeur centrale insensible aux feux extremes (`0,030 ha` en 2025 contre une moyenne de `0,441 ha` tiree par un feu de `26,3 ha`).
* **ROI previsionnel :** Ratio `(benefices - couts) / couts` calcule sur un horizon ecrit (`3 ans : 2027-2029`), avec couts incrementaux complets (initiaux, recurrents dont mesure, caches) et statut sur chaque chiffre (`source`, `estime`, `hypothese`).
* **Delai de retour (Payback) :** Annee ou le cumul net (`benefices cumules - couts cumules`) passe au-dessus de zero (`Annee 2 / 2028` dans notre scenario Central).
* **Hypothese critique :** Parametre au statut `hypothese` qui fait basculer la decision (`ROI = 0 %`) pour la plus petite variation en pourcentage quand on fait varier un parametre a la fois (`17,93` journees-camions evitees/an, soit `-55,2 %`).
* **Valeur tutelaire :** Valeur monetaire conventionnelle utilisee dans les politiques publiques pour monétiser un effet non marchand (ex. rapport Quinet). Non utilisee ici : nous gardons les hectares proteges et la fatigue volontaires en unites physiques non monetaires.

### Termes metriques SDIS 33 et divergences tranchees entre sources

* **Feu de foret (divergence tranchee) :** La presse inclut parfois tout feu d'herbe ou de bord de route ; la BDIFF enregistre les incendies de vegetation forestiere et naturelle a la commune. **Regle retenue :** perimetre BDIFF Gironde (`code_departement = '33'`), en appliquant un seuil plancher `> 5,0 ha` pour les feux majeurs du KPI 1 et `> 1,0 ha` pour le garde-fou.
* **Feu majeur (`> 5 ha`) :** Incendie avec `surface_brulee_ha > 5.0` dans `gold.fait_feux` (`N = 5` sur les etes `2024-2025`).
* **Vigilance haute (`niveau_danger_mdf >= 3`) (divergence tranchee) :** Meteo-France distingue Orange (`3`, eleve) et Rouge (`4`, tres eleve) ; sur le terrain, les chefs de centre regroupent les deux niveaux qui declenchent le dispositif renforce. **Regle retenue :** `niveau_danger_mdf >= 3` dans `gold.v_kpi_vigilance`, avec test de sensibilite a `>= 2` (Jaune).
* **Dangerosite du feu (Copernicus ERA5 FWI vs Meteo des forets) (divergence tranchee, `DEC-013`) :** Nous disposons de deux definitions de la dangerosite du feu : l'indice national `Meteo des forets` (niveaux 1 a 4, disponible uniquement sur `2024-2025`) et l'indice europeen `Copernicus ERA5 FWI` (formule canadienne Van Wagner 1987, classes EFFIS 1 a 6, disponible sur 10 ans `2016-2025`). **Regle retenue :** apres validation croisee sur `2024-2025` (`r = 0,995` sur `Tmax`, `r = 0,720` sur le danger, `4/4` feux `> 5 ha` anticipes en `34` jours a `FWI >= 38,0` contre `55` jours en MDF Jaune), nous retenons **Copernicus ERA5 FWI** comme definition officielle de dangerosite pour l'analyse pluriannuelle 10 ans (`gold.v_kpi_vigilance_10y`, seuil calibre `FWI >= 30,0` donnant `12,8 %` soit `5/39` feux `> 5 ha` rates).
* **Fausse alerte :** Journee estivale en vigilance `>= N` sans aucun feu `> 1,0 ha` en Gironde (limite documentee : peut aussi refleter l'effet dissuasif des patrouilles).
* **Interface foret-habitat (WUI) :** Zone de contact entre massif forestier et habitations/campings (`gold.dim_communes.statut_wui`).
* **Garde postee :** Mobilisation preventive de sapeurs-pompiers (professionnels et volontaires) prets a partir en `< 3 min` (`~368 EUR/jour` par camion de 4 SPV sur 8 h en equipage mixte, `280,64 EUR/jour` au plancher legal `8,77 EUR/h`).
