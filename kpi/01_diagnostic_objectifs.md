# SDIS 77 — Diagnostic et objectifs (S1)

> **Synchronisation du 10/12/2026 — convention analytique prioritaire.** Le perimetre BDIFF principal du projet est **2019–2025** (221 incendies, 64 communes, 52,9133 ha parcourus, 45,7175 ha forestiers). La serie **2021–2025** (147 feux, 46 communes) reste uniquement un **sous-ensemble historique comparatif** quand elle apparait ci-dessous. Les interventions SIS couvrent **2020–2024** (551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation). La comparaison SIS/BDIFF s'effectue sur **2020–2024** (154 BDIFF). L'appariement incendies/meteo reste limite a **2024–2025** (30/56 jours, 53,57 %, 240 jours meteo). Les chiffres 2026 ne sont pas des observations BDIFF ou SIS. Les decisions, essais terrain, gains de temps et ROI operationnels ne sont pas validates par cette synchronisation.


**Cours :** Définition des KPI — HETIC MD5 (2026-2027)
**Responsabilité :** Data Analytics, KPI & BI
**Statut :** version de travail pour validation par l'équipe et le responsable métier
**Périmètre analytique principal :** Seine-et-Marne (77), feux BDIFF de type F, **2019–2025**.
**Sous-période historique comparative :** 2021–2025 (147 feux, 46 communes), distincte de la période principale.
**Horizon de la recommandation :** préparation de la saison 2027.

## 1. Décision à éclairer

**Question centrale :** comment le SDIS 77 pourrait-il sélectionner, de manière traçable, des territoires à **examiner** en priorité pour les actions de prévention, sans confondre historique des feux, proximité habitat-forêt, danger météo et décision opérationnelle ?

Il ne s'agit **ni** de prédire le prochain incendie **ni** d'ordonner automatiquement l'affectation de personnels et d'engins.

## 2. Diagnostic à quatre niveaux

| Niveau | Énoncé | Statut | Pièce justificative / vérification nécessaire |
|---|---|---|---|
| **Stratégie** | Préparer la prévention des feux de forêt en Seine-et-Marne pour la saison 2027, à partir d'une analyse territoriale explicable. | **Établi comme orientation du projet**, pas comme doctrine validée du SDIS | Commande reprise dans le `README.md` du dépôt ; validation métier encore requise. |
| **Enjeu** | L'historique des incendies est concentré dans plusieurs communes, mais les indicateurs actuels n'établissent ni le risque futur ni les besoins réels de moyens. | **Établi pour la distribution historique ; supposé pour la difficulté organisationnelle** | `docs/analyse/robustesse-classements.md`, `docs/analyse/eda-ciblee-resultats.md` ; entretien métier nécessaire sur les méthodes actuelles de décision. |
| **Objectif** | Produire avant la saison 2027 un diagnostic reproductible et vérifiable permettant l'examen comparatif des communes. | **Objectif proposé**, non encore adopté par le SDIS | Validation par le groupe, le professeur et, si possible, un représentant métier. |
| **Action** | Mettre à disposition des fiches territoriales et un dashboard présentant séparément fréquence des feux, surface forestière, récurrence, proximité habitat-forêt et limites météo. | **Prototype existant ; utilisation réelle non démontrée** | `scripts/app_sdis77.py` et scripts d'analyse ; test d'utilisabilité à organiser. |

## 3. Constatations factuelles (ne pas mélanger les fenêtres)

### Ancienne série de référence : 2021–2025 (comparaison historique)

- **147** incendies BDIFF de type F, dans **46** communes ayant au moins un événement ; total de **24,9238 ha de surface parcourue** et **18,7792 ha de composante forestière** après correction du pipeline.
- **Fontainebleau : 71** incendies et **5 années sur 5** avec au moins un incendie ; **Nemours : 10** incendies, **4 années sur 5** ; **Le Vaudoué : 7** incendies, **4 années sur 5**. Ces constats décrivent la **récurrence observée**, pas le risque de l'année suivante.
- Référence météo **2024–2025 : 240 jours observables** dans l'extraction historique initiale ; **92 jours distincts avec feu n'ont pas de météo correspondante** sur l'historique principal.
- Sur les 30 jours avec feu appariables à la météo initiale, **6** coïncident avec le niveau **jaune ou supérieur** et **0** avec **orange ou supérieur** ; ces seuils ne mesurent pas des mobilisations réellement déclenchées.

### Série principale : 2019–2025

- Un rapport plus récent (`docs/analyse/eda-ciblee-resultats.md`) indique **221** incendies, **64** communes, **52,9133 ha de surface totale parcourue** et **45,7175 ha de composante forestière**.
- Les chiffres et classements ne doivent pas être comparés directement sans préciser la fenêtre d'observation et sans harmoniser les sources.

### Interface habitat-forêt

- Le document `docs/analyse/validation-interface-habitat-foret.md` décrit **64 communes**, **161 321 bâtiments attribués** et **81 428 bâtiments classés résidentiels** à partir de la BD TOPO 2026 et de la BD Forêt V2.
- Les distances **50, 100 et 200 m** mesurent une **proximité géométrique exploratoire**, non une distance réglementaire ni une probabilité d'incendie. Les bâtiments ne sont pas un décompte d'habitants exposés.

## 4. Hypothèses stratégiques réfutables

| Hypothèse | Pièce qui la fonde | Ce qui la confirmerait | Ce qui l'infirmerait | Verdict |
|---|---|---|---|---|
| **H1.** Des fiches territoriales homogènes faciliteraient la préparation des décisions de prévention. | Les données et indicateurs sont répartis entre BDIFF, IGN, météo et documents d'analyse. | Un test sur dossiers comparables montre un temps de préparation plus faible **sans dégradation de la qualité**. | Temps égal/supérieur ou erreurs plus fréquentes avec l'outil. | **Données insuffisantes pour trancher** : pas de mesure avant/après. |
| **H2.** Un seul classement par le nombre de feux masquerait des différences de surface et de récurrence. | `robustesse-classements.md` ; K01, K03 et analyses de concentration. | Des classements correctement recalculés diffèrent selon la métrique et l'année. | Classements identiques et stables selon métriques/fenêtres retenues. | **Partiellement étayée par l'EDA**, à quantifier dans les calculs KPI. |
| **H3.** Le seul seuil départemental de Météo des forêts ne permet pas de choisir automatiquement les communes où déployer des moyens. | Donnée départementale ; couverture météo partielle ; seuils historiques K06/K07. | Validation de l'insuffisance spatiale par le SDIS et absence de performance démontrée pour une décision locale. | Données locales ou doctrine validée montrant une règle opérationnelle fiable. | **Limitation de la donnée établie** ; décision opérationnelle à valider. |

## 5. Questions analytiques et objectifs retenus (proposition à valider)

Les identifiants **QA** renvoient à `docs/analyse/questions-analytiques.md` ; les KPI renvoient au catalogue existant. Les seuils de réussite proposés ci-dessous sont **des critères de livrable**, non des seuils de risque incendie. Les objectifs de performance métier requièrent un test initial.

### O1 — Fiabiliser le diagnostic territorial (QA1, QA2, QA3, QA7)

- **Action (pas un objectif) :** consolider BDIFF, BD Forêt, INSEE et BD TOPO ; produire des fiches de commune.
- **Objectif non SMART :** disposer de comparaisons territoriales fiables.
- **Objectif SMART proposé :** **avant le rendu du 11/12/2026**, produire un diagnostic reproductible sur **100 % des communes de la fenêtre principale ayant au moins un feu**, avec K01, K02 et K03 documentés, mention explicite des valeurs non calculables et vérification automatisée des principales règles de qualité.
- **Situation de référence :** **64 communes** sont identifiées sur la période principale ; 46/46 apparaissaient dans le tableau de l'étude initiale 2021–2025, mais la **complétude des fiches harmonisées** reste **à mesurer** sur la couche utilisée pour le rendu. Le taux de 100 % est une **cible de livrable proposée**, non un résultat déjà prouvé.
- **Décision éclairée :** quelles communes sont suffisamment documentées pour faire l'objet d'un examen comparatif, et lesquelles nécessitent un complément de données ?
- **KPI principal proposé :** taux de fiches territoriales complètes et contrôlées ; garde-fou : nombre et nature des erreurs détectées.

### O2 — Caractériser la récurrence sans surinterpréter un événement isolé (QA4, QA6)

- **Action :** calculer, par commune, les années avec feu et la contribution de l'événement le plus important.
- **Objectif non SMART :** rendre les classements plus robustes.
- **Objectif SMART proposé :** **avant le 11/12/2026**, comparer au moins **deux lectures homogènes** des communes (fréquence et surface forestière), sur la même période, et publier un test de stabilité du classement ou indiquer pourquoi il n'est pas interprétable.
- **Situation de référence :** une étude de robustesse existe pour cinq communes ; **couverture complète du test sur le périmètre retenu non encore mesurée**.
- **Décision éclairée :** quelles communes méritent une investigation complémentaire et pour quelle raison précise ?
- **KPI principal proposé :** taux de communes analysées avec au moins deux métriques ; garde-fou : part du plus grand événement dans la surface communale totale.

### O3 — Évaluer sans automatisation les scénarios de vigilance météo (QA8, QA9)

- **Action :** reconstituer les matrices VP/FP/FN/VN aux seuils jaune et orange sur les jours comparables.
- **Objectif non SMART :** mieux comprendre les limites des seuils météo.
- **Objectif SMART proposé :** **avant le 11/12/2026**, produire les deux matrices et documenter **100 % des jours météo inclus ou exclus**, en indiquant séparément les jours de feu non appariables ; **ne recommander aucun déclenchement réel** sans validation métier.
- **Situation de référence :** 240 jours météo dans l'extraction initiale, 92 jours avec feu non appariés ; une extraction élargie à 371 jours exige une harmonisation temporelle.
- **Décision éclairée :** faut-il approfondir la collecte météo et les règles de vigilance, plutôt que choisir un seuil opérationnel sur une base insuffisante ?
- **KPI principal proposé :** taux de couverture des jours avec feu par données météo appariables ; garde-fou : nombre de jours exclus et motif d'exclusion.

### O4 — Tester la valeur d'usage du dashboard avant toute généralisation (QA10)

- **Action :** faire réaliser les mêmes diagnostics par la méthode habituelle et par le prototype, sur des dossiers comparables.
- **Objectif non SMART :** gagner du temps et rendre l'aide à la décision utile.
- **Objectif SMART conditionnel :** **avant une éventuelle mise en service pour la saison 2027**, réaliser un **pilote sur des fiches comparables** et mesurer le temps médian de préparation, le taux d'erreurs et l'acceptabilité ; la **cible chiffrée de gain sera fixée après mesure de référence**, sans l'inventer aujourd'hui.
- **Situation de référence :** **temps actuel non mesuré**. Pour le cours, objectif **partiellement SMART** tant que cette référence et la cible ne sont pas établies.
- **Décision éclairée :** faut-il poursuivre, modifier ou abandonner l'outillage proposé ?
- **KPI principal proposé :** temps médian de préparation d'une fiche ; garde-fou : taux de fiches nécessitant correction après relecture.

## 6. Limites et données à obtenir

1. **Périmètre :** ne pas confondre communes avec feux historiques et communes officiellement classées à risque ; l'Île-de-France est la région, la Seine-et-Marne le département.
2. **Temporalité :** périodes BDIFF 2021–2025 et 2019–2025 distinctes ; météo saisonnière partielle ; BD TOPO 2026 et BD Forêt V2 de millésimes différents.
3. **Mesure de l'intervention :** l'heure de **première alerte BDIFF** n'est ni l'heure réelle du départ de feu, ni l'engagement des engins, ni leur arrivée sur les lieux. Aucun délai d'intervention n'est donc calculable sans données CTA/CODIS autorisées.
4. **Causalité :** aucune réduction de feux, économie ou efficacité de patrouille ne peut être attribuée au dashboard à ce stade.
5. **Validation :** la priorisation analytique ne vaut pas décision de mobilisation ; définitions, règles et seuils doivent être confrontés au SDIS 77.

## 7. Traçabilité, décisions et suites

- **Décision proposée D01 :** retenir **2019–2025** comme période principale ; conserver **2021–2025** pour comparaison historique. **À faire valider par le groupe.**
- **Décision proposée D02 :** choisir O1 comme **candidat** au premier rang pour le rendu ; **classement impact/coût à réaliser en S4**, sans prétendre qu'il est déjà validé.
- **Décision proposée D03 :** ne pas fixer de seuil d'engagement des secours à partir de K06/K07 historiques ; seuils d'alerte statistiques S3 à construire par indicateur, sans les confondre avec les niveaux de la Météo des forêts.
- **Documents sources du dépôt :** `README.md`, `docs/analyse/questions-analytiques.md`, `docs/analyse/kpis.md`, `docs/analyse/fiches-kpis.md`, `docs/analyse/robustesse-classements.md`, `docs/analyse/eda-ciblee-resultats.md`, `docs/analyse/validation-interface-habitat-foret.md`.
- **Sources externes citées par les travaux :** BDIFF (https://bdiff.agriculture.gouv.fr/incendies), IGN BD Forêt (https://geoservices.ign.fr/bdforet), INSEE (https://www.insee.fr/fr/information/2560452), archives de la Météo des forêts (data.gouv.fr). Ces références sont à compléter par les noms exacts des jeux, dates d'extraction, champs et URL de publication dans les fiches KPI.

**À compléter avant validation finale :** mesure des références non disponibles, validation des quatre objectifs et de la période principale, actualisation des fiches KPI, calcul du bruit/seuil S3, classement impact/coût et ROI prévisionnel S4. Ne pas présenter ces éléments non mesurés comme acquis.
