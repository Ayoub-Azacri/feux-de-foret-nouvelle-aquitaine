# Diagnostic territorial et objectifs SMART (SDIS 33)

* **Commanditaire :** Direction départementale du SDIS 33 (Gironde, Nouvelle-Aquitaine)
* **Cadre académique :** HETIC Master MD5 · Module UE01.B Définition des KPI et DataViz décisionnelle
* **Enseignante :** Marine PROST
* **Certification :** Titre RNCP 36209 Niveau 7 (Compétence CC2.1)
* **Auteur :** Ayoub AZACRI (Chef de projet)
* **Ticket associé :** Issue [#40](https://github.com/Ayoub-Azacri/feux-de-foret-nouvelle-aquitaine/issues/40)
* **Branche dédiée :** `feature/kpi-objectifs-smart`
* **Relecteur officiel :** Youssef DEKHAIL (`@Narodk1`, Responsable architecture & pipeline)

---

## 1. Diagnostic de situation territoriale et retour d'expérience (2022-2026)

### Tableau des quatre niveaux du diagnostic (Stratégie, Enjeu, Objectif, Action)

| Niveau | Formulation SDIS 33 | Statut | Justification (source ou analyse) |
| :--- | :--- | :---: | :--- |
| **Stratégie** | Protéger durablement le massif forestier girondin et les populations tout en maîtrisant l'usure des sapeurs-pompiers volontaires et le budget public avant la saison 2027. | **Établi** | E-mail de commande de la direction du SDIS 33 (`docs/specification.md`, section 1) et bilan BDIFF 2022 (`> 30 000 ha` brûlés). |
| **Enjeu** | L'indice départemental Météo des forêts laisse passer `4/5` (`80,0 %`) des feux majeurs (`> 5 ha`) sous vigilance basse, tandis qu'abaisser le seuil en Jaune fait exploser les fausses alertes à `40/55` (`72,73 %`), épuisant les volontaires (`~368 €/jour/camion`). | **Établi** | Mesuré sur `feux_foret_nouvelle_aquitaine.duckdb` (`2024-2025`, `N = 446` feux estivaux) et barème légal SPV (`8,77 € - 13,21 €/h`). |
| **Objectif** | Ramener le taux de feux `> 5 ha` non anticipés de `80,0 % (4/5)` à `<= 15 %` tout en plafonnant les fausses alertes de `40,0 % (2/5)` à `<= 35 %`, et recaler les gardes sur `12h-20h` dès juin 2027. | **Supposé** | Cibles opérationnelles de pilotage fixées avec le commanditaire ; à valider statistiquement après déploiement 2027 (`kpi/03_attribution.md`). |
| **Action** | Déployer le tableau de bord Streamlit connecté aux 6 vues Gold DuckDB pour l'arbitrage quotidien de 06h00, croiser la vigilance J+1 avec les stations locales, et décaler les gardes postées sur `12h-20h`. | **Supposé** | Recommandation non encore déployée sur le terrain ; rentabilité et sensibilité chiffrées dans `kpi/04_classement_et_roi.md`. |

### Hypothèse stratégique centrale et verdict

* **Pièce qui la fonde :** Sur les étés `2024-2025` (`gold.v_kpi_vigilance`, `N = 446` feux estivaux), `4` des `5` feux `> 5 ha` (`80,0 %`) ont éclos sous vigilance Vert/Jaune, alors que `59,0 %` des surfaces brûlées (`144,4 ha / 244,8 ha`) se concentrent sur `14h-18h UTC` (`gold.v_kpi_horaires`, `N = 554`).
* **Critère de confirmation ou d'infirmation :** L'hypothèse est confirmée si un simple abaissement du seuil départemental échoue (fausses alertes `> 35 %`) tandis qu'un ciblage horaire (`12h-20h`) et local couvre la majorité des surfaces brûlées ; elle serait infirmée si la vigilance Jaune générait `<= 35 %` de fausses alertes ou si les feux étaient répartis uniformément sur 24h.
* **Verdict :** **Confirmée sur les données `2024-2025`** (passer au seuil Jaune monte les fausses alertes à `40/55 = 72,73 %`, et `14h-18h UTC` concentre `59,0 %` des surfaces), avec une limite assumée sur la profondeur temporelle (`2` étés Météo des forêts, `DEC-009`).

### Limites du diagnostic

1. Profondeur temporelle limitée à 2 étés communs (`2024-2025`) pour la Météo des forêts (`N = 5` feux `> 5 ha`), ce qui interdit d'estimer un bruit inter-annuel robuste sur le KPI 1 avant l'ajout de `2026` et d'un historique BDIFF long (`DEC-009`).
2. Absence de comptabilité analytique interne du SDIS 33 (compensée par le barème légal SPV `8,77 € - 13,21 €/h` et l'hypothèse mixte `11,50 €/h`, `DEC-006`).
3. Absence d'heure de première intervention dans BDIFF et absence de mains courantes d'astreinte publiques (imposant des proxies documentés dans `kpi/02_fiches_indicateurs.md` et le report des objectifs dépendants dans `kpi/04_classement_et_roi.md`).

### Le contexte du massif girondin et le double niveau de comparaison
Le département de la Gironde (SDIS 33) abrite près de 500 000 hectares de forêt, constitués à plus de 70 % de pin maritime en monoculture intensive au sein du massif des Landes de Gascogne. Ce combustible végétal présente une inflammabilité thermique et une combustibilité exceptionnelles lors des vagues de chaleur estivales.

Conformément à la commande du Directeur départemental du SDIS 33, le diagnostic positionne la Gironde selon un double niveau de référence :
1. **Échelle régionale (Nouvelle-Aquitaine) :** La Gironde concentre à elle seule plus de 65 % des surfaces détruites par le feu en Nouvelle-Aquitaine lors des années de canicule, très loin devant les Landes (40) ou la Dordogne (24).
2. **Échelle nationale (France entière) :** Si l'arc méditerranéen (PACA, Corse, Occitanie) enregistre le plus grand nombre d'éclosions annuelles, la Gironde se caractérise par des méga-feux d'une gravité surfacique extrême : en 2022, 50 % des surfaces brûlées sur l'ensemble du territoire français l'ont été sur le seul département de la Gironde.

### Le traumatisme opérationnel de la saison 2022
La saison estivale 2022 a constitué une rupture d'échelle historique :
* Plus de 30 000 hectares de massifs ont été réduits en cendres lors des deux méga-feux simultanés de Landiras (environ 20 000 ha) et de La Teste-de-Buch (environ 7 000 ha).
* Plus de 36 000 riverains et touristes ont dû être évacués en urgence sous un dôme de chaleur dépassant les 42°C et des sautes de feu imprévisibles de plusieurs centaines de mètres.
* Le SDIS 33 a mobilisé l'intégralité de ses effectifs permanents, complétés par des colonnes de renfort extra-départementales et la flotte aérienne nationale (Canadair et Dash).

### Identification des 4 dysfonctionnements majeurs
L'analyse croisée des retours d'expérience du SDIS 33, des archives Météo-France et de la BDIFF met en lumière 4 limites structurelles :

1. **Défaillance de l'indice de vigilance prévisionnel :**  
   L'indice Météo des forêts actuel (calculé à l'échelle départementale globale) ne reflète pas les disparités micro-climatiques locales. Plusieurs départs de feux destructeurs (> 5 ha) ont éclos lors de journées classées sous vigilance basse (Vert ou Jaune). À l'inverse, des alertes de niveau Orange n'ont parfois donné lieu à aucun départ, créant un risque de démobilisation psychologique des équipes.
2. **Latence de l'attaque initiale sur parcelles isolées :**  
   En 2022, le délai moyen entre l'appel au 18/112 et l'arrivée du premier engin porteur d'eau (CCF) a atteint 18 minutes sur les secteurs reculés du Sud-Gironde. Or, la doctrine opérationnelle fixe le seuil critique d'extinction facile avant que le feu ne dépasse le premier hectare à moins de 10 minutes.
3. **Sollicitation asymétrique et dimensionnement horaire des astreintes :**  
   L'analyse réelle sur la couche Gold (`gold.v_kpi_horaires`, `N = 554` feux 2024-2025) montre que la plage horaire 14h00-18h00 UTC concentre **50,5 % des départs de feux (`280/554`) et 59,0 % des surfaces brûlées (`144,4 ha / 244,8 ha`)**, lorsque la température est maximale, l'humidité minimale et les brises thermiques actives. Le maintien d'astreintes rigides de 8h00 à 12h00 mobilise inutilement du budget hors du pic de danger.
4. **Risque de sur-réaction et loi de Goodhart :**  
   Face au traumatisme de 2022, la tentation du commandement serait d'abaisser tous les seuils d'alerte pour mobiliser les casernes en permanence. Cette sur-réaction ferait exploser le taux de fausses alertes, épuiserait les sapeurs-pompiers volontaires dès la mi-juillet et grèverait le budget de fonctionnement du SDIS.

---

## 2. Les 3 objectifs SMART opérationnels pour la saison 2027

Pour répondre au mandat du directeur départemental du SDIS 33, nous formalisons 3 objectifs SMART opérationnels. Chaque objectif est mesurable dans nos futures tables DuckDB et couplé à un garde-fou contre les effets pervers.

### Objectif SMART 1 : Fiabilisation de l'alerte précoce et calibrage du seuil critique (Questions Q2 et Q4)

* **Formulation 1 (Action, pas un objectif) :** Créer un tableau de bord Streamlit et croiser la Météo des forêts avec les stations météo locales chaque matin à 06h00.
* **Formulation 2 (Objectif non SMART) :** Mieux anticiper les gros feux de forêt en Gironde sans déclencher trop de fausses alertes.
* **Formulation 3 (Objectif SMART complet) :** Ramener le taux de feux majeurs (`> 5 ha`) non anticipés de `80,0 % (4/5)` à `<= 15 %` entre le 1er juin et le 30 septembre 2027, sous la condition stricte de maintenir les fausses alertes sous `35 %` (contre `40,0 %` soit `2/5` en Orange et `72,73 %` soit `40/55` en Jaune sur `2024-2025`).
* **Justification chiffrée des cibles (le « parce que » issu des données 10 ans) :** Nous visons `<= 15 %` de gros feux ratés **parce que** sur 10 étés réels en Gironde (`2016-2025`, `39` feux de forêt `> 5 ha`), le seuil calibré `FWI >= 30` seul atteint déjà **`12,8 %` (`5/39`)**. Nous visons `<= 35 %` de fausses alertes **parce que** l'ajout du filtre local vent (`> 30 km/h`) + humidité (`< 30 %`) élimine les journées chaudes sans vent où l'indice seul déclencherait une garde inutile.
* **Décision permise :** Calibrer le seuil de déclenchement du dispositif renforcé et valider l'ajout d'un correcteur physique local (vent/humidité) avant mai 2027.

* **S (Spécifique) :** Calibrer un seuil de vigilance renforcée adapté à la Gironde pour éliminer les départs de feux significatifs (> 5 ha) survenus par surprise sous vigilance annoncée basse (Vert ou Jaune).
* **M (Mesurable) :** Réduire le **Taux de feux non anticipés** de **80,0 % (`4/5` feux `> 5 ha` mesurés sur les étés 2024-2025, `N = 446` feux estivaux)** à moins de **15 %** sur la campagne estivale active (du 1er juin au 30 septembre 2027).  
  *Garde-fou obligatoire (Loi de Goodhart) :* Ramener le **Taux de fausses alertes** de **40,0 % (`2/5` jours en vigilance Orange/Rouge sur les étés 2024-2025 sans feu `> 1 ha`)** sous le plafond strict de **35 %** pour éviter l'épuisement des effectifs et la sur-mobilisation budgétaire.
* **A (Atteignable) :** Réalisable par le croisement prédictif à J+1 (`niveau_j1`) avec un correcteur d'anomalie physique locale (rafales de vent > 30 km/h et hygrométrie < 30 % issues des 31 stations terrestres).
* **R (Réaliste) :** Mesuré et audité par requête SQL sur la période officielle commune 2024-2025 (`DEC-007`), avec sensibilité `N = 3` vs `N = 2` documentée dans `kpi/02_fiches_indicateurs.md` et plan d'attribution ex-ante dans `kpi/03_attribution.md`.
* **T (Temporel) :** Algorithme de calcul opérationnel et intégré au tableau de bord d'aide à la décision avant le 15 juin 2027.

### Objectif SMART 2 : Optimisation spatiale du prépositionnement préventif (Questions Q1 et Q5, reporté en phase 2, voir `kpi/04_classement_et_roi.md`)

* **Formulation 1 (Action, pas un objectif) :** Envoyer des patrouilles mobiles DFCI sur les communes riches en pin maritime dès 11h00.
* **Formulation 2 (Objectif non SMART) :** Arriver plus vite sur les départs de feu dans les massifs résineux.
* **Formulation 3 (Objectif SMART complet) :** Atteindre un temps d'attaque initiale `< 10 min` sur `85 %` des départs en zone résineuse (`> 60 %` de pin maritime) sur l'été 2027, sans dépasser `20 min` hors massif (situation de référence mesurée sur proxy BDIFF faute d'horodatage d'arrivée : `72,0 %` soit `18/25` en 2024 et `88,4 %` soit `372/421` en 2025 contenus `< 1 ha`).
* **Décision permise :** Arbitrer l'implantation des patrouilles forestières par massif une fois les délais CTA-CODIS branchés.

* **S (Spécifique) :** Concentrer les patrouilles de surveillance DFCI et les groupes d'intervention feux de forêt (GIFF) sur les communes concentrant 80 % du combustible résineux le plus inflammable.
* **M (Mesurable) :** Atteindre un **temps d'attaque initiale inférieur à 10 minutes sur 85 % des départs de feux** en zone rouge résineuse (communes où le taux de pin maritime de la BD Forêt V2 dépasse 60 %), contre une moyenne de 18 minutes constatée en 2022.  
  *Garde-fou obligatoire :* Maintenir un plafond de latence maximale de 20 minutes sur 100 % des communes périurbaines et viticoles du département pour éviter tout délaissement territorial.
* **A (Atteignable) :** Positionnement dynamique des patrouilles mobiles de surveillance à des carrefours forestiers stratégiques dès 11h00 du matin les jours à risque.
* **R (Réaliste) :** Respecte les effectifs de garde disponibles au SDIS 33 sans surcoût d'acquisition d'engins supplémentaires.
* **T (Temporel) :** Déploiement cartographique effectif dès le 15 juin 2027.

### Objectif SMART 3 : Dimensionnement horaire des astreintes et maîtrise budgétaire (Question Q6, couplé au Rang 1 sur le volet horaire, mesure `< 3 min` reportée)

* **Formulation 1 (Action, pas un objectif) :** Décaler les horaires de garde postée de `08h-16h` vers `12h-20h` les jours à risque.
* **Formulation 2 (Objectif non SMART) :** Aligner les équipes de garde sur les heures les plus chaudes de la journée.
* **Formulation 3 (Objectif SMART complet) :** Sécuriser une disponibilité opérationnelle `< 3 min` supérieure à `90 %` sur `14h-18h UTC` les jours Orange/Rouge de juillet-août 2027, en plafonnant les heures supplémentaires hors pic sous `15 %` (situation de référence mesurée sur proxy `gold.v_kpi_horaires` : `50,5 %` des départs soit `280/554` et `59,0 %` des surfaces soit `144,4 ha` sur `14h-18h UTC`).
* **Décision permise :** Réallouer les vacations de garde postée sur `12h-20h` à effectif constant avant la saison 2027.

* **S (Spécifique) :** Réaligner les plannings de garde postée des sapeurs-pompiers professionnels et volontaires sur le créneau horaire d'aléa thermique maximal.
* **M (Mesurable) :** Sécuriser un **taux de disponibilité opérationnelle immédiate supérieur à 90 %** (engins prêts à partir en moins de 3 minutes) sur la plage horaire critique 14h00-18h00 UTC lors des journées classées Orange ou Rouge.  
  *Garde-fou budgétaire :* Plafonner les heures supplémentaires hors de ce créneau critique sous 15 % du volume total des astreintes estivales, en se basant sur le coût moyen forfaitaire d'une vacation de garde postée (~120 à 150 € par équipier pour 8h).
* **A (Atteignable) :** Décalage des vacations classiques 8h00-16h00 vers des vacations modulées 12h00-20h00 lors des journées d'alerte.
* **R (Réaliste) :** Compatible avec les accords locaux d'aménagement du temps de travail du SDIS 33 et les conventions employeurs des pompiers volontaires.
* **T (Temporel) :** Évaluation hebdomadaire continue sur les mois de juillet et août 2027.

---

## 3. Matrice d'utilité et de test des hypothèses (Conforme Slide 5 du Cours 4)

Chaque hypothèse sous-jacente à nos objectifs SMART est formellement auditée selon les 3 filtres d'utilité exigés par Marine Prost :
1. *Si l'hypothèse est vraie / fausse, que fait le SDIS différemment ?*
2. *La variable est-elle connue avant la décision (Causalité temporelle ex-ante stricte) ?*
3. *Apporte-t-elle quelque chose que l'indice Météo des forêts seul ne dit pas déjà ?*

| Question analytique | Hypothèse testée | 1. Décision si Vraie vs si Fausse | 2. Causalité temporelle ex-ante (Connue avant ?) | 3. Apport par rapport à l'indice Météo seul |
| :--- | :--- | :--- | :--- | :--- |
| **Q1 (Massifs prioritaires)** | 80 % des surfaces détruites se concentrent sur moins de 20 % des communes à fort taux de résineux (> 60 %). | **Si vraie :** Prépositionner les engins lourds au cœur des massifs sud.<br>**Si fausse :** Répartir uniformément les camions sur tout le département. | **Oui :** Le taux de résineux (BD Forêt V2) est statique et connu avant la saison. | L'indice Météo-France ignore l'essence des arbres ; la BD Forêt apporte la masse réelle de combustible au sol. |
| **Q2 (Fiabilité vigilance)** | L'indice départemental sous-estime le danger lors des journées à vent sec localisé (rafales > 30 km/h et $U < 30\%$). | **Si vraie :** Abaisser le seuil d'alerte dès que le vent dépasse 30 km/h.<br>**Si fausse :** Conserver les seuils nationaux sans modification. | **Oui :** Les prévisions de vent et d'humidité à J+1 et J+2 sont disponibles dès 17h00 la veille. | L'indice départemental moyenne les valeurs ; les stations terrestres isolent les couloirs de vent locaux. |
| **Q4 (Départs sous vigilance basse)** | Les feux survenus sous indice Vert/Jaune résultent de micro-climats chauds non captés par la maille départementale. | **Si vraie :** Déclencher des patrouilles légères locales sur alertes de stations.<br>**Si fausse :** Revoir l'origine humaine des éclosions (malveillance, mégots). | **Oui :** Les mesures des 31 stations terrestres sont relevées en temps réel heure par heure. | Corrige l'effet de lissage spatial de l'indice national Météo des forêts. |
| **Q5 (Gravité et surface)** | Une attaque initiale sous 10 minutes maintient 85 % des feux sous le seuil critique de 1 hectare. | **Si vraie :** Privilégier les patrouilles roulantes en forêt plutôt que l'attente en caserne.<br>**Si fausse :** Maintenir les équipages au centre de secours. | **Oui :** La localisation des pistes DFCI et des points d'eau est cartographiée en amont. | La BDIFF permet de corréler le délai d'intervention initial avec la surface finale détruite. |
| **Q6 (Ventilation horaire)** | La plage 14h00-18h00 UTC concentre la majorité des surfaces brûlées sous l'effet du pic thermique (mesuré : `59,0 %` des surfaces et `50,5 %` des départs sur `N = 554` feux). | **Si vraie :** Décaler les vacations d'astreinte sur la tranche 12h00-20h00.<br>**Si fausse :** Conserver les gardes postées de jour de 8h00 à 16h00. | **Oui :** L'heure de l'astreinte est planifiée la veille pour le lendemain. | Optimise l'utilisation des deniers publics et des vacations sans surcoût budgétaire. |

---

## 4. Règles méthodologiques de robustesse et gestion des cas limites (Records 22 et 26)

* **Règle d'attribution des feux multi-jours :**  
  Un incendie majeur s'étendant sur plusieurs jours ou semaines (tel que le feu de Landiras) est **rattaché exclusivement à sa date et son heure de première alerte** (`date_premiere_alerte` dans la BDIFF). La décision de dimensionnement des secours se prend au matin du jour d'éclosion, les jours suivants relevant de la conduite de crise et de la lutte lourde.
* **Périmètre temporel estival strict :**  
  Les indicateurs sont calculés sur la période estivale active (1er juin au 30 septembre), correspondant à la publication effective de la Météo des forêts. Les feux hivernaux de débroussaillement sont formellement isolés pour ne pas introduire de myopie temporelle.
* **Filtrage des valeurs aberrantes, statistiques robustes et seuil plancher :**  
  Pour éviter que des départs de feu insignifiants (mégots étouffés, feux de poubelle de 0,001 ha) ne faussent le taux de feux non anticipés, un seuil plancher de gravité opérationnelle à **5 hectares** est appliqué au numérateur comme au dénominateur. Pour toute analyse de surface brûlée, la **médiane** (`0,030 ha` en 2024 et 2025 sur l'ensemble des feux) est systématiquement affichée à côté de la moyenne (`0,462 ha` en 2024, `0,441 ha` en 2025), ainsi que l'effectif réel `N` derrière chaque pourcentage.
* **Mesure post-déploiement et attribution :**  
  Les valeurs mesurées ci-dessus constituent la situation de référence (baseline `2024-2025`). Le protocole d'évaluation causale pour 2027 (groupe de comparaison Landes `40`, Dordogne `24`, Lot-et-Garonne `47`) est formalisé dans `kpi/03_attribution.md`.

---

## 5. Extension 10 ans (`2016-2025`), validation Copernicus ERA5 FWI et analyse semaine contre week-end (`DEC-013`)

Pour dépasser la limite des 2 étés de Météo des forêts (`2024-2025`), le pipeline a été étendu à **10 années complètes de feux de forêt BDIFF (`2016-2025`, `N = 1 380` feux de forêt en Gironde, `1 003` en été, `39` feux estivaux `> 5 ha`)** et croisé avec la réanalyse européenne **Copernicus ERA5** et l'indice canadien **FWI (Van Wagner 1987)**.

* **Validation météo (`2024-2025`, `240` jours d'été communs) :** Copernicus ERA5 concorde étroitement avec les 31 stations Météo-France de Gironde (`r = 0,995` et `MAE = 0,51 °C` sur la température maximale ; `r = 0,966` et `MAE = 3,38 pts` sur l'humidité minimale ; `r = 0,874` et `MAE = 3,80 km/h` sur le vent maximal).
* **Validation danger feu (`2024-2025`) :** le FWI Copernicus suit la montée des niveaux Météo des forêts (`r = 0,720` ; FWI médian `11,22` en Vert, `39,53` en Jaune, `46,31` en Orange). Sur les `4` feux de forêt `> 5 ha` de `2024-2025`, le seuil `FWI >= 38,0` (Very High+) anticipe `4/4` feux (`0 %` ratés) en seulement `34` jours d'alerte (`61,8 %` fausses alertes), contre `55` jours et `76,4 %` fausses alertes pour Météo des forêts Jaune.
* **Bruit inter-annuel mesuré sur 10 étés (`2016-2025`) :** `100,3` feux d'été en moyenne (`écart-type = 55,0`, `médiane = 101,0`), `3,9` feux `> 5 ha` (`écart-type = 5,0`, `médiane = 2,5`), et surface brûlée estivale médiane de `94,8 ha` (contre une moyenne de `2 992,9 ha` écrasée par la crise de 2022 à `28 685,6 ha`). Le seuil calibré `FWI >= 30,0` ramène les feux `> 5 ha` ratés à `12,8 %` (`5/39`, sous la cible `<= 15 %`) sur 10 ans.
* **Semaine contre week-end (`2016-2025`, `gold.v_kpi_semaine_weekend`) :** la fréquence quotidienne de départs est quasiment identique en semaine (`0,380` feu/jour, `991` feux, `71,81 %`) et le week-end (`0,373` feu/jour, `389` feux, `28,19 %`), tandis que `97,32 %` des surfaces brûlées (`30 941,3 ha`) ont démarré en semaine. Le SDIS 33 ne doit donc pas relâcher la garde postée d'après-midi (`14h-18h UTC`) du lundi au vendredi.
