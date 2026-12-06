# Architecture & Ergonomie du Dashboard Décisionnel SDIS 33 (Streamlit & DuckDB)

## 1. Contexte Opérationnel & Finalité
Le tableau de bord décisionnel SDIS 33 est conçu pour assister les officiers CODIS et chefs de centre (comme le Capitaine Jean-Jacques à Belin-Béliet) dans leurs arbitrages quotidiens à 06h00 du matin.
Il transforme les données brutes Météo des forêts, BDIFF, BD Forêt V2 et stations horaires en recommandations opérationnelles concrètes : pré-positionner les engins porteurs d'eau (CCF/VLHR), décaler les gardes de volontaires, et arbitrer le budget d'astreinte.

L'application repose sur Streamlit et consomme directement les vues analytiques de la couche Gold de DuckDB en lecture vectorisée ultra-rapide.

---

## 2. Les 4 Onglets Décisionnels du Dashboard

### Onglet 1 : Décision Opérationnelle & Pré-positionnement (`tab_alerting`)
* **Finalité :** Prise de décision immédiate à 06h00 (Moins de 30 secondes).
* **Indicateurs clés affichés :**
  - Niveau de vigilance Météo-France J1 (jour même) et J2 (lendemain).
  - Statut d'alerte opérationnel : OUI / NON.
  - Taux de feux non anticipés (KPI Principal) vs Cible (< 15 %).
  - Taux de fausses alertes (Garde-fou) vs Plafond (≤ 35 %).
* **Outils d'arbitrage :** Recommandation de départ pour les Camions-Citernes Feux de forêt (CCF) et Véhicules Légers Hors Route (VLHR) vers les carrefours stratégiques.

### Onglet 2 : Vulnérabilité des Massifs & Communes à Risque (`tab_massifs`)
* **Finalité :** Cibler la localisation exacte du risque sans noyer le décideur dans 535 communes.
* **Ergonomie des filtres territoriaux (DEC-008) :**
  - Sélection hiérarchique à 2 niveaux : Arrondissement (Bordeaux, Arcachon, Langon, Lesparre-Médoc, Blaye) puis communes de l'arrondissement.
  - Pré-filtrage automatique des communes vulnérables : surface boisée et taux de pin maritime > 60 % issu de la BD Forêt V2 (IGN).
* **Visualisation :** Cartographie et classement des massifs les plus exposés selon le combustible et l'historique d'éclosion.

### Onglet 3 : Plage Critique & Horaires des Gardes (`tab_horaires`)
* **Finalité :** Justifier le décalage des gardes de sapeurs-pompiers volontaires de 8h–16h vers 12h–20h.
* **Visualisation :**
  - Histogramme des heures d'éclosion initiale (00h à 23h UTC).
  - Zone critique 14h–18h UTC mise en valeur (regroupant 80 % des feux violents).
  - Suivi des dérives temporelles (ex : feux matinaux à 10h UTC).
* **Règle d'attribution :** Rattachement exclusif à la première alerte (`date_premiere_alerte`) pour éviter les décalages artificiels ou les comptages de reprises de braises.

### Onglet 4 : Bilan Pluriannuel, Matrices de Confusion & Performance (`tab_bilan`)
* **Finalité :** Évaluation de la robustesse méthodologique face à la direction du SDIS et aux exigences de gouvernance (Loi de Goodhart).
* **Indicateurs et graphiques :**
  - Matrice de confusion 2x2 complète (Vrais Positifs, Faux Positifs, Faux Négatifs, Vrais Négatifs).
  - Évolution mensuelle et pluriannuelle (saison estivale 1er juin - 30 septembre).
  - Contrôle du couple indissociable : vérification que la baisse des feux non anticipés ne s'est pas faite au prix d'une explosion des fausses alertes.

---

## 3. Données Techniques & Intégration DuckDB
* **Moteur :** DuckDB en mode mémoire / fichier local (`gold_views`).
* **Vues consommées :**
  - `vue_kpi_sdis33` (Indicateurs pré-calculés et matrices).
  - `vue_feux_enrichis` (Incendies géoréférencés avec météo et combustible).
  - `vue_meteo_journaliere` (Niveaux de vigilance et données de stations).
* **Performance :** Temps de chargement inférieur à 100 ms sur la totalité de la période 2020–2024.
