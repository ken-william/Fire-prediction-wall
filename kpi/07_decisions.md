# SDIS 77 — Journal des décisions du dossier KPI

> **Synchronisation du 10/12/2026 — convention analytique prioritaire.** Le perimetre BDIFF principal du projet est **2019–2025** (221 incendies, 64 communes, 52,9133 ha parcourus, 45,7175 ha forestiers). La serie **2021–2025** (147 feux, 46 communes) reste uniquement un **sous-ensemble historique comparatif** quand elle apparait ci-dessous. Les interventions SIS couvrent **2020–2024** (551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation). La comparaison SIS/BDIFF s'effectue sur **2020–2024** (154 BDIFF). L'appariement incendies/meteo reste limite a **2024–2025** (30/56 jours, 53,57 %, 240 jours meteo). Les chiffres 2026 ne sont pas des observations BDIFF ou SIS. Les decisions, essais terrain, gains de temps et ROI operationnels ne sont pas validates par cette synchronisation.


**Cours :** Définition des KPI — HETIC MD5, Marine Prost (2026–2027)
**Responsabilité de rédaction :** Data Analytics, KPI & BI — Linda MAKAMTA
**Date de consolidation :** 10 décembre 2026
**Statut :** journal des propositions et décisions techniques documentées ; **aucune validation du SDIS 77 n'est présumée**.

## Conventions

- **Établi** : confirmé par un document, un calcul reproductible ou une consigne.
- **Proposé** : décision soumise à l'équipe ; non encore validée.
- **Reporté** : action suspendue dans l'attente de données ou de validation.
- **Hypothèse** : paramètre chiffré sans mesure ni source métier ; uniquement pour simulation.
- La justification détaillée reste dans le **document propriétaire** cité, pour éviter de répéter les mêmes informations.

## Registre chronologique des choix

| ID | Choix et justification succincte | Statut | Pièce de référence / validation attendue |
|---|---|---|---|
| D01 | Retenir **2019–2025** comme periode BDIFF principale ; utiliser **2021–2025** comme sous-periode historique de comparaison. Validation formelle de ce choix par le groupe toujours requise. | **Proposé** | `01_diagnostic_objectifs.md`, `calculs/resultats_s3.json` ; accord du groupe à obtenir. |
| D02 | Limiter le périmètre aux incendies BDIFF de type **F** du département **77**. Ne pas assimiler ces événements à l'ensemble des feux de végétation. | **Proposé** | `01_diagnostic_objectifs.md`, `02_fiches_indicateurs.md` ; vérifier l'export source. |
| D03 | Séparer la **surface totale parcourue** (K02) de la **surface forestière parcourue** (numérateur K03) et conserver la superficie boisée de référence au dénominateur. | **Établi techniquement**, métier à valider | `02_fiches_indicateurs.md`, ETL et BDIFF ; expertise IGN/SDIS à obtenir. |
| D04 | Utiliser K01/K02/K03 comme indicateurs descriptifs, et non comme score prédictif ou ordre de déploiement. | **Proposé** | `01_diagnostic_objectifs.md`, `02_fiches_indicateurs.md`. |
| D05 | Associer **un KPI principal à chaque question de décision**, avec secondaires, garde-fous et indicateurs de contexte explicités. | **Règle pédagogique établie**, sélection métier proposée | `02_fiches_indicateurs.md` et consigne S2. |
| D06 | Mesurer P01 comme **taux de fiches réellement contrôlées**, et non simplement comme taux de communes présentes dans un CSV. La baseline P01 manque. | **Proposé ; mesure manquante** | `02_fiches_indicateurs.md`, futur registre de validation. |
| D07 | Conserver P02 = **64/64, soit 100 %**, uniquement pour la disponibilité de deux métriques sur les communes de 2019–2025 ; ne pas en conclure que les fiches sont contrôlées. | **Établi techniquement** | `calculs/resultats_s3.json` ; la qualité métier reste à tester. |
| D08 | Pour la météo, comparer uniquement des dates effectivement communes aux incendies et à la météo ; distinguer 2024–2025 de l'archive élargie comprenant 2026. | **Établi méthodologiquement** | `02_fiches_indicateurs.md`, `calculs/resultats_s3.json`. |
| D09 | P03 = **30/56 jours avec feu appariables**, soit **53,57 %** sur 2024–2025. Les 26 jours non appariés ne doivent pas être considérés comme absence de danger. | **Établi sur l'extraction S3** | `calculs/resultats_s3.json`. |
| D10 | Ne pas fixer de seuil statistique opérationnel K01 : seulement sept points annuels ; tendance, saisonnalité et bruit de référence non estimables robustement. | **Reporté, motivé** | `02_fiches_indicateurs.md`, `calculs/resultats_s3.json`. |
| D11 | Ne pas convertir les seuils météo jaune/orange en ordre de patrouille ou en coût réel : les jours de vigilance théoriques ne sont pas des jours de mobilisation observés. | **Proposé** | `02_fiches_indicateurs.md`, `05_classement_objectifs.md`. |
| D12 | Comparer les fiches produites avec/sans dashboard à qualité égale avant de déclarer un gain de temps P04. | **Protocole proposé, essai non réalisé** | `04_attribution.md`. |
| D-S4-01 | Classement provisoire : **O1 rang 1, O2 rang 2, O3 rang 3 ; O4 reporté** en raison de l'absence de baseline P04 et de coût réel. | **Proposé** | `05_classement_objectifs.md` ; validation équipe attendue. |
| D-S4-05 | Chiffrer le ROI du **contrôle homogène des fiches (O1)**, et non une promesse de diminution des incendies. | **Proposé** | `05_classement_objectifs.md`, `06_roi_previsionnel.md`. |
| D-S4-06 | Horizon du ROI : **3 ans** ; volume annuel, coût horaire, effort initial/récurrent et gains **purement hypothétiques**. | **Hypothèse pédagogique** | Hypothèses complètes et scénarios dans `06_roi_previsionnel.md`. |
| D-S4-07 | Mesurer **H01**, heures de reprise évitées, P01 et G01 avant toute affirmation de bénéfice ; compléter l'attribution spécifiquement pour **O1**, distincte de O4/P04. | **À mettre en œuvre / non mesuré** | `06_roi_previsionnel.md`, `04_attribution.md`. |
| D-S4-08 | Ne pas monétiser des feux évités, hectares sauvés ni moyens opérationnels non mobilisés faute de données et de méthode d'attribution. | **Proposé** | `06_roi_previsionnel.md`. |

## Changements, hypothèses abandonnées ou reportées

| Sujet | Décision documentée | Coût / conséquence du report |
|---|---|---|
| Recommandation automatique de mobilisation | **Reportée** : niveaux météo départementaux, dates partielles et absence de données sur les moyens réels. | Impossible d'optimiser une dépense de patrouille avec les données actuelles ; **coût du report non chiffré**. |
| ROI de feux évités | **Abandonné comme bénéfice chiffré dans ce rendu** : aucun contrefactuel fiable ni coût unitaire sourcé. | Les bénéfices de sécurité ne sont pas valorisés financièrement, **sans nier leur importance**. |
| Déploiement effectif du dashboard (O4) | **Reporté** jusqu'au pilote, à une baseline chronométrée et au contrôle qualité G01. | Gain de productivité potentiel retardé, **non mesuré**. |
| Classement unidimensionnel par nombre de feux | **Écarté comme méthode de décision unique** ; compléter par surfaces, récurrence et limites. | Travail de validation supplémentaire, **non chiffré**. |
| K03 basé sur surface totale | **Correction technique retenue** : le numérateur forestier est distinct du total ; ancienne interprétation à ne pas réutiliser. | Les classements doivent être recalculés pour toute nouvelle période. |

## Suivi des validations et des points bloquants

| Élément | Qui doit valider ou fournir ? | État au 10/12/2026 |
|---|---|---|
| Périmètre principal 2019–2025 et objectifs O1–O4 | Groupe / chef de projet | Proposition non validée formellement ici |
| Définition métier des formations forestières et de K03 | Responsable sources, SDIS si possible | Validation métier manquante |
| Registre de fiches conformes P01 / taux de rejet G01 | Groupe, responsable qualité | Non disponible |
| Temps de correction manuelle, H01, coût horaire réel | Testeurs et décideur métier | Non mesurés |
| Fenêtres météo comparables et seuils métier | Équipe sources / SDIS | À valider |
| ROI et hypothèses de l'objectif O1 | Équipe, responsable du cours / décideur | Simulation pédagogique seulement |
| Validation des PR et intégration au dépôt évalué | Responsables de domaine / chef de projet | À vérifier avant le rendu |

**Règle de lecture :** ce journal indique les choix retenus pour **construire la proposition académique**, mais ne prétend pas qu'ils ont été adoptés dans l'organisation. Leurs calculs, références et limites figurent uniquement dans les documents cités.
