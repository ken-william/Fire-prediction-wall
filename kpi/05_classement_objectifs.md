# SDIS 77 — Classement des objectifs (S4)

> **Synchronisation du 10/12/2026 — convention analytique prioritaire.** Le perimetre BDIFF principal du projet est **2019–2025** (221 incendies, 64 communes, 52,9133 ha parcourus, 45,7175 ha forestiers). La serie **2021–2025** (147 feux, 46 communes) reste uniquement un **sous-ensemble historique comparatif** quand elle apparait ci-dessous. Les interventions SIS couvrent **2020–2024** (551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation). La comparaison SIS/BDIFF s'effectue sur **2020–2024** (154 BDIFF). L'appariement incendies/meteo reste limite a **2024–2025** (30/56 jours, 53,57 %, 240 jours meteo). Les chiffres 2026 ne sont pas des observations BDIFF ou SIS. Les decisions, essais terrain, gains de temps et ROI operationnels ne sont pas validates par cette synchronisation.


**Cours :** Définition des KPI — HETIC MD5, Marine Prost (2026–2027)
**Responsabilité :** Data Analytics, KPI & BI — Linda MAKAMTA
**Statut :** proposition de classement, non validée par l'équipe ou le SDIS 77.
**Date :** 10 décembre 2026

## 1. Objet et méthode

**Décision à prendre :** quel objectif du projet faut-il mener en premier, compte tenu des preuves disponibles, de son impact attendu et du coût supplémentaire qu'il impliquerait ?

Conformément à la consigne S4, les objectifs pour lesquels les informations indispensables à la décision font défaut sont **reportés ou limités à une phase de collecte préalable**. Les autres sont comparés sur **deux axes séparés** : impact et coût ; aucun score « impact / coût » n'est calculé.

Les qualificatifs ci-dessous sont des **jugements de cadrage supposés** et non des estimations budgétaires sourcées. Les coûts sont **incrémentaux** par rapport au travail déjà réalisé : les tâches déjà terminées ne sont pas facturées fictivement dans le futur ROI.

Les objectifs O1–O4, leurs formulations et leurs questions analytiques sont définis dans [`01_diagnostic_objectifs.md`](01_diagnostic_objectifs.md). Les indicateurs et leur mesurabilité figurent dans [`02_fiches_indicateurs.md`](02_fiches_indicateurs.md). Les résultats reproductibles sont dans `calculs/resultats_s3.json` et `calculs/calculs_kpi.py`.

## 2. Vérification préalable de la donnée

| Objectif | Questions | Mesure disponible | Donnée essentielle manquante | Verdict de faisabilité |
|---|---|---|---|---|
| **O1 — Fiabiliser le diagnostic territorial** | QA1, QA2, QA3, QA7 | 221 feux, 64 communes sur 2019–2025 ; sources de surface distinctes ; 64 communes avec deux metriques (P02) | Validation effective des fiches (P01), nomenclature forêt et qualité métier | **À mener en premier sous forme de contrôle et finalisation des fiches** ; ne pas prétendre avoir atteint 100 % P01 |
| **O2 — Caractériser la récurrence et la robustesse** | QA4, QA6 | Séries de feux et surfaces, étude ponctuelle de robustesse ; P02 = 100 % pour la présence de deux métriques | Test homogène complet des classements et comparaison des périodes | **Réalisation possible après harmonisation** |
| **O3 — Évaluer les scénarios météo à titre exploratoire** | QA8, QA9 | Sur 2024–2025 : 240 jours météo ; 30 des 56 jours avec feu appariés ; P03 = 53,57 % ; matrices jaune/orange | Couverture météo suffisante pour une décision réelle, règle métier et données de mobilisation | **Analyse exploratoire possible ; déclenchement opérationnel reporté** |
| **O4 — Tester la valeur d'usage du dashboard** | QA10 | Prototype disponible ; plan d'attribution défini | Temps actuel (P04), mesure avant/après, retours de testeurs, taux de fiches rejetées (G01), coût horaire | **Pilote puis décision de déploiement reportés** ; collecte nécessaire |

**Garde-fou commun :** les chiffres portent sur des périodes et périmètres explicitement fixés. La periode BDIFF principale est 2019–2025 (221 feux, 64 communes) ; 2021–2025 reste une sous-periode comparative (147 feux, 46 communes).

## 3. Matrice impact et coût — jugement qualitatif, à valider

| Objectif | Impact attendu (hypothèse) | Coût incrémental attendu (hypothèse) | Preuves et incertitudes | Décision proposée |
|---|---|---|---|---|
| **O1** | **Élevé sur la fiabilité du livrable** : permettre une comparaison documentée, éviter les fiches contradictoires | **Faible à modéré**, si reprise des scripts existants et relecture ciblée | Résultats et scripts disponibles ; coût de validation non mesuré | **Rang 1** — finaliser et contrôler le diagnostic |
| **O2** | **Moyen à élevé** : éviter des priorités artificielles fondées sur un seul événement ou un petit dénominateur | **Modéré** : calculs de robustesse, revue des cas atypiques | Étude initiale partielle ; critères de stabilité à fixer | **Rang 2** — compléter l'analyse homogène |
| **O3** | **Moyen pour la connaissance des limites** ; **non démontré pour l'allocation réelle des moyens** | **Modéré** pour l'analyse ; **inconnu** pour toute utilisation opérationnelle | Couverture P03 = 53,57 % ; météo départementale | **Rang 3** — documenter, sans déployer de règle automatique |
| **O4** | **Potentiellement élevé sur le temps de préparation**, mais non démontré | **Inconnu** : pilote, formation, maintenance, validation métier | Baseline P04 et G01 manquantes | **Reporté** — mesurer la référence et les coûts avant classement définitif |

**Lecture :** O1 est retenu en premier pour **la finalisation du dossier analytique**, pas parce qu'un ROI monétaire positif serait déjà établi. Les appréciations qualitatives devront être revues avec l'équipe.

## 4. Conséquences des arbitrages

| Objectif non premier | Ce qui est reporté ou abandonné provisoirement | Pourquoi | Coût du report ou renoncement (statut) |
|---|---|---|---|
| O2 | Comparaison exhaustive des classements sur les deux fenêtres temporelles | Priorité donnée à la fiabilité des données et à la correction des fiches | **Non chiffré** : risque de maintenir un classement descriptif fragile (hypothèse) |
| O3 | Recommandation d'un niveau météo déclenchant automatiquement des moyens | Données incomplètes ; absence de coût opérationnel et de validation métier | **Non chiffré** : pas d'arbitrage réel du dispositif météo à ce stade ; une analyse descriptive reste fournie |
| O4 | Déploiement et promesse de gain de temps | Baseline et temps de test non mesurés | **Non chiffré** : gain potentiel retardé, mais risque de déployer un outil sans preuve évité (hypothèse) |

## 5. Lien avec le ROI S4

**Objet du chiffrage proposé :** coûts *additionnels* de la finalisation et du contrôle des fiches territoriales (O1), comparés à un processus de référence clairement décrit. Un bénéfice monétaire éventuel doit être relié à un indicateur mesuré, par exemple un temps de correction évité ; il **n'est pas démontré actuellement**.

**Point de vigilance :** le KPI P01 mesure la conformité des fiches, **pas** des heures économisées. Le KPI P04 mesure le temps médian de préparation, mais sa référence est actuellement absente. Ne pas attribuer à O1 un gain monétaire fondé sur P04 sans pilote et justification du lien causal.

Le futur `06_roi_previsionnel.md` doit séparer : coûts initiaux, récurrents et cachés ; bénéfices directs, évités et non monétaires ; horizon, échéancier et flux nets ; trois scénarios et hypothèse critique. Toutes les valeurs devront porter un statut **sourcé**, **estimé** ou **hypothèse**, et les chiffres manquants doivent rester explicitement inconnus.

## 6. Décisions à consigner

- **D-S4-01 (proposée) :** O1 rang 1, O2 rang 2, O3 rang 3 ; O4 reporté pour manque de baseline et de coût.
- **D-S4-02 (proposée) :** ne pas convertir K07 (jours de vigilance théoriques) en coûts réels de patrouille.
- **D-S4-03 (proposée) :** ne pas valoriser en euros les incendies ou hectares « évités » sans modèle d'attribution et données de coûts correspondants.
- **D-S4-04 (en attente) :** validation du classement et du choix exact de la recommandation soumise au ROI par le groupe.

**Sources internes :** `README.md`, `docs/analyse/questions-analytiques.md`, `docs/analyse/eda-ciblee-resultats.md`, `kpi/01_diagnostic_objectifs.md`, `kpi/02_fiches_indicateurs.md`, `kpi/04_attribution.md`, `kpi/calculs/resultats_s3.json`.
