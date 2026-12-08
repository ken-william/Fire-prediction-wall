# SDIS 77 — Cadrage SMART et plan d'étude ouverte

**Version :** recadrage du 8 décembre 2026  
**Statut :** proposition analytique à valider avec le professeur et le groupe  
**Horizon de décision :** préparation de la saison 2027  
**Périmètre :** Seine-et-Marne (77)

## 1. Besoin métier et décision

Le SDIS 77 doit identifier les secteurs méritant une attention prioritaire pour la prévention et la surveillance des feux de forêt. Les seules données ouvertes ne permettent pas de décider d'une affectation réelle de personnels ou de moyens ; elles permettent de construire un **diagnostic territorial explicable**, à confronter à l'expertise métier.

**Décision principale :** quels territoires examiner en priorité au regard de l'historique déclaré des incendies, de leur impact surfacique et de l'exposition boisée ?

**Question complémentaire :** que nous apprennent les niveaux départementaux de la Météo des forêts sur les jours de danger observés, sans assimiler l'indice à une prédiction d'éclosion ?

## 2. Problématique proposée

> Comment élaborer, à partir des données ouvertes 2021–2025 sur les incendies de Seine-et-Marne et des surfaces forestières communales, un diagnostic reproductible permettant de comparer les communes, d'identifier les territoires à examiner en priorité pour la prévention et de documenter les limites des indicateurs de danger météorologique disponibles en 2024–2025, en vue de préparer la saison 2027 ?

Cette formulation privilégie une **priorisation argumentée** plutôt qu'une prédiction d'incendie ou une optimisation des ressources non démontrable avec les données actuelles.

## 3. Déclinaison SMART

| Dimension | Déclinaison et preuve attendue |
|---|---|
| Spécifique | Comparer les communes de Seine-et-Marne pour proposer une liste de territoires à examiner en priorité, sans prétendre décider automatiquement d'une intervention. |
| Mesurable | Produire et contrôler K01 (nombre de feux), K02 (surface concernée), K03 (surface / 1 000 ha boisés) et des mesures de robustesse et de complétude. |
| Atteignable | Exploiter les sources BDIFF, IGN et contours communaux déjà préparées ; traiter la météo à titre exploratoire. |
| Pertinent | Relier chaque indicateur à une décision de prévention ou à une question opérationnelle, avec validation métier à venir. |
| Temporel | Diagnostic sur 2021–2025 ; analyse météo limitée aux 240 jours observés des saisons 2024–2025 ; restitution pour préparation 2027. |

**Critères de réussite du livrable :** (a) provenance et unités vérifiées ; (b) indicateurs reproductibles ; (c) cartes et comparaisons interprétables ; (d) limites explicites ; (e) recommandations conditionnelles et validables par le métier. Aucune cible de réduction des feux ou de ROI n'est chiffrée sans données supplémentaires.

## 4. État de la donnée — résultats réellement obtenus

| Donnée | Résultat observé | Limite |
|---|---|---|
| BDIFF export département 77 | 147 événements, 2021–2025 ; aucune date/clé/surface manquante dans l'export harmonisé | Le champ actuellement utilisé est **« Surface parcourue (m2) »**, et non spécifiquement **« Surface forêt (m2) »**. |
| BD Forêt V2 IGN + contours communaux | 507 communes ; 151 045,65 ha de surface forestière calculée ; aucun code INSEE dupliqué | Géométrie forestière ancienne et limites communales généralisées à 50 m : superficies approximatives. Il faut vérifier les classes forestières retenues. |
| Archives Météo des forêts | 240 dates de validité sur 2024–2025 ; danger J+1 transformé ; niveaux 1 à 3 observés | Données saisonnières seulement ; la correspondance date publication → date de validité J+1 doit être confrontée à la documentation du producteur. |
| Jointure feux / météo | 92 journées ayant connu au moins un feu ne disposent pas de météo correspondante | Les seuils ne sont évalués que sur les journées observables ; ne pas extrapoler aux cinq années. |
| Pipeline | 6 tables Gold CSV/Parquet ; 4 tests synthétiques réussis | Tests automatiques techniques, **pas** validation du modèle métier ni des décisions opérationnelles. |

**Bilan annuel BDIFF (surface parcourue totale, ha)** : 2021 : 29 feux / 5,714 ha ; 2022 : 35 / 10,984 ; 2023 : 18 / 4,230 ; 2024 : 10 / 0,252 ; 2025 : 55 / 3,744. **Total : 147 feux / 24,924 ha.**

**Seuils météo exploratoires sur 240 jours :** jaune ou plus : 22 journées d'alerte, sensibilité historique 20 % (6 jours avec feu et alerte / 30 jours avec feu observables) ; orange ou plus : 1 journée d'alerte, sensibilité 0 % (0/30). Ces chiffres **ne** mesurent **ni** l'efficacité des pompiers **ni** une capacité fiable de prédiction d'incendie.

## 5. Recadrage des KPI existants

| Groupe | Indicateurs | Usage |
|---|---|---|
| Cœur du diagnostic | K01, K02, K03 | Fréquence, surface impactée et normalisation par l'exposition boisée ; vérifier la définition exacte du numérateur K02/K03 avant publication métier. |
| Robustesse et compréhension | K05, K09, K10, K11, K12, K13, K14 | Saisonnalité, distribution, concentration, sensibilité aux années extrêmes ; ne garder que ceux calculables de façon robuste. |
| Météo, exploratoire | K06, K07, K08, K15 | Étude des seuils observés et de leur couverture ; pas de décision automatique de mobilisation. |
| À enrichir avant comparaison | K04 et comparaisons inter-départementales | Ajouter une surface communale totale et des séries comparables hors du département 77. |

**Correction de définition prioritaire :** le pipeline actuel utilise `Surface parcourue (m2)` comme `surface_brulee_ha`. Rechercher dans `Incendies.csv` la colonne `Surface forêt (m2)` et vérifier sa complétude et sa signification. Ne pas appeler « forêt brûlée » la surface totale parcourue ; si le numérateur change, recalculer K02/K03 et documenter la différence.

## 6. Deuxième EDA ciblée par la problématique

1. **Qualité et périmètre :** couverture annuelle, champs, doublons, codes INSEE, petites surfaces, définition des types de feu.
2. **Distribution géographique :** communes ayant au moins un feu, récurrence par année, comparaison fréquence / surface / ratio K03.
3. **Robustesse :** classements sur cinq ans contre classements annuels, contribution des événements extrêmes, communes à faible surface forestière, définition alternative du numérateur.
4. **Saisonnalité :** mois et jours des feux (avec volume d'observation explicite), sans déduire une causalité météo.
5. **Météo exploratoire :** 240 jours valides seulement, matrice des seuils jaune/orange, incertitude sur J+1, 92 journées avec feu sans météo.
6. **Comparaison externe :** seulement après harmonisation des périodes, définitions et unités.

**Sorties attendues :** tableaux de contrôle, visualisations exploratoires, fiches de conclusion par question, liste des décisions permises/interdites par les données.

## 7. Étude ouverte et sources complémentaires à qualifier

**Recherche métier :** documentation SDIS, préfecture et prévention des feux de forêt ; distinguer prévention, surveillance, accessibilité et intervention. Présenter les recommandations sourcées et les éventuels désaccords comme des hypothèses à examiner, non comme des faits déduits de BDIFF.

| Besoin non couvert | Source externe candidate | Indicateur potentiel / précaution |
|---|---|---|
| Distinguer zones forestières proches des enjeux humains | INSEE population communale ; IGN BD TOPO bâtiments | Exposition de population/bâtiments ; nécessite calcul spatial contrôlé, pas simple jointure par commune. |
| Comprendre l'accessibilité des massifs | IGN routes et pistes, documents DFCI publics lorsque disponibles | Accessibilité théorique ; ne pas déduire un temps réel d'intervention. |
| Qualifier les types de forêt et l'occupation du sol | IGN BD Forêt, documentation des classes | Surface boisée selon une nomenclature explicitée ; examiner l'inclusion des classes non arborées. |
| Vérifier la robustesse géographique | Contours communaux de meilleure précision ou ADMIN EXPRESS | Analyse de sensibilité des intersections / superficies calculées. |
| Estimer les coûts / ROI | Données budgétaires et de mobilisation réellement comparables, si autorisées | ROI possible ultérieurement seulement ; ne pas inventer coûts ou économies. |
| Compléter la météo | Documentation et archives Météo-France, éventuelles stations et indices | Vérifier échéance, saison, sens des niveaux, disponibilité temporelle et granularité. |

**Références de départ :** BDIFF https://bdiff.agriculture.gouv.fr/incendies ; IGN BD Forêt https://geoservices.ign.fr/bdforet ; Météo des forêts https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets ; INSEE https://www.insee.fr/fr/information/2560452. Les données complémentaires ci-dessus sont des **pistes de recherche**, pas des fichiers déjà acquis.

## 8. Plan de restitution et solutions

- **Diagnostic :** les tendances 2021–2025, les communes concernées, les superficies et les incertitudes.
- **Comparaison territoriale :** classement explicable selon plusieurs indicateurs, sans score opaque ou poids arbitraires.
- **Météo :** analyse séparée du danger départemental, de sa couverture et des limites d'évaluation.
- **Aide à la décision :** communes à examiner, justification, sources et degré de confiance ; validation par les responsables métier.
- **ROI :** reporté à une phase plus mature, après accès à des données opérationnelles et à un scénario contrefactuel crédible.

**Outil de restitution choisi :** Streamlit + Plotly. Les anciens passages « Power BI » sont à actualiser dans les autres documents, sans supprimer les maquettes existantes tant qu'elles sont utiles à la discussion.

## 9. Questions de validation en équipe

- Le professeur valide-t-il la priorisation territoriale comme décision principale et l'étude de seuil comme annexe exploratoire ?
- Souhaite-t-on traiter seulement les feux de forêt (`Type de feu : F`) ou un périmètre élargi ?
- Peut-on disposer d'informations opérationnelles fiables (patrouilles, accès, moyens), ou reste-t-on strictement en données ouvertes ?
- La méthode « RACER » a-t-elle une définition particulière dans le cours ? Reprendre exactement celle du professeur plutôt que supposer un acronyme.
