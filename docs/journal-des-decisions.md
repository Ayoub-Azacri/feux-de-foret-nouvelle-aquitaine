# Journal des décisions d'architecture et de modélisation

* Projet : Préparation opérationnelle de la saison feux 2027 (SDIS 33)
* Dépôt : `feux-de-foret-nouvelle-aquitaine`
* Cadre méthodologique : Titre RNCP Niveau 7 / UE01.A Modélisation et pipelines de données
* Responsable de la tenue du journal : Ayoub AZACRI (Chef de projet)
* Validation : Omar HAKIK (Responsable sources), Youssef EL HAJJI (Qualité), Youssef DEKHAIL (Pipeline)

---

## DEC-001 : Approximation du risque spatial par le taux communal d'enrésinement

* **Date :** 18 novembre 2026
* **Auteurs :** Ayoub AZACRI, Youssef DEKHAIL, Omar HAKIK, Youssef EL HAJJI
* **Question rattachée :** Q1 (Concentration spatiale des éclosions et massifs vulnérables)
* **Manque identifié :** la BDIFF en export tabulaire brut ne contient pas les coordonnées GPS précises au sein de la commune, et ne qualifie pas l'interface forêt-habitat (WUI). La BD Forêt V2 vectorielle complète (> 200 Mo) est trop lourde pour un pipeline décisionnel classique.
* **Décision retenue :** `approximer`.
* **Raison métier et technique :** nous renonçons au calcul géométrique lourd d'intersection de polygones vectoriels. Nous créons une table de référence communale Insee enrichie du pourcentage de couverture en pin maritime issu de la BD Forêt V2. Ce taux est croisé avec l'historique des feux BDIFF et les relevés de vent sec d'est (`DD` entre 60° et 120°) des stations Météo-France les plus proches.
* **Ce que la décision coûte (biais et limites) :** l'analyse est agrégée au niveau de la commune et non de la parcelle cadastrale exacte. Cela masque l'hétérogénéité interne des très vastes communes forestières girondines (ex. La Teste-de-Buch ou Belin-Béliet), mais réduit le temps de traitement de plusieurs heures à quelques secondes.
* **Statut :** validée.

---

## DEC-002 : Reconstitution d'un seuil proxy physique pour la saison de crise 2022

* **Date :** 18 novembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef EL HAJJI, Youssef DEKHAIL
* **Question rattachée :** Q2 (Fiabilité du seuil Météo des forêts et matrice de confusion)
* **Manque identifié :** le dispositif d'alerte de la Météo des forêts a été inauguré en 2023. Les archives publiques ne couvrent que les saisons 2024 à 2026. L'été historique de 2022 (plus de 30 000 hectares détruits à Landiras et La Teste-de-Buch) est totalement absent de l'historique de vigilance Open Data.
* **Décision retenue :** `approximer`.
* **Raison métier et technique :** nous scindons l'évaluation en deux étapes. Sur 2024-2026, calcul direct de la matrice de confusion officielle (taux de fausses alertes Orange/Rouge et feux sous vigilance faible). Pour 2022, nous construisons une règle seuil physique calibrée sur les stations météo horaires : un jour est considéré comme équivalent à un risque élevé si la température maximale dépasse 35 °C, la vitesse moyenne du vent excède 30 km/h et l'hygrométrie relative descend sous 30%.
* **Ce que la décision coûte (biais et limites) :** le seuil physique 2022 est un proxy indicatif qui ne reproduit pas l'intégralité du calcul multicouche de l'Indice Forêt Météo (IFM) officiel de Météo-France. Il permet néanmoins d'intégrer l'été 2022 dans le benchmark sans fausser l'historique.
* **Statut :** validée.

---

## DEC-003 : Substitution de la station Cazats pour pallier l'anémomètre manquant de Belin-Béliet

* **Date :** 18 novembre 2026
* **Auteurs :** Youssef DEKHAIL, Youssef EL HAJJI, Ayoub AZACRI, Omar HAKIK
* **Question rattachée :** Q3 (Modulation spatiale et temporelle du seuil d'alerte)
* **Manque identifié :** la station météorologique historique de Belin-Béliet (poste 33042001), située au cœur du massif forestier des Landes de Gascogne, ne dispose pas d'anémomètre ni d'hygromètre opérationnel dans l'export Open Data (valeurs de vent et d'humidité nulles pour toutes les lignes observées).
* **Décision retenue :** `approximer`.
* **Raison métier et technique :** pour évaluer le vent et la sécheresse de l'air dans ce secteur hautement inflammable, le pipeline substitue automatiquement les mesures de la station voisine de Cazats (poste 33116001), située à moins de 25 km dans les mêmes conditions d'exposition forestière continentale.
* **Ce que la décision coûte (biais et limites) :** une légère imprécision micro-climatique locale (quelques km/h d'écart sur les rafales ponctuelles), mais qui évite le rejet pur et simple des départs de feux survenus dans le secteur de Belin-Béliet.
* **Statut :** validée.

---

## DEC-004 : Qualification des feux sous indice faible par les anomalies physiques locales

* **Date :** 18 novembre 2026
* **Auteurs :** Omar HAKIK, Youssef EL HAJJI, Ayoub AZACRI
* **Question rattachée :** Q4 (Départs de feu non anticipés sous vigilance Verte ou Jaune)
* **Manque identifié :** la Météo des forêts diffuse un indice uniforme pour tout le département de la Gironde, ce qui masque les phénomènes locaux (effet de brise thermique sur le littoral atlantique, sécheresse de l'humus sur le massif dunaire).
* **Décision retenue :** `approximer`.
* **Raison métier et technique :** le pipeline isole l'ensemble des feux déclarés lors des journées classées Vert ou Jaune dans la BDIFF. Il effectue une jointure spatio-temporelle avec les stations horaires environnantes pour identifier si une anomalie locale non captée par la prévision globale (rafales soudaines `FXY`, chute brutale de l'humidité relative `U` en milieu d'après-midi) explique l'éclosion.
* **Ce que la décision coûte (biais et limites) :** l'analyse n'explique que les facteurs atmosphériques ; elle ne permet pas de tracer les causes humaines imprévisibles (jets de mégots, feux de camp illégaux, travaux agricoles).
* **Statut :** validée.

---

## DEC-005 : Renoncement à la cinétique horaire fine au profit de la surface moyenne par feu

* **Date :** 18 novembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef DEKHAIL, Youssef EL HAJJI
* **Question rattachée :** Q5 (Comparaison interdépartementale et régionale du risque)
* **Manque identifié :** la BDIFF ne consigne que l'heure de la première alerte et la surface totale finale calcinée. L'heure de maîtrise, l'heure d'extinction définitive et le taux d'expansion horaire du feu (en ha/h) ne figurent dans aucun fichier Open Data.
* **Décision retenue :** `renoncer` (avec reformulation méthodologique).
* **Raison métier et technique :** reconstituer la cinétique horaire nécessiterait les mains courantes d'intervention confidentielles du CTA-CODIS (déploiement minute par minute des groupes d'attaque feux de forêt). Nous renonçons formellement à calculer la vitesse d'avancée du front de flamme. Nous reformulons la question sur un indicateur macroscopique disponible : la surface moyenne finale détruite par feu (`surface_totale_brulee_ha / nb_feux`), comparée entre la Gironde, les Landes (40), le Lot-et-Garonne (47) et un panel méditerranéen de référence (13, 83, 34).
* **Ce que la décision coûte (biais et limites) :** la surface finale ne mesure pas uniquement la vitesse brute de propagation du combustible, mais dépend également du délai de présentation et de la puissance des moyens de secours engagés sur les lieux.
* **Statut :** validée.

---

## DEC-006 : Exploitation directe des timestamps BDIFF et paramétrage du coût SDIS

* **Date :** 18 novembre 2026
* **Auteurs :** Ayoub AZACRI, Youssef EL HAJJI
* **Question rattachée :** Q6 (Répartition horaire et hebdomadaire pour les astreintes pompiers)
* **Manque identifié :** les coûts financiers internes du SDIS 33 (indemnités des gardes postées, carburant des véhicules de surveillance) sont absents des données publiques.
* **Décision retenue :** `complet` sur les données d'éclosion, `approximer` sur la dimension financière.
* **Raison métier et technique :** la BDIFF fournit une complétude totale sur l'horodatage (`date_premiere_alerte`, `heure_alerte`). L'extraction directe du jour de la semaine et des créneaux de 2 heures permet de répondre à 100% au dimensionnement opérationnel des vacations. Pour la valorisation budgétaire, le modèle intègre une variable paramétrable (coût moyen estimé d'une journée de mobilisation renforcée, renseigné par le contrôleur de gestion du SDIS 33).
* **Ce que la décision coûte (biais et limites) :** l'heure d'alerte enregistrée est celle du premier appel au 18/112, avec une latence potentielle de quelques minutes par rapport au départ de feu réel. Le chiffrage budgétaire est un modèle de simulation et non une comptabilité analytique réelle.
* **Statut :** validée.

---

## DEC-007 : Trajectoire pluriannuelle officielle (2024-2025) et dynamique estivale pour la version v1

* **Date :** 21 novembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef EL HAJJI, Youssef DEKHAIL
* **Question rattachée :** Q4 (Variabilité pluriannuelle et audit de l'entrepôt DuckDB)
* **Manque identifié :** le premier export de la BDIFF ne contenait que l'année 2025. Une barre unique étiquetée « Variabilité annuelle » n'offrait aucune comparaison décisionnelle pour le SDIS 33. Remonter avant 2024 introduisait des données manquantes car la Météo des forêts a été inaugurée en 2024.
* **Décision retenue :** `intégrer` l'historique 2024 de la BDIFF pour calibrer le benchmark annuel sur l'ère officielle de la Météo des forêts (2024-2025), couplé à la dynamique mensuelle de l'été 2025.
* **Raison métier et technique :**
  1. Homogénéité des sources : 2024 et 2025 disposent simultanément des alertes quotidiennes réelles de la Météo des forêts, des relevés horaires des 31 stations météo et des déclarations BDIFF.
  2. Zéro seuil approximé : élimine le besoin d'appliquer un proxy physique artificiel sur les années antérieures à 2024.
  3. Valeur opérationnelle démontrée : met en lumière le contraste majeur entre l'été humide 2024 (29 feux, 13,4 ha brûlés) et la campagne sévère 2025 (525 feux, 231,4 ha brûlés), prouvant aux pompiers la forte variabilité interannuelle du risque girondin.
  4. Double lecture temporelle : l'onglet 4 offre à la fois la trajectoire pluriannuelle (2024 vs 2025) et le profil infra-annuel montrant la concentration sur le mois d'août (60,1% des surfaces estivales).
* **Ce que la décision coûte (biais et limites) :** la comparaison porte sur deux exercices consolidés (2024 et 2025). Le millésime 2026 sera intégré au fil de l'eau dès sa clôture administrative par le ministère.
* **Statut :** validée.

---

## DEC-008 : Périmètre ciblé des filtres opérationnels sur l'analyse spatiale (Version v1)

* **Date :** 21 novembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef EL HAJJI, Youssef DEKHAIL
* **Question rattachée :** Interactivité utilisateur et restitution Streamlit (Couche 6)
* **Manque identifié :** risque d'ambiguïté sur la portée des sélecteurs de la barre latérale (`Zone de massif` et `Interface forêt-habitat WUI`) : doivent-ils impacter l'ensemble des 4 onglets ou cibler l'onglet spatial ?
* **Décision retenue :** `cibler` les filtres interactifs de la barre latérale sur l'Onglet 2 (Vulnérabilité territoriale) pour la version v1, tout en maintenant les Onglets 1, 3 et 4 au niveau départemental. Conserver l'évolutivité vers un filtrage multi-onglets pour les versions ultérieures (v2+).
* **Raison métier et technique :**
  1. Respect du grain officiel Météo-France : la *Météo des forêts* (KPI 1) est émise à l'échelle départementale indivisible (Gironde - 33). Filtrer artificiellement la vigilance par massif générerait des faux positifs fallacieux (jour orange sans feu dans le Médoc mais avec un feu dans les Landes de Gascogne).
  2. Pilotage stratégique du CTA-CODIS : les vacations de garde (KPI 3) et le bilan pluriannuel (KPI 4) répondent à un besoin de cadrage départemental global pour la direction des secours.
  3. Clarté ergonomique : une mention explicative sous les sélecteurs guide l'utilisateur sans surcharge cognitive.
  4. Approche par versions successives : le modèle en étoile DuckDB conserve l'intégralité des dimensions communales (`code_insee`, `zone_massif`, `statut_wui`) dans la table de faits, permettant d'activer le filtrage croisé sur les créneaux horaires (KPI 3) ou le bilan (KPI 4) dans une future version si le SDIS 33 en exprime le besoin.
* **Ce que la décision coûte (biais et limites) :** les graphiques horaires et pluriannuels restent pour l'instant agrégés sur toute la Gironde. L'extension interactive par massif sur ces onglets est documentée pour la feuille de route v2+.
* **Statut :** validée.

---

## DEC-009 : Fenêtre historique retenue, statut du bruit inter-annuel et statistiques robustes (Séance 3)

* **Date :** 7 décembre 2026
* **Auteurs :** Ayoub AZACRI, Youssef DEKHAIL, Youssef EL HAJJI, Omar HAKIK
* **Question rattachée :** Mesure des indicateurs KPI (`kpi/02_fiches_indicateurs.md` et `kpi/01_diagnostic_objectifs.md`)
* **Manque identifié :** la fiche v0 annonçait une faisabilité sur un échantillon de 10 feux de 2022 alors que la Météo des forêts ne couvre que `2024-2025`, n'affichait pas l'effectif `N` derrière les pourcentages ni la médiane des surfaces, et la vue `gold.v_kpi_vigilance` comptait par erreur les `14` jours d'alerte de l'été `2026` (sans feux BDIFF chargés), gonflant artificiellement les fausses alertes à `84,21 %` (`16/19`).
* **Décision retenue :** `corriger` la vue `gold.v_kpi_vigilance` pour restreindre `gold.dim_meteo` aux années effectivement présentes dans `gold.fait_feux` (`2024-2025`, ramenant les fausses alertes à `2/5 = 40,0 %` pour `N = 3` Orange et `40/55 = 72,73 %` pour `N = 2` Jaune), afficher systématiquement `N` et la médiane (`0,030 ha` vs moyenne `0,441 ha` en 2025), et déclarer le bruit inter-annuel du KPI 1 **non estimable de façon robuste** sur seulement 2 étés (`0` feu `> 5 ha` en 2024, `5` en 2025).
* **Raison métier et technique :**
  1. Un taux de `80,0 %` calculé sur `N = 5` feux (`4/5`) change de 20 points pour un seul incendie ; afficher `N` évite toute sur-interprétation.
  2. La moyenne est tirée 15 fois au-dessus de la médiane par quelques feux majeurs (jusqu'à `26,3 ha`).
  3. Avec seulement 2 étés de Météo des forêts disponibles, on ne peut pas séparer statistiquement tendance et bruit ; l'intégration de l'archive BDIFF longue (`2006-2026`) est planifiée avant la saison 2027 pour estimer le bruit de fond des surfaces médianes.
* **Ce que la décision coûte (biais et limites) :** les seuils cibles actuels (`<= 15 %` de feux non anticipés, `<= 35 %` de fausses alertes) restent des plafonds opérationnels commanditaires en attente d'une 3e campagne Météo des forêts (`2026`) pour un calibrage statistique du bruit.
* **Statut :** validée.

---

## DEC-010 : Groupe de comparaison ex-ante pour le plan d'attribution 2027 (`kpi/03_attribution.md`)

* **Date :** 7 décembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef DEKHAIL, Youssef EL HAJJI
* **Question rattachée :** Attribution causale post-déploiement (`kpi/03_attribution.md`)
* **Manque identifié :** sans territoire témoin défini avant déploiement, une baisse des surfaces brûlées en Gironde en 2027 pourrait provenir d'un été plus humide et non du dispositif SDIS 33.
* **Décision retenue :** `figer` en amont un groupe de comparaison composé des **Landes (`40`)** en comparateur principal (même Massif des Landes de Gascogne en pin maritime et même dynamique `2024-2025` : `17 -> 192` feux estivaux, `5` feux `> 5 ha` en 2025), complété par la **Dordogne (`24`)** (`7 -> 252` feux) et le **Lot-et-Garonne (`47`)** en analyse de sensibilité, avec lecture par différence de différences sur `BDIFF` et `Météo des forêts`.
* **Raison métier et technique :**
  1. Comparabilité vérifiée sur `bronze.raw_bdiff` (`22 508` lignes nationales) : même région Nouvelle-Aquitaine, même climat atlantique et même rebond entre 2024 et 2025.
  2. Mêmes sources officielles, mêmes dates (`1er juin - 30 septembre`) et mêmes définitions opérationnelles.
  3. Choix commité avant la saison 2027 pour interdire toute sélection opportuniste après coup.
* **Ce que la décision coûte (biais et limites) :** un événement météo très localisé ou l'adoption d'un outil similaire par un département témoin en 2027 imposerait d'ajuster le panier témoin avec une nouvelle entrée au journal des décisions.
* **Statut :** validée.

---

## DEC-011 : Report de la mesure disponibilité `< 3 min` (Objectif SMART 3) et couplage horaire au Rang 1

* **Date :** 8 décembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef DEKHAIL, Youssef EL HAJJI
* **Question rattachée :** Priorisation des objectifs et dimensionnement horaire (`kpi/04_classement_et_roi.md`, `kpi/01_diagnostic_objectifs.md`)
* **Manque identifié :** les mains courantes internes d'astreinte du SDIS 33 ne sont pas publiques, ce qui empêche de mesurer directement la disponibilité `< 3 min` avant déploiement.
* **Décision retenue :** `reporter` la mesure directe de disponibilité `< 3 min` au déploiement 2027, tout en couplant immédiatement le volet horaire (décalage des gardes sur `12h-20h` toute la semaine) au Rang 1 sans surcoût matériel, et en pilotant la demande horaire via le proxy public `gold.v_kpi_horaires` (`75,5 %` des surfaces sur `14h-18h UTC` sur 10 ans) et `gold.v_kpi_semaine_weekend`.
* **Ce que la décision coûte (biais et limites) :** impossibilité de vérifier la disponibilité réelle en minutes avant connexion aux données internes RH/astreintes du SDIS 33.
* **Statut :** validée.

---

## DEC-012 : Report en phase 2 (`2028+`) de l'objectif d'attaque initiale `< 10 min` (Objectif SMART 2)

* **Date :** 8 décembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef DEKHAIL, Youssef EL HAJJI
* **Question rattachée :** Priorisation des objectifs (`kpi/04_classement_et_roi.md`, `kpi/02_fiches_indicateurs.md`)
* **Manque identifié :** le champ `heure_premiere_intervention` est absent de la BDIFF publique et la couche IGN BD Forêt V2 date de `2012-2015`.
* **Décision retenue :** `reporter` le guidage dynamique des patrouilles visant une attaque `< 10 min` en phase 2 (`2028+`), après ouverture du lien interne CTA-CODIS, et maintenir un suivi transitoire sur le proxy public `< 1 ha` et `gold.v_kpi_massifs`.
* **Ce que la décision coûte (biais et limites) :** maintien d'un risque de délais élevés sur les parcelles isolées tant que les horodatages d'arrivée des engins ne sont pas branchés.
* **Statut :** validée.

---

## DEC-013 : Validation croisée Copernicus ERA5 FWI vs Météo des forêts et extension BDIFF 10 ans (`2016-2025`)

* **Date :** 8 décembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef DEKHAIL, Youssef EL HAJJI
* **Question rattachée :** Mesure du bruit inter-annuel sur série longue (`kpi/02_fiches_indicateurs.md`, `kpi/05_decisions_et_glossaire.md`, Issue `#72`)
* **Manque identifié :** 2 étés de Météo des forêts (`2024-2025`) ne permettaient pas d'estimer le bruit inter-annuel ni de calibrer statistiquement les seuils d'alerte (`DEC-009`).
* **Décision retenue :** `intégrer` l'archive BDIFF 10 ans (`2016-2025`, `27 444` feux de forêt nationaux dont `1 380` en Gironde) et la réanalyse journalière **Copernicus ERA5** avec calcul officiel du **Canadian FWI (Van Wagner 1987)** (`3 653` jours en Gironde, `silver.copernicus_fwi_jour`), après validation croisée sur les `240` jours d'été communs `2024-2025` (`src/analytics/validate_copernicus_vs_mdf.py`). Retenir **Copernicus ERA5 FWI** comme définition officielle de dangerosité pour les séries longues 10 ans (`gold.v_kpi_vigilance_10y`), tout en conservant `gold.v_kpi_vigilance` sur `2024-2025` pour l'audit réglementaire Météo des forêts.
* **Preuves chiffrées (`2024-2025` et `2016-2025`) :**
  1. Concordance météo Copernicus ERA5 vs 31 stations Météo-France (`240` jours) : `r = 0,995` (`MAE = 0,51 °C`) sur `Tmax`, `r = 0,966` (`MAE = 3,38 pts`) sur `RHmin`, `r = 0,874` (`MAE = 3,80 km/h`) sur `WindMax`.
  2. Concordance danger Copernicus FWI vs Météo des forêts : `r = 0,720` (FWI médian `11,22` Vert, `39,53` Jaune, `46,31` Orange). Sur `2024-2025`, `FWI >= 38,0` anticipe `4/4` feux `> 5 ha` (`0 %` ratés) en `34` jours d'alerte (`61,8 %` fausses alertes) contre `55` jours (`76,4 %`) pour MDF Jaune.
  3. Bruit 10 étés (`2016-2025`, `N = 1 003` feux d'été, `39` feux `> 5 ha`) : `100,3 ± 55,0` feux/été, `3,9 ± 5,0` feux `> 5 ha`/été, surface médiane `94,8 ha`, fausses alertes FWI High+ `79,4 % ± 8,2 pts`. Seuil calibré `FWI >= 30,0` : `12,8 %` (`5/39`) feux `> 5 ha` ratés.
* **Ce que la décision coûte (biais et limites) :** le FWI est calculé sur le centroïde forestier de la Gironde (`44.74, -0.68`) à partir des variables journalières ERA5 (`Tmax`, `RHmin`, `WindMax`, `Rain`) plutôt qu'à partir d'une grille NetCDF multi-points ; l'accord `r = 0,995` sur `Tmax` et `r = 0,720` sur MDF confirme néanmoins sa solidité opérationnelle.
* **Statut :** validée.

---

## DEC-014 : Table de jointure géographique officielle (`geo.api.gouv.fr`, `code_insee <-> lat/lon`) et rattachement au plus proche voisin

* **Date :** 9 décembre 2026
* **Auteurs :** Ayoub AZACRI, Omar HAKIK, Youssef DEKHAIL, Youssef EL HAJJI
* **Question rattachée :** Jointure spatiale entre BDIFF (`code_insee`) et sources géolocalisées (`Copernicus ERA5`, `31` stations Météo-France, Issue `#79`)
* **Manque identifié :** la BDIFF fournit `code_insee` sans coordonnées GPS, tandis que Copernicus et les stations météo fournissent `latitude / longitude` sans `code_insee`. Les feux sans station communale retombaient auparavant sur Bordeaux-Mérignac (`33281001`).
* **Décision retenue :** `intégrer` la table de pont officielle `geo.api.gouv.fr` (`534` communes de Gironde, `bronze.raw_communes_geo` -> `silver.communes_geo_clean`), enrichir `gold.dim_communes` avec `latitude`, `longitude` et `distance_copernicus_km`, rattacher chaque feu dans `gold.fait_feux` à sa **station Météo-France géographiquement la plus proche** (`30` stations distinctes reliées au lieu d'un repli unique), et afficher la carte GPS des communes sinistrées dans l'Onglet 2 de Streamlit (`dataviz/tabs/tab_massifs.py`).
* **Ce que la décision coûte (biais et limites) :** utilisation du centroïde officiel de chaque commune plutôt que de son polygone complet, ce qui reste largement suffisant pour le rattachement météo et la maille ERA5 (~25 km).
* **Statut :** validée.



