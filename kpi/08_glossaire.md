# SDIS 77 — Glossaire du dossier KPI

> **Synchronisation du 10/12/2026 — convention analytique prioritaire.** Le perimetre BDIFF principal du projet est **2019–2025** (221 incendies, 64 communes, 52,9133 ha parcourus, 45,7175 ha forestiers). La serie **2021–2025** (147 feux, 46 communes) reste uniquement un **sous-ensemble historique comparatif** quand elle apparait ci-dessous. Les interventions SIS couvrent **2020–2024** (551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation). La comparaison SIS/BDIFF s'effectue sur **2020–2024** (154 BDIFF). L'appariement incendies/meteo reste limite a **2024–2025** (30/56 jours, 53,57 %, 240 jours meteo). Les chiffres 2026 ne sont pas des observations BDIFF ou SIS. Les decisions, essais terrain, gains de temps et ROI operationnels ne sont pas validates par cette synchronisation.


**Cours :** Définition des KPI — HETIC MD5, Marine Prost (2026–2027)
**Responsabilité :** Data Analytics, KPI & BI — Linda MAKAMTA
**Version :** 10 décembre 2026 — définitions de travail, validation métier à obtenir lorsque précisé.

## Méthode KPI (sens utilisé dans ce dossier)

| Terme | Définition opérationnelle |
|---|---|
| **KPI / indicateur principal** | Mesure associée à une question de décision précise, qui permet de choisir ou de vérifier une action ; un principal par question de décision dans ce dossier. |
| **Indicateur secondaire** | Éclaire le KPI principal sans le remplacer comme déclencheur de décision. |
| **Indicateur de contexte** | Décrit le territoire ou le processus, sans déclencher à lui seul une décision. |
| **Garde-fou** | Mesure ou règle indépendante empêchant d'améliorer artificiellement un KPI au détriment d'une autre dimension importante (par exemple gain de temps au détriment de la qualité). |
| **Risque résiduel** | Biais ou effet indésirable que les garde-fous choisis ne détectent pas. |
| **Proxy** | Variable observée remplaçant une notion non directement mesurable ; son biais et, si possible, la direction de ce biais doivent être documentés. |
| **RACER** | **Relevant, Accepted, Credible, Easy, Robust** : pertinence pour la décision, acceptabilité, crédibilité, facilité de mesure et robustesse de l'indicateur. |
| **Situation de référence / baseline** | Valeur ou procédure de comparaison mesurée avant la recommandation et sur un périmètre comparable. La baseline métier O1/O4 n'est pas mesurée dans ce projet. |
| **Saisonnalité** | Variation répétitive selon une période comparable, susceptible de produire des écarts sans effet de la recommandation. |
| **Tendance** | Évolution de fond sur le temps ; à rechercher avant de définir le bruit. |
| **Bruit** | Amplitude habituelle des variations observées après prise en compte du contexte, de la tendance et de la saisonnalité. « Non estimable » signifie que les données ne permettent pas une mesure suffisamment robuste. |
| **Seuil d'alerte (statistique S3)** | Valeur au-delà de la variation habituelle, associée à une action définie à l'avance ; elle n'est ni la cible SMART ni le niveau jaune/orange de Météo des forêts. |
| **Objectif SMART** | Résultat précis, mesurable, atteignable selon les moyens et données, pertinent et limité dans le temps. Une cible non mesurée doit être explicitement indiquée comme proposée ou provisoire. |
| **Attribution** | Méthode permettant de distinguer l'effet plausible de l'action d'un changement lié à la saisonnalité, aux différences de groupes, à la mesure ou au hasard. |
| **Groupe de comparaison / témoin** | Ensemble de tâches ou d'unités comparables n'ayant pas reçu l'action, utilisé pour examiner une évolution alternative. |
| **Contrefactuel** | Ce qui se serait vraisemblablement produit sans l'action ; non directement observable, d'où le besoin d'une comparaison justifiée. |
| **Impact** | Effet attendu ou mesuré sur l'objectif ; dans le classement S4 les impacts sont des jugements qualitatifs **supposés**. |
| **Coût incrémental** | Coût supplémentaire causé par la recommandation, par rapport à la situation de référence ; ne pas inclure les travaux déjà payés et irrécupérables. |
| **Coût initial** | Dépense ponctuelle de lancement (travail supplémentaire, paramétrage, etc.). |
| **Coût récurrent** | Dépense répétée durant l'exploitation (maintenance, contrôle, mesure). |
| **Coût caché** | Dépense non prévue dans le chiffrage simplifié, par exemple formation, conformité, indisponibilité ou gestion des versions. |
| **Bénéfice direct** | Gain opérationnel observable, tel qu'un temps de correction réellement économisé. |
| **Coût évité** | Dépense qui ne se produirait pas grâce à la recommandation, à comparer avec une baseline ; ne pas la compter deux fois. |
| **Bénéfice non monétaire** | Amélioration importante non convertie artificiellement en euros (qualité des fiches, traçabilité, sécurité). |
| **ROI prévisionnel** | `(bénéfices futurs supposés − coûts incrémentaux futurs) / coûts incrémentaux futurs`, calculé sur un horizon explicite ; ne prouve pas une rentabilité réalisée. |
| **Horizon** | Durée considérée dans le calcul économique : trois ans pour la simulation S4. |
| **Flux net annuel** | Bénéfices simulés de l'année moins coûts supplémentaires de la même année. |
| **Cumul net** | Somme des flux nets depuis le début de l'horizon. |
| **Délai de retour** | Première année où le cumul net atteint ou dépasse zéro, si cela se produit dans l'horizon. |
| **Scénarios** | Hypothèses prudente, centrale et optimiste utilisées pour tester la dépendance du résultat aux paramètres incertains. |
| **Analyse de sensibilité** | Variation d'un paramètre à la fois pour observer l'effet sur la conclusion. |
| **Hypothèse critique** | Paramètre dont la plus petite variation relative fait basculer le choix économique, après avoir calculé les seuils comparables de tous les paramètres pertinents. |
| **Établi / sourcé** | Valeur directement appuyée par une source identifiable ou un calcul reproductible documenté, avec son périmètre. |
| **Estimé** | Valeur dérivée d'un chiffre sourcé et d'une règle de calcul explicite ; son incertitude reste à documenter. |
| **Hypothèse / supposé** | Valeur ou effet non vérifié, utilisé uniquement à titre conditionnel ; doit être testable ou réfutable. |

## Données, mesures et périmètre SDIS 77

| Terme | Définition opérationnelle et précautions |
|---|---|
| **SDIS 77** | Service départemental d'incendie et de secours de Seine-et-Marne ; organisation ciblée par la commande pédagogique. |
| **Seine-et-Marne (77)** | Département étudié, situé en région Île-de-France. Ne pas confondre département et région. |
| **BDIFF** | Base de données sur les incendies de forêts en France ; les exports exploités ici doivent être identifiés par date, périmètre et type. |
| **Feu de type F** | Valeur de filtre de l'export BDIFF retenue pour le projet ; ne représente pas nécessairement tous les feux de végétation. |
| **Incendie déclaré (K01)** | Événement distinct dans l'export BDIFF filtré, identifié par `id_incendie`. Comptage par commune et période fixées. |
| **Date de première alerte** | Date renseignée dans BDIFF pour la première alerte ; **pas** heure réelle de départ du feu, d'engagement ni d'arrivée des secours. |
| **Commune avec feu** | Commune du département 77 ayant au moins un événement BDIFF de type F dans la période retenue. 64 sur 2019–2025 dans la couche principale ; 46 sur l'ancienne sous-periode 2021–2025. |
| **Code INSEE** | Identifiant administratif de commune utilisé pour joindre les fichiers ; conservé comme texte de cinq caractères. |
| **Surface totale parcourue (K02)** | Somme de `Surface parcourue (m2)` BDIFF, convertie en hectares, toutes natures couvertes par ce champ confondues ; interne `surface_brulee_ha`. |
| **Surface forestière parcourue** | Somme du champ distinct `Surface forêt (m2)` BDIFF, convertie en hectares ; interne `surface_foret_ha`. À interpréter selon le dictionnaire BDIFF. |
| **Surface boisée de référence** | Superficie communale issue d'une sélection documentée de formations végétales IGN BD Forêt V2 ; interne `surface_boisee_ha`. Dépend de la nomenclature, de la géométrie et du millésime. |
| **K03** | `1 000 × surface_foret_ha cumulée / surface_boisee_ha`, pour une période donnée ; hectares forestiers parcourus pour 1 000 hectares boisés. **Ni risque futur ni taux annuel** par défaut. |
| **Météo des forêts** | Indice de danger météorologique départemental ; ne mesure ni un départ de feu assuré ni une mobilisation réelle des secours. |
| **Date de validité météo** | Date à laquelle s'applique la prévision (notamment J+1) ; distincte de la date de publication. |
| **Jour avec feu** | Date distincte comprenant au moins un incendie, indépendamment du nombre d'événements cette journée-là. |
| **Jour météo observable** | Date pour laquelle le niveau de danger, son département et sa date de validité sont disponibles après contrôles de qualité. |
| **Jour de feu appariable** | Jour avec feu pour lequel une météo de même date de validité et de même département est disponible. |
| **VP / FP / FN / VN** | Matrice descriptive selon un seuil choisi : VP = jour avec feu et vigilance au moins au seuil ; FP = vigilance au seuil sans feu observé ; FN = feu avec vigilance inférieure au seuil ; VN = pas de feu et vigilance inférieure. Ces catégories ne constituent pas une mesure de la justesse intrinsèque de la prévision météo. |
| **K06** | `100 × VP / (VP + FN)` sur jours appariables : proportion de jours avec feu correspondant historiquement au niveau de vigilance choisi. |
| **K07** | Nombre de dates météo distinctes au moins au seuil sur la fenêtre observable ; **jours de vigilance théoriques**, pas jours de patrouille. |
| **P01** | `100 × fiches territoriales conformes et contrôlées / communes du périmètre retenu`. La présence d'un CSV n'établit pas la conformité. |
| **P02** | `100 × communes disposant d'au moins deux métriques comparables / communes éligibles` ; mesure de disponibilité, pas de qualité des fiches. |
| **P03** | `100 × jours avec feu appariés à une météo / jours distincts avec feu sur la fenêtre étudiée`. P03 = 30/56 = 53,57 % pour 2024–2025 dans le calcul S3. |
| **P04** | Temps médian de préparation d'une fiche conforme, avec protocole et échantillon de test fixés ; non mesuré actuellement. |
| **G01** | Taux de fiches rejetées ou nécessitant correction lors d'un contrôle indépendant ; non mesuré actuellement. |
| **H01** | Total annuel d'heures de reprise/correction **effectivement évitées** pour O1 à qualité équivalente, par comparaison avec une baseline mesurée ; non mesuré actuellement. |
| **BD TOPO / IGN** | Géométries de bâtiments et communes utilisées pour analyser la proximité habitat-forêt ; années de référence distinctes de celles des incendies. |
| **Interface habitat-forêt** | Proximité géométrique entre bâtiments et formations forestières ; dans cette étude, distances exploratoires de 50, 100 ou 200 m, **sans valeur réglementaire présumée**. |
| **Gold** | Couche de données harmonisées du pipeline contenant les tables `fact_incendies`, `dim_commune_foret`, `fact_meteo_danger` et résultats dérivés. |
| **Lignes utilisables** | Part des observations dont tous les champs nécessaires au calcul d'un indicateur sont renseignés et valides selon ses règles d'exclusion. |

## Divergences de définitions à signaler

1. **Surface « brûlée » :** le nom interne `surface_brulee_ha` correspond à la **surface totale parcourue** du champ source BDIFF ; ne pas l'utiliser comme synonyme de forêt touchée. K03 se base sur le champ `surface_foret_ha` distinct.
2. **Superficie forestière :** la formation végétale IGN retenue comme « boisée » dépend de codes de classes et de son millésime ; le référentiel n'est pas nécessairement la forêt présente au jour du feu.
3. **Vigilance météo :** les niveaux jaune/orange constituent des catégories officielles de danger, tandis que le « seuil d'alerte » S3 est un seuil statistique d'évolution d'un indicateur lié à une décision.
4. **Fenêtres de données :** la periode principale BDIFF 2019–2025 ne doit pas etre confondue avec la sous-periode 2021–2025 ni avec les archives meteo 2026 ni la fenêtre météo appariable 2024–2025.
5. **Niveau de décision :** la priorisation analytique des communes propose des territoires à **examiner** ; elle ne vaut pas ordre opérationnel de mobilisation.

**Références :** `01_diagnostic_objectifs.md`, `02_fiches_indicateurs.md`, `04_attribution.md`, `05_classement_objectifs.md`, `06_roi_previsionnel.md`, `calculs/resultats_s3.json`, documents sources et dictionnaires du pipeline. Les définitions métier sont à faire valider par l'équipe et le SDIS lorsqu'une utilisation réelle est envisagée.


## Glossaire SIS et nouveaux KPI

- **SIS** : services d'incendie et de secours ; ici, statistiques annuelles d'interventions DGSCGC agregees au departement 77, et non journal par caserne.
- **K-SIS-01 a K-SIS-08** : indicateurs annuels calcules depuis la table Gold SIS, documentes dans `02_fiches_indicateurs.md`.
- **Ratio SIS/BDIFF** : comparaison descriptive de deux series de definitions et couverture differentes ; ne mesure ni sous-declaration ni exhaustivite.
