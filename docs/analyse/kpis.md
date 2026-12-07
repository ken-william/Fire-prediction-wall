# Analyse décisionnelle et catalogue de KPIs — SDIS 77

**Auteure :** Linda MAKAMTA  
**Rôle :** Responsable Data Analytics, KPIs & BI  
**Projet :** Prévention et détection des feux de forêt en Seine-et-Marne  
**Formation :** HETIC MD5 — 2026/2027

## 1. Décision à éclairer (méthode GQM)

**Décideur :** Direction du SDIS 77.  
**Horizon :** préparation de l'été 2027.  
**Option A :** renforcer les moyens à partir du niveau orange.  
**Option B :** renforcer les moyens à partir du niveau jaune.  
**Option C :** dispositif gradué et territorialisé, **sous réserve** de données et de moyens suffisants.

**Question de décision :** Quelle stratégie de déploiement territorial et quel seuil de vigilance permettent de couvrir les journées avec feu tout en limitant la mobilisation, compte tenu de la répartition des dommages observés ?

**Objectif GQM :** aider le SDIS 77 à répartir les ressources et ajuster le seuil.  
**Questions GQM :** (G1) Où se concentrent les dommages et départs de feu ? (G2) Quel seuil couvre les journées avec feu pour quelle mobilisation ? (G3) Les conclusions sont-elles robustes ?

## 2. Catalogue de 15 indicateurs candidats

| ID | Indicateur | Définition / calcul | Question(s) | Catégorie et usage |
|---|---|---|---|---|
| K01 | Nombre de feux | Nombre **distinct** d'événements identifiés (selon clé fiable) | QA1, QA2, QA6, QA7 | Résultat observé ; pilotage |
| K02 | Surface brûlée totale (ha) | Somme des surfaces parcourues vérifiées | QA1, QA2, QA7, QA9 | Résultat ; pilotage |
| K03 | Surface brûlée / 1 000 ha boisés | K02 / superficie boisée (ha) × 1 000 | QA1, QA5, QA10 | **KPI de décision territorial** |
| K04 | Feux / 100 km² | K01 / surface du territoire (km²) × 100 | QA5 | Comparatif territorial ; contexte de normalisation |
| K05 | Jours avec feu | Nombre de dates distinctes avec au moins un feu dans la période et la zone comparables | QA3, QA6 | Opérationnel |
| K06 | Sensibilité du seuil (%) | Jours avec feu **et** alerte / jours avec feu observables × 100 | QA3, QA4, QA8, QA10 | **KPI de pilotage** du seuil |
| K07 | Jours de mobilisation potentielle | Nombre de jours météo valides avec danger ≥ seuil | QA4 | **KPI de pilotage** opérationnel |
| K08 | Part des alertes sans feu (%) | Jours avec alerte sans feu enregistré / jours avec alerte × 100 | QA3, QA4 | Pilotage complémentaire ; ne pas appeler « erreur météo » |
| K09 | Part des feux de moins de 1 ha (%) | Incendies avec surface < 1 ha / incendies à surface connue × 100 | QA7 | Contexte de gravité / proxy prudent |
| K10 | Évolution annuelle (%) | (Valeur N − valeur N−1) / valeur N−1 × 100 si N−1 ≠ 0 | QA2, QA6 | Tendance ; non calculable en cas de base nulle |
| K11 | Concentration Top 5 communes (%) | Surface brûlée dans les 5 communes les plus touchées / surface brûlée totale × 100 | QA9 | **Complément ajouté** |
| K12 | Médiane quinquennale de K03 | Médiane des 5 taux annuels calculables de K03 | QA10 | **Complément ajouté** ; robustesse |
| K13 | Stabilité du Top 10 | Taille de l'intersection des deux Top 10 / taille de l'union × 100 (indice de Jaccard) | QA10 | **Complément ajouté** ; robustesse |
| K14 | Surface moyenne par feu (ha) | K02 / K01 sur les seuls feux avec surface connue (et compte correspondant) | QA7 | Complément analytique |
| K15 | Part des jours avec feu sous le seuil (%) | Jours avec feu et **sans** alerte / jours avec feu observables × 100 | QA8 | Complément seuil ; égal à 100 − K06 sur même périmètre |

Les lignes K11 à K13 correspondent aux trois indicateurs supplémentaires convenus. K14 et K15 sont des **mesures dérivées** utiles pour les questions QA7 et QA8 ; elles n'ajoutent pas de nouveaux objectifs stratégiques.

## 3. Classification et tri des indicateurs

**Maillon de la chaîne de résultats :** K07 relève des *réalisations/moyens potentiels* ; K01, K02, K03, K04, K05, K09, K10, K11, K12, K13, K14 relèvent des *résultats observés ou de leur lecture* ; K06, K08 et K15 sont des mesures d'**adéquation du seuil**, pas des impacts causaux de la prévention.

**Amont/aval :** K07 est plutôt amont ; les autres sont principalement aval / évaluation historique.  
**Levier/contexte :** choisir le seuil influence directement K07 et les alertes calculées ; il ne modifie pas mécaniquement les feux passés. La météo, la surface boisée et la saison sont des variables de contexte.

**Tri pour la direction :**
- **À retenir au premier plan :** K03, K06 et K07.
- **À afficher en soutien :** K01, K02, K05, K08, K11, K12 et K15.
- **À réserver à l'exploration/tests :** K04, K09, K10, K13, K14.

**Test d'actionnabilité :** si K03 double dans une commune (à qualité égale), la direction réexamine la priorité territoriale ; si K06 chute à seuil fixe, elle réévalue le seuil ; si K07 double, elle vérifie la faisabilité de la charge de mobilisation. K09 et K10 ne doivent pas, isolément, déclencher un arbitrage ; ils sont conservés comme contexte analytique.

**Critères RACER à surveiller :** fiabilité/comparabilité pour K03 (surface boisée et périmètre BDIFF) ; crédibilité/reproductibilité pour K06 et K08 (appariement météo-feux, jours observables) ; pertinence/coût pour K07 (une journée activée ne chiffre pas un coût réel) ; robustesse pour K11 à K13 (sensibilité aux années extrêmes et aux faibles effectifs).

## 4. Trois KPIs à documenter en priorité

### D1 — KPI territorial de décision : K03
- **Définition :** surface brûlée rapportée à la surface forestière, en ha / 1 000 ha boisés.
- **Formule :** `1000 × SUM(surface_brulee_ha) / surface_boisee_ha_territoire`.
- **Sources :** BDIFF (événements et superficies brûlées) + IGN (surface boisée).
- **Décision :** prioriser les communes/secteurs, avec lecture des effectifs et de la gravité.
- **Prudence :** ne pas additionner une surface forestière communale une fois **par incendie** ; choisir et documenter une photographie stable du couvert forestier.

### P1 — KPI de pilotage : K06
- **Définition :** pourcentage de journées avec feu effectivement couvertes par le niveau de vigilance testé.
- **Formule :** `100 × VP / (VP + FN)` ; VP = jour avec feu et danger ≥ seuil ; FN = jour avec feu sous le seuil.
- **Sources :** BDIFF + archives de la Météo des forêts, jointes par **département + date de validité**.
- **Décision :** comparer jaune/orange, sans prétendre prédire exactement une éclosion.

### P2 — KPI de pilotage : K07
- **Définition :** nombre de journées où le seuil est atteint, sur les jours de prévision réellement observables.
- **Formule :** `COUNT DISTINCT(date_validite lorsque niveau_danger ≥ seuil)` pour le territoire fixé.
- **Source :** archives de la Météo des forêts.
- **Décision :** vérifier si l'effort requis est supportable.

## 5. Équations et compromis

- `K03 = (K01 × surface_moyenne_par_feu / surface_boisee) × 1000` : **exact** si K01 et la moyenne ne prennent en compte que les mêmes événements de surface connue que K02.
- `Jours avec feu = VP + FN` : **exact** si toutes les journées avec feu appartiennent à une seule classe d'alerte et que la météo correspondante existe.
- `Jours de prévision valides = VP + FP + FN + VN` : **exact** sur un même ensemble de journées observées, avec la convention feu présent/absent et alerte oui/non.
- K06 et K07 forment un **compromis** : sensibilité élevée contre nombre potentiel de journées mobilisées. Aucun coût en euros n'est présenté sans hypothèse budgétaire sourcée.

## 6. Traduction en Power BI

- **Page 1 — Diagnostic territorial :** carte, K01, K02, K03, K11 ; sélecteurs année, commune, département.
- **Page 2 — Seuils :** K06, K07, K08, K15 et matrice VP/FP/FN/VN ; comparaison jaune/orange, uniquement sur jours alignés.
- **Page 3 — Comparaisons :** K04, K10, K12, K13 ; comparaisons temporelles et géographiques homogènes.

## 7. Sources et faisabilité (à valider à l'ouverture des fichiers)

| Producteur | Jeu / accès | Champs à rechercher | Contrôle obligatoire |
|---|---|---|---|
| Ministère chargé de l'Agriculture | BDIFF — https://bdiff.agriculture.gouv.fr/incendies | identifiant, date, code commune, surface brûlée | couverture, doublons, unités, champs incomplets |
| Météo-France | Archives de la Météo des forêts — https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets | date de validité, département, niveau de danger, éventuelle échéance | saisons couvertes, unicité département-jour-échéance |
| IGN | BD Forêt V2 — https://www.data.gouv.fr/datasets/bd-foret-r | polygones de forêt, classes et superficies calculées | découpage communal, système de projection, année |
| INSEE | Code officiel géographique — https://www.insee.fr/fr/information/2560452 | code commune et rattachement département | changements de code, jointures non appariées |

**Les champs ci-dessus sont logiques et non des noms de colonnes garantis.** Avant le calcul, compléter pour chaque jeu : nom exact de la ressource, lien du fichier téléchargé, années observées, maille, part de valeurs renseignées, nombre de lignes perdues à la jointure et date d'extraction.

## 8. Travaux restant à faire

- Calculer au moins le KPI territorial sur les **cinq dernières années complètes exploitables** à partir de deux sources jointes ; produire brute, dénominateur et valeur normalisée.
- Fournir moyenne, médiane, poids de l'année ou de l'événement dominant, test de sensibilité et limites.
- Compléter les trois fiches KPI complètes après vérification des données.
- Produire le rapport Power BI et des recommandations étayées, puis faire relire par Mike, Harald et Théo.

**Statut :** catalogue et spécifications ; aucune valeur réelle calculée à ce stade.
