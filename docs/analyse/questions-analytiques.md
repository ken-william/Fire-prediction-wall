# Questions analytiques — SDIS 77 (recadrage SMART)

**Auteure :** Linda MAKAMTA  
**Projet :** Prévention des feux de forêt en Seine-et-Marne  
**Version :** 8 décembre 2026 — proposition à valider en équipe  
**Décideur cible :** SDIS 77, validation métier nécessaire  
**Horizon :** préparation de la saison 2027

## 1. Problématique SMART

> Comment élaborer, à partir des données ouvertes 2021–2025 sur les incendies de Seine-et-Marne et des surfaces forestières communales, un diagnostic reproductible permettant de comparer les communes, d'identifier les territoires à examiner en priorité pour la prévention et de documenter les limites des indicateurs de danger météorologique disponibles en 2024–2025, en vue de préparer la saison 2027 ?

**Décision principale :** quels territoires doivent être examinés en priorité, compte tenu des événements observés, de l'exposition forestière et des incertitudes ?

**Décision secondaire / exploratoire :** quels compromis théoriques apparaissent pour les seuils météorologiques jaune/orange, sans recommander automatiquement un déploiement de moyens ?

**Références :** `cadrage-smart-etude-ouverte.md`, `kpis.md`, `arbre-kpis.md`, `fiches-kpis.md`.

## 2. Dix questions d'analyse ciblée

| ID | Question analytique reformulée | Décision ou enseignement attendu | KPI candidats | Faisabilité et garde-fou |
|---|---|---|---|---|
| QA1 | Quelles communes concentrent les feux déclarés entre 2021 et 2025 ? | Repérer des territoires à examiner | K01, K11 | BDIFF disponible ; nombre faible à contextualiser. |
| QA2 | Les communes qui concentrent les feux sont-elles aussi celles où la surface parcourue est la plus élevée ? | Différencier fréquence et impact | K01, K02, K14 | La surface parcourue n'est pas nécessairement forestière. |
| QA3 | Le classement territorial change-t-il lorsqu'on rapporte les superficies aux hectares boisés ? | Éviter les classements dominés par la taille forestière | K03, K12 | Corriger/qualifier le numérateur et vérifier les surfaces forestières, les classes et millésimes. |
| QA4 | Les communes considérées prioritaires le restent-elles selon l'année ou en retirant l'événement le plus important ? | Tester la stabilité des priorités | K10, K12, K13 | Comparer des règles de classement homogènes ; années à faibles effectifs. |
| QA5 | Quels mois et quelles périodes présentent davantage de feux dans l'historique ? | Éclairer le calendrier de prévention | K01, K05 | Distinguer saisonnalité et effet de couverture/collecte. |
| QA6 | Quelle part de la surface parcourue totale provient des cinq communes les plus touchées ? | Évaluer concentration contre dispersion | K02, K11 | Fixer période et définition de surface ; ne pas confondre avec aléa futur. |
| QA7 | Quels territoires cumulent fréquence des feux, surface concernée et exposition forestière, sans score arbitraire ? | Produire une shortlist explicable à valider avec le métier | K01, K02, K03 | Comparaison multicritère transparente, avec incertitude et aucun seuil inventé. |
| QA8 | Sur les dates météo réellement disponibles, quels niveaux de danger coïncident avec les jours de feu ? | Comprendre l'association historique | K05, K06, K15 | 240 dates météo 2024–2025 ; vérifier la validité J+1 ; ne pas extrapoler aux cinq ans. |
| QA9 | Combien de journées d'alerte correspondent aux seuils jaune ou orange, et quelle couverture historique des jours avec feu offrent-ils ? | Étudier un compromis théorique vigilance/couverture | K06, K07, K08 | Pas de coût ni de mobilisation réelle ; un jour d'alerte sans feu n'est pas une erreur météorologique. |
| QA10 | Quelles informations externes manquent pour que les priorités deviennent des recommandations opérationnelles robustes ? | Définir un plan d'enrichissement des données | Qualité, robustesse et futurs KPI d'exposition/accessibilité | Rechercher INSEE, IGN BD TOPO, DFCI et données métier ; ROI non calculable en l'état. |

## 3. Résultats déjà observés (non à réinventer)

| Contrôle / constat | Résultat |
|---|---|
| BDIFF département 77, feux exportés 2021–2025 | 147 événements ; 29 en 2021, 35 en 2022, 18 en 2023, 10 en 2024, 55 en 2025 |
| Surface **parcourue** totale 2021–2025 | 24,924 ha ; maximum annuel 2022 : 10,984 ha |
| Référence forestière calculée | 507 communes ; 151 045,65 ha de formations issues de BD Forêt V2 + communes généralisées |
| Météo du 77 | 240 jours, 2024–2025, J+1 harmonisé ; 92 jours avec feu sans météo correspondante |
| K06/K07 exploratoires | Seuil jaune : 6 VP / 24 FN, 22 jours d'alerte, 20 % de sensibilité ; orange : 0 VP / 30 FN, 1 jour d'alerte, 0 % |
| Pipeline | 6 tables Gold générées ; 4 tests synthétiques réussis |

**Précautions :** la source BDIFF utilisée actuellement pour K02/K03 est `Surface parcourue (m2)`, et non `Surface forêt (m2)` ; l'intitulé « surface forestière brûlée » nécessite une nouvelle extraction/calcul. Les estimations forestières reposent sur des géométries de millésimes différents et des limites communales généralisées.

## 4. Traduction en seconde EDA

| Bloc d'analyse | Questions | Restitution envisagée |
|---|---|---|
| Qualité, définitions et provenance | QA1–QA3, QA8 | Tableau de contrôles, comparaison de champs de surface, couverture des dates |
| Distribution spatiale et temporelle | QA1, QA2, QA5, QA6 | Cartes communales avec contours, histogrammes, tendances, tableau Top 10 |
| Normalisation et stabilité | QA3, QA4, QA7 | Tableau multicritère K01/K02/K03, comparaisons annuelles, sensibilité aux extrêmes |
| Météo et seuils, en annexe | QA8, QA9 | Séries de niveau, VP/FP/FN/VN, jours de danger couverts et manquants |
| Étude ouverte et recommandations | QA10 | Sources externes à qualifier, matrice besoin/source/KPI, recommandations conditionnelles |

Les analyses doivent distinguer : **constat sur les données**, **interprétation prudente**, **décision possible**, **information manquante**.

## 5. Plan de dashboard — Streamlit + Plotly

1. **Diagnostic** : nombre de feux et surface parcourue par année ; définition des sources et limites.
2. **Territoires** : carte des communes et comparaison explicable de K01/K02/K03, avec validation du numérateur.
3. **Robustesse** : évolution des classements et sensibilités par période et choix d'indicateur.
4. **Météo exploratoire** : journées observables seulement, seuils et limites.
5. **Recommandations et données manquantes** : priorités à examiner, sources externes, hypothèses et avertissements.

Pas de score de risque probabiliste ou de ROI chiffré sans validation des données supplémentaires.

## 6. Travaux à engager dans l'ordre

1. Valider la problématique et les critères de restitution avec l'équipe et le professeur.
2. Inspecter `Surface forêt (m2)` dans BDIFF ; réconcilier la définition de K02/K03 et le pipeline.
3. Faire l'EDA ciblée, vérifier la stabilité des classements et produire une shortlist provisoire de communes.
4. Documenter les sources complémentaires candidates et l'apport attendu de chacune.
5. Mettre à jour `kpis.md`, `arbre-kpis.md` et `fiches-kpis.md` avec les résultats **validés**, puis développer le dashboard.

**Statut :** questionnement recentré ; calculs existants réutilisables sous réserve des limites ci-dessus ; validation métier et académique encore nécessaire.
