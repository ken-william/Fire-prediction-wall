# Questions analytiques — Prévention des feux de forêt (SDIS 77)

**Auteure :** Linda MAKAMTA  
**Rôle :** Responsable Data Analytics, KPIs & BI  
**Formation :** HETIC MD5 — 2026/2027  
**Décideur :** Direction du SDIS 77  
**Horizon :** préparation de la saison estivale 2027  
**Périmètre principal :** Seine-et-Marne (77), avec comparaisons Île-de-France et France

## 1. Problématique

Où concentrer les moyens humains et financiers pour prévenir les départs de feu et à partir de quel niveau de la Météo des forêts déclencher un dispositif renforcé, compte tenu des risques observés, de la qualité des données et des contraintes de mobilisation ?

## 2. Dix questions analytiques liées à une décision

| ID | Question analytique | Décision associée | Indicateurs du catalogue | Sources envisagées |
|---|---|---|---|---|
| QA1 | Quelles communes concentrent les départs de feu et les surfaces brûlées, y compris après normalisation par la surface boisée ? | Prioriser les secteurs de prévention | K01, K02, K03 | BDIFF, IGN |
| QA2 | Comment le nombre de feux et la surface brûlée évoluent-ils sur les cinq dernières années complètes exploitables ? | Ajuster les moyens selon les tendances, sans confondre tendance et causalité | K01, K02, K10 | BDIFF |
| QA3 | Quelle est la fréquence des journées avec feu à chacun des niveaux de la Météo des forêts ? | Évaluer la pertinence de l'indice météorologique | K05, K06, K08 | BDIFF, Météo-France |
| QA4 | Quel seuil (jaune ou orange) couvre le plus de journées avec feu pour une charge de mobilisation acceptable ? | Choisir le déclenchement du dispositif renforcé | K06, K07, K08 | BDIFF, Météo-France |
| QA5 | Comment le 77 se situe-t-il par rapport aux autres départements franciliens et à la France, avec des taux comparables ? | Justifier un niveau de priorité régional/national | K03, K04 | BDIFF, IGN, INSEE |
| QA6 | Quels mois et périodes concentrent les départs de feu, en tenant compte du nombre de jours observés ? | Planifier saisonnalité des patrouilles et sensibilisation | K01, K05, K10 | BDIFF, calendrier |
| QA7 | Les communes où les feux sont nombreux sont-elles également celles où la surface moyenne par feu est la plus élevée ? | Distinguer prévention des éclosions et préparation à la propagation | K01, K02, K09, K14 | BDIFF |
| QA8 | Quelle part des journées avec feu se produit sous les niveaux faible ou modéré, ou sous le seuil orange ? | Vérifier les risques de non-déclenchement | K06, K15 | BDIFF, Météo-France |
| QA9 | Quelle part de la surface brûlée est concentrée dans les cinq communes les plus touchées ? | Arbitrer moyens concentrés ou répartis | K11, K02 | BDIFF, INSEE |
| QA10 | Les priorités territoriales et la comparaison des seuils résistent-elles au choix de la période et du dénominateur ? | Retenir une recommandation robuste | K12, K13, K03, K06 | BDIFF, IGN, INSEE, Météo-France |

**Nota :** les questions QA3, QA4 et QA8 comparent des journées de même périmètre et de même saison d'observation ; la Météo des forêts est une appréciation du danger, non une prédiction certaine de départ de feu. La disponibilité des données détermine quelles questions seront entièrement calculables.

## 3. Périmètres, granularités et hypothèses

- **Incendies :** grain *événement* ; date, code commune, surface et identifiant à contrôler sur BDIFF.
- **Danger météo :** grain *département × jour de validité de la prévision* ; distinguer la date de publication de la date visée et, si nécessaire, les échéances J+1/J+2.
- **Territoires :** code INSEE commune, code département et surfaces communales/boisées ; homogénéiser géographie et millésimes.
- **Historique des feux :** fenêtre d'étude candidate 2021–2025 ; confirmer exhaustivité et période de collecte.
- **Analyse météo :** uniquement les saisons effectivement publiées, comparables et communes à BDIFF et aux archives météo (à partir de 2023 si couvertes).
- **Comparaisons :** présenter les nombres bruts et les métriques normalisées ; ne pas assimiler une surface municipale totale à une surface forestière.

## 4. Restitution décisionnelle attendue

1. **Page Power BI « Diagnostic territorial » :** carte, nombre de feux, ha brûlés, taux normalisés, concentration du Top 5.
2. **Page « Seuils et mobilisation » :** comparaison jaune/orange, matrice des journées avec/sans feu, sensibilité et jours mobilisés.
3. **Page « Comparaisons et robustesse » :** chronologie, comparaison du 77 avec les autres départements et tests de sensibilité.

## 5. Limites et validations

- Les feux enregistrés ne couvrent pas forcément tous les feux de végétation ou agricoles : vérifier le périmètre BDIFF.
- Une journée d'alerte sans incendie ne prouve pas une « mauvaise prévision », surtout si la prévention a fonctionné.
- La maille départementale d'un indice ne permet pas, à elle seule, de valider un déclenchement par massif ou commune.
- Les indicateurs ne démontrent pas un effet causal des patrouilles sur les dommages.
- Documenter pour chaque calcul les années observées, les lignes manquantes, les clés de jointure, l'origine des données et la sensibilité des conclusions.

**Statut :** spécification des 10 questions ; calculs et valeurs à réaliser sur les données réelles.
