# Plan d'attribution ex-ante (Campagne estivale 2027 - SDIS 33)

* Commanditaire : Direction departementale du SDIS 33 (Gironde, Nouvelle-Aquitaine)
* Cadre : HETIC Master MD5, Module UE01.B Definition des KPI (Seance 3, Marine Prost)
* Auteur : Ayoub AZACRI (`@Ayoub-Azacri`, Chef de projet)
* Relecteurs : `@Narodk1`, `@Youssefelhajji49`, `@OmarHAKIK`
* Ticket associe : Issue `#66` (branche `feature/kpi-mesure-attribution`)

## 1. Principe directeur : ce qui se verifie et ce qui se concoit

Aucune recommandation n'a encore ete deployee sur le terrain pour la saison 2027. Ce document definit donc le **plan d'attribution** qui permettra de lire l'effet reel du dispositif apres deploiement, sans fabriquer de resultat a l'avance.

* Ce qui est verifie aujourd'hui sur `feux_foret_nouvelle_aquitaine.duckdb` : la calculabilite de chaque terme sur 100 % des donnees nettoyees (`554` feux `2024-2025`, `446` feux estivaux), la situation de reference (baseline) avec effectifs `N` et medianes, et la comparabilite historique du groupe temoin sur `bronze.raw_bdiff` (`22 508` lignes nationales).
* Ce qui est concu pour 2027 : le protocole de mesure post-deploiement, le groupe de comparaison fige en amont, la formule d'attribution et la regle de decision associee.

## 2. Action evaluee

L'action evaluee correspond au deploiement conjoint au SDIS 33 avant le `15 juin 2027` :
1. Du tableau de bord decisionnel Streamlit connecte aux 6 vues Gold DuckDB (relecture quotidienne a 06h00).
2. Du recalibrage des gardes postees sur le pic thermique `14h-18h UTC` (vacations `12h-20h` au lieu de `08h-16h`).
3. Du pre-positionnement mobile sur les massifs et communes prioritaires identifies par `gold.v_kpi_massifs` et `gold.v_kpi_communes_ranking`.

## 3. Les trois explications possibles d'une variation observee

Une correlation dans le temps ne prouve jamais une causalite. Avant d'attribuer une baisse de sinistralite ou de fausses alertes en 2027 au dispositif SDIS 33, chaque hypothese alternative est testee explicitement :

| Explication possible | Ce qu'on observerait si elle etait vraie | Comment la verifier concretement |
| :--- | :--- | :--- |
| 1. L'action a produit la variation | Les indicateurs s'ameliorent nettement en Gironde (`33`) entre la reference et `2027`, tandis que les Landes (`40`) et la Dordogne (`24`) restent stables ou se degradent sur la meme periode. | Calculer l'ecart Difference-in-Differences (`Evolution 33 - Evolution 40/24/47`) et verifier qu'il depasse le bruit historique inter-annuel. |
| 2. Autre chose a change en meme temps (contexte) | La Gironde (`33`) ET les departements voisins (`40`, `24`, `47`) baissent dans des proportions proches (ex. ete 2027 humide ou campagne nationale de prevention). | Comparer les courbes de pluie/temperature et l'evolution de `40`, `24`, `47` sur exactement les memes dates (`1er juin - 30 septembre 2027`). |
| 3. Ce n'est pas un vrai changement (bruit, mesure, hasard) | L'ecart reste dans la dispersion habituelle d'un ete a l'autre, repose sur un tres petit effectif (`N = 5` feux `> 5 ha`), ou coincide avec une rupture de taux de remplissage dans BDIFF. | Controler l'effectif `N`, comparer la variation au bruit historique long (`BDIFF 2006-2026`), et auditer la completude BDIFF via les gates Pytest avant toute conclusion. |

## 4. Choix du groupe de comparaison (defini en amont - DEC-010)

Pour eviter de confondre l'effet de notre outil avec une annee simplement plus humide (biais de contexte) ou une evolution des saisies nationales (biais de mesure), la Gironde (`33`, territoire traite) sera comparee a trois departements voisins de Nouvelle-Aquitaine non equipes de ce dispositif mais soumis aux memes regimes meteo et forets :

* Comparateur principal : **Landes (`40`)**. Meme Massif des Landes de Gascogne domine par le pin maritime, meme climat atlantique et meme saisonnalite estivale.
* Comparateurs secondaires : **Dordogne (`24`)** et **Lot-et-Garonne (`47`)**. Departements limitrophes de Nouvelle-Aquitaine exposes aux memes vagues de chaleur estivales (le Lot-et-Garonne partage la lisiere est du massif landais ; son faible effectif `N = 2` en 2024 est documente pour eviter toute sur-interpretation d'un pourcentage isole).

### Test de comparabilite historique (BDIFF `bronze.raw_bdiff`, juin a septembre)

| Territoire | Role | Ete 2024 : feux (`N`) | Ete 2024 : feux `> 5 ha` | Ete 2024 : surface totale (ha) | Ete 2024 : mediane (ha) | Ete 2025 : feux (`N`) | Ete 2025 : feux `> 5 ha` | Ete 2025 : surface totale (ha) | Ete 2025 : mediane (ha) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gironde (`33`) | Territoire traite | 25 | 0 | 11,9 | 0,100 | 421 | 5 | 213,3 | 0,050 |
| Landes (`40`) | Comparateur principal | 17 | 1 | 13,9 | 0,110 | 192 | 5 | 85,8 | 0,020 |
| Dordogne (`24`) | Comparateur secondaire | 7 | 0 | 3,0 | 0,100 | 252 | 10 | 271,3 | 0,060 |
| Lot-et-Garonne (`47`) | Comparateur secondaire | 2 | 1 | 38,0 | 18,980 | 179 | 1 | 57,8 | 0,010 |

Constat de comparabilite : la Gironde (`33`), les Landes (`40`) et la Dordogne (`24`) suivent exactement la meme dynamique climatique entre un ete 2024 tres humide (faible nombre de departs, mediane identique a `0,100-0,110 ha`) et un ete 2025 severe (forte hausse des departs et `5` feux `> 5 ha` en Gironde comme dans les Landes). Le groupe de comparaison principal (`40` + `24`, complete par `47` en analyse de sensibilite) est fige des aujourd'hui (`DEC-010`) avant toute observation des resultats 2027.

## 5. Les trois conditions de validite du protocole

1. Comparabilite : meme region Nouvelle-Aquitaine, meme regime atlantique, couverture forestiere comparable (pin maritime dominant sur `33` et `40`) et tendance climatique synchronisee sur `2024-2025`.
2. Meme periode et meme mesure : comparaison stricte sur la fenetre estivale `1er juin - 30 septembre` (`2027` vs reference equivalente), avec exactement les memes sources nationales (`BDIFF` et `Meteo des forets`), la meme regle de rattachement a la date de premiere alerte, et les memes seuils (`> 5 ha` pour les feux majeurs, `< 1 ha` pour le proxy de maitrise rapide, mediane en plus de la moyenne).
3. Definition en amont : le groupe temoin (`40`, `24`, `47`), la periode et les seuils de lecture sont ecrits et commites dans ce fichier avant la saison 2027, ce qui interdit de choisir apres coup le departement qui arrange le resultat.

## 6. Regle de lecture et formule d'attribution

Pour chaque indicateur suivi sur `BDIFF` et `Meteo des forets` (part des feux majeurs `> 5 ha` non anticipes, surface brulee mediane par feu, part des feux contenus sous `1 ha`), on applique la difference de differences :

```text
Effet attribuable = Evolution Gironde (33) - Evolution groupe de comparaison (40, 24, 47)
```

Regle de decision en fin de saison `2027` :
* L'effet est juge attribuable au dispositif uniquement si l'ecart favorable a la Gironde depasse le bruit historique inter-annuel et reste coherent face aux Landes (`40`) seules et face au panier (`40`, `24`, `47`).
* Si la Gironde baisse de `30 %` pendant que les Landes et la Dordogne baissent aussi de `30 %`, l'effet attribuable vaut `0 %` : la baisse vient du climat, pas de l'outil.
* Si un indicateur repose sur un petit effectif (par exemple `N = 5` feux `> 5 ha`), l'attribution sur les taux bruts est jugee non concluante sur une seule saison et doit etre completee par la surface mediane (`N` de plusieurs centaines de feux) et par le suivi interne des delais d'attaque (`< 10 min`) une fois branches aux mains courantes SDIS 33.

## 7. Statut du bruit historique et prerequis avant mai 2027

Sur la periode commune actuelle (`2024-2025`), l'entrepot ne dispose que de 2 etes (`0` feu `> 5 ha` en Gironde en 2024, `5` en 2025). Le bruit inter-annuel du KPI 1 (`v_kpi_vigilance`) est donc **non estimable de facon robuste** sur 2 saisons (`DEC-009`).

Avant la validation finale du plan en mai 2027 :
* Charger l'archive BDIFF longue (`2006-2026`) pour la Gironde et le groupe temoin (`40`, `24`, `47`) afin de calculer la dispersion annuelle habituelle des surfaces medianes et du volume estival sur une serie stable.
* Integrer la saison `2026` de `Meteo des forets` des sa publication pour disposer d'une 3e campagne complete avant le deploiement 2027.

## 8. Limites et facteurs confondants a surveiller en 2027

* Evenement meteorologique strictement localise (orage sec ou coup de vent sur un seul departement).
* Incendie criminel exceptionnel (incendiaire multi-departs en Gironde ou dans les Landes) faussant les totaux annuels, d'ou l'obligation de lire la **mediane** en priorite sur la moyenne.
* Changement administratif de methode de saisie dans la BDIFF entre 2025 et 2027 (a verifier via les taux de remplissage avant tout calcul).
* Deploiement par le SDIS 40 ou le SDIS 24 d'un outil equivalent avant l'ete 2027, qui imposerait de retirer ce departement du groupe temoin dans `docs/journal-des-decisions.md`.
