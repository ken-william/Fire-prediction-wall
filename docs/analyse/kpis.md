# Analyse décisionnelle et définition des KPIs — SDIS 77

**Auteure :** Linda MAKAMTA  
**Rôle :** Responsable Data Analytics, KPIs & BI  
**Projet :** Prévention et détection des feux de forêt en Seine-et-Marne  
**Formation :** HETIC MD5 — 2026/2027

## 1. Contexte et problématique

La direction du SDIS 77 souhaite préparer la saison des feux 2027 en optimisant ses ressources humaines et financières.

Deux décisions stratégiques doivent être prises :

- Identifier les territoires où concentrer les moyens de prévention et d'intervention.
- Déterminer le seuil de danger météorologique à partir duquel déclencher un dispositif renforcé.

L'analyse s'appuie sur les incendies historiques, les données géographiques et les archives de la Météo des forêts.

## 2. Objectif décisionnel

Permettre à la direction du SDIS 77 de sélectionner une stratégie de mobilisation des moyens offrant un compromis entre protection du territoire, capacité opérationnelle et maîtrise des ressources.

## 3. Questions analytiques — Méthode GQM

### Question 1 — Où intervenir prioritairement ?

Quelles communes présentent les niveaux les plus élevés de surfaces brûlées et de départs de feu, une fois les résultats normalisés par la superficie forestière ?

**Décision :** Prioriser les zones de surveillance et de prévention.

### Question 2 — Quand déclencher le dispositif renforcé ?

Quels niveaux de la Météo des forêts détectent le mieux les journées avec incendie tout en limitant les journées de mobilisation sans incendie ?

**Décision :** Comparer les seuils jaune, orange et un éventuel dispositif territorialisé.

### Question 3 — Les résultats sont-ils robustes ?

Les conclusions restent-elles pertinentes selon l'année, le territoire et la méthode de normalisation ?

**Décision :** Éviter qu'une année atypique ou un choix d'indicateur conduise à une mauvaise allocation des ressources.

## 4. Catalogue des KPIs candidats

| KPI | Calcul | Décision associée |
|---|---|---|
| Nombre d'incendies | Nombre d'événements enregistrés | Identifier les zones à surveiller |
| Surface brûlée | Somme des hectares parcourus | Évaluer l'ampleur des sinistres |
| Surface brûlée normalisée | Ha brûlés / milliers d'hectares boisés | Comparer les territoires |
| Densité d'incendies | Nombre de feux / 100 km² | Comparer les fréquences |
| Nombre de jours avec incendie | Nombre de dates distinctes avec feu | Analyser la fréquence journalière |
| Sensibilité du seuil météo | Jours avec feu et alerte / jours avec feu | Évaluer la couverture des alertes |
| Jours d'activation | Nombre de jours au-dessus du seuil | Estimer la mobilisation |
| Fausses alertes opérationnelles | Jours d'alerte sans feu / jours d'alerte | Évaluer la surmobilisation potentielle |
| Part des feux de moins de 1 ha | Feux de moins de 1 ha / nombre de feux | Observer la répartition des petits sinistres |
| Évolution annuelle | Variation relative d'une année à l'autre | Adapter la préparation saisonnière |

Ces indicateurs devront être classés selon leur caractère actionnable, leur niveau dans la chaîne de résultats et leur faisabilité réelle.

## 5. Trois KPIs prioritaires

### KPI de décision — Surface brûlée pour 1 000 ha boisés

**Formule :**

Surface brûlée (ha) / Surface boisée (ha) × 1 000

**Objectif :** Comparer l'impact territorial des incendies sans favoriser systématiquement les zones les plus vastes.

**Sources :** BDIFF et données de superficie forestière IGN.

**Limites :** Dépend de la couverture et de la qualité des déclarations ainsi que de la disponibilité de la surface boisée.

### KPI de pilotage 1 — Sensibilité du seuil météorologique

**Formule :**

Journées avec incendie et niveau météo supérieur ou égal au seuil / Journées avec incendie × 100

**Objectif :** Mesurer la part des journées d'incendie identifiées par le seuil étudié.

**Sources :** BDIFF et archives Météo-France.

**Limites :** Nécessite des dates alignées et une période d'observation commune. Les journées où des patrouilles préviennent effectivement un feu peuvent compliquer l'interprétation.

### KPI de pilotage 2 — Journées de mobilisation renforcée

**Formule :**

Nombre de journées où le niveau de danger atteint ou dépasse le seuil retenu.

**Objectif :** Estimer la charge opérationnelle correspondant à chaque scénario.

**Source :** Archives Météo-France.

**Limites :** Une journée activée ne correspond pas nécessairement à un coût fixe. Le budget réel dépendra des moyens déployés.

## 6. Arbre décisionnel des KPIs

**Objectif principal : optimiser la stratégie de prévention 2027**

- **Branche A — Risque territorial**
  - KPI de décision : surface brûlée pour 1 000 ha boisés
  - Indicateurs : surface brûlée, surface boisée, nombre de feux
- **Branche B — Efficacité des seuils**
  - KPI de pilotage : sensibilité du seuil
  - Indicateurs : journées avec incendie, alertes correctes, incendies non couverts
- **Branche C — Ressources opérationnelles**
  - KPI de pilotage : journées de mobilisation
  - Indicateurs : jours d'alerte, jours sans incendie, capacité mobilisable

## 7. Tableau de bord décisionnel Power BI

Trois pages sont proposées :

**Page 1 — Diagnostic territorial**

Carte des communes de Seine-et-Marne, nombre de feux, surfaces brûlées, indicateurs normalisés et classement des territoires.

**Page 2 — Arbitrage des seuils météorologiques**

Comparaison des seuils, matrice de confusion, journées couvertes, journées sans incendie et volume estimé de mobilisation.

**Page 3 — Comparaisons et robustesse**

Évolution annuelle, comparaison Seine-et-Marne / Île-de-France / France, médiane historique et tests de sensibilité.

## 8. Sources de données

- BDIFF : https://bdiff.agriculture.gouv.fr/incendies
- Météo-France : https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets
- IGN : https://geoservices.ign.fr/
- INSEE : https://www.insee.fr/

## 9. Travaux restant à réaliser

- Vérifier les champs exacts et la couverture des sources.
- Construire le modèle consolidé avec Mike.
- Calculer les KPIs sur les données réelles.
- Vérifier la robustesse et les limites des indicateurs.
- Construire les mesures DAX.
- Produire le rapport Power BI.
- Rédiger les recommandations opérationnelles.

**Statut :** Version initiale des spécifications analytiques — résultats chiffrés à compléter après intégration des données.(etdx)