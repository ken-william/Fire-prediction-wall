# SDIS 77 — Dossier de ROI prévisionnel de l'objectif O1 (S4)

> **Synchronisation du 10/12/2026 — convention analytique prioritaire.** Le perimetre BDIFF principal du projet est **2019–2025** (221 incendies, 64 communes, 52,9133 ha parcourus, 45,7175 ha forestiers). La serie **2021–2025** (147 feux, 46 communes) reste uniquement un **sous-ensemble historique comparatif** quand elle apparait ci-dessous. Les interventions SIS couvrent **2020–2024** (551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation). La comparaison SIS/BDIFF s'effectue sur **2020–2024** (154 BDIFF). L'appariement incendies/meteo reste limite a **2024–2025** (30/56 jours, 53,57 %, 240 jours meteo). Les chiffres 2026 ne sont pas des observations BDIFF ou SIS. Les decisions, essais terrain, gains de temps et ROI operationnels ne sont pas validates par cette synchronisation.


**Cours :** Définition des KPI — HETIC MD5, Marine Prost (2026–2027)  
**Responsabilité :** Data Analytics, KPI & BI — Linda MAKAMTA  
**Version :** 10 décembre 2026  
**Statut :** simulation pédagogique conditionnelle, **non validée par le SDIS 77**. Aucun gain monétaire n'a été observé.

## 1. Objet, baseline et périmètre de la recommandation

**Objectif de rang 1 : O1**, selon `05_classement_objectifs.md`. Action chiffrée : finaliser un dispositif de **production et de contrôle de fiches territoriales homogènes** à partir des données et scripts déjà construits. Comparateur : préparation et correction manuelles des mêmes fiches avec les outils existants, sans processus supplémentaire automatisé de contrôle.

**Indicateur principal de résultat O1 : P01**, taux de fiches complètes et contrôlées ; **statut : non mesuré**. Pour chiffrer un avantage économique éventuel, utiliser un *indicateur auxiliaire à instrumenter*, **H01 = nombre annuel total d'heures de reprise/correction effectivement évitées**, sur des fiches de qualité équivalente. **H01 n'est pas calculé dans les données disponibles ; son bénéfice est hypothétique.** Garde-fou : G01, fiches rejetées après contrôle indépendant. Ne pas substituer P04 (temps de préparation du dashboard, lié à O4) à H01 : le test du dashboard du plan `04_attribution.md` concerne **une action distincte**.

**Référence mesurée :** 64 communes avec au moins un incendie sur 2019–2025 ; P02 = 64/64 communes disposant de deux métriques ; P01 = inconnu. Source interne calculée : `calculs/resultats_s3.json`. **Baseline du nombre d'heures de correction = inconnue.** Les 46 fiches/an utilisées ci-après sont une **hypothèse de volume de travail**, et non un programme de production décidé par le SDIS.

**Horizon de simulation :** 3 années complètes d'exploitation après lancement. Les montants ne sont **ni des dépenses réelles, ni un budget demandé, ni une économie déjà réalisée**. Euros constants, hors actualisation et fiscalité, en l'absence de taux arrêté.

## 2. Registre des hypothèses et statut de chaque chiffre

| Paramètre | Valeur de simulation | Statut | Source et vérification nécessaire |
|---|---:|---|---|
| Communes avec feu 2019–2025 | 64 | **Établi sur la couche analysée** | `calculs/resultats_s3.json` ; ne prouve pas une production annuelle de 46 fiches |
| Fiches traitées par an | 46 | **Hypothèse** | Volume égal au nombre historique de communes, à valider avec le métier |
| Coût complet d'une heure de travail | 35 € / h | **Hypothèse illustrative** | À remplacer par coût marginal documenté, pas simplement le salaire brut |
| Travail initial supplémentaire | 30 h | **Hypothèse** | Temps de mise en conformité et automatisation *restant à faire* ; exclut les travaux déjà réalisés |
| Relecture/maintenance/mesure annuelle | 10 h / an | **Hypothèse** | Temps incrémental ajouté par la recommandation, y compris suivi P01/H01/G01 |
| Autres coûts récurrents monétaires | 0 € dans l'exemple | **Hypothèse provisoire** | Hébergement, sécurité, habilitations, formation, gestion des versions : à chiffrer si pertinents |
| Heures de reprise évitées par fiche | 0,25 / 0,75 / 1,50 h | **Hypothèses** | Prudent / central / optimiste ; à mesurer par comparaison sur dossiers équivalents |
| Taux de fiches conformes P01, taux rejetées G01 | Inconnus | **Non mesurés** | Registre de fiches et contrôle indépendant à instituer |

**Attention au coût caché :** les 10 h annuelles supposées comprennent formation/maintenance/mesure à titre de simplification pédagogique. Si un coût additionnel est identifié, **l'ajouter**, ne pas le masquer dans « zéro ». Ne pas compter les heures de développement déjà engagées avant la décision (coûts irrécupérables).

## 3. Coûts supplémentaires par rapport à la baseline

- **Initial :** 30 h × 35 €/h = **1 050 €** (hypothèse), payable en année 1.
- **Récurrent :** 10 h × 35 €/h = **350 €/an** (hypothèse), soit 1 050 € sur 3 ans.
- **Caché :** hébergement, gestion des versions, formation, contrôles qualité, conformité et indisponibilité ; **non évalué en dehors des 10 h regroupées**. Cette lacune peut sous-estimer les coûts.
- **Coût simulé total sur 3 ans :** **2 100 €**, seulement sous ces hypothèses. Les calculs devront être révisés après devis ou chronométrage.

## 4. Bénéfices et plafond

- **Direct potentiel :** heures de correction manuelle évitées, valorisées selon **H01 × coût horaire**, à qualité de fiche au moins équivalente (G01). **Non observé**.
- **Coûts évités potentiels :** reprises et corrections supplémentaires évitées, mais **ne pas les compter deux fois** si elles sont déjà incluses dans H01.
- **Non monétaires :** meilleure traçabilité, cohérence des définitions et qualité de diagnostic (suivi par P01/G01). Pas de monétisation arbitraire de vies, d'hectares ou d'incendies évités.
- **Plafond vérifiable :** H01 ne peut excéder le temps de reprise/correction réellement dépensé dans la baseline. **Ce temps n'a pas été mesuré : plafond monétaire indéterminable avec les données actuelles.** Les valeurs des scénarios ne sont pas un plafond démontré.

Formule des bénéfices annuels simulés : `46 fiches/an × heures économisées par fiche × 35 €/h`. Aucune recette n'est supposée.

## 5. Scénarios de ROI sur 3 ans

| Scénario | Gain de reprise supposé | Bénéfice annuel hypothétique | Bénéfice 3 ans | Coût 3 ans | Flux net cumulé | ROI prévisionnel |
|---|---:|---:|---:|---:|---:|---:|
| Prudent | 0,25 h/fiche | 402,50 € | 1 207,50 € | 2 100 € | −892,50 € | **−42,50 %** |
| Central | 0,75 h/fiche | 1 207,50 € | 3 622,50 € | 2 100 € | 1 522,50 € | **72,50 %** |
| Optimiste | 1,50 h/fiche | 2 415 € | 7 245 € | 2 100 € | 5 145 € | **245,00 %** |

`ROI = (bénéfices sur 3 ans − coûts supplémentaires sur 3 ans) / coûts supplémentaires sur 3 ans`.

**Interprétation conditionnelle :** le scénario central est positif **uniquement si** ces gains et ces coûts hypothétiques se réalisent ; il ne constitue **pas** une preuve de rentabilité. Le scénario prudent montre que le projet peut ne pas couvrir ses coûts.

## 6. Échéancier explicite — scénario central

| Année | Coût initial | Coût récurrent | Bénéfice potentiel | Flux net de l'année | Cumul net |
|---|---:|---:|---:|---:|---:|
| 1 | 1 050 € | 350 € | 1 207,50 € | −192,50 € | −192,50 € |
| 2 | 0 € | 350 € | 1 207,50 € | +857,50 € | +665 € |
| 3 | 0 € | 350 € | 1 207,50 € | +857,50 € | +1 522,50 € |

**Délai de retour simulé :** le cumul passe au-dessus de zéro en **année 2** si le dispositif est prêt dès l'année 1 et si le bénéfice annuel entier apparaît dès cette année. **Hypothèse optimiste de calendrier** : si déploiement progressif, réduire les bénéfices de l'année 1 et recalculer le délai. Aucun paiement n'est enregistré par le SDIS.

## 7. Sensibilité et hypothèse critique

**Seuil de rentabilité analytique**, en faisant varier seulement le temps de reprise évité par fiche, les autres hypothèses restant fixes :

`h* = 2 100 € / (3 ans × 46 fiches/an × 35 €/h) = 0,4348 heure par fiche`, soit **environ 26,1 minutes** évitées par fiche.

- Sous **26,1 min par fiche** (à ces coûts/volumes constants), ROI négatif.
- Au-dessus de **26,1 min par fiche**, ROI positif.
- Le scénario central suppose **45 minutes** : baisse de **42,0 %** environ du gain supposé pour atteindre le point de bascule.

**Autres sensibilités, un paramètre à la fois** (scénario central) :

| Paramètre modifié seul | Nouvelle hypothèse | Coût total / bénéfice total 3 ans | ROI | Lecture |
|---|---:|---:|---:|---|
| Heures évitées par fiche | 0,40 h | 2 100 € / 1 932 € | **−8,00 %** | La conclusion bascule |
| Volume de fiches | 30/an | 2 100 € / 2 362,50 € | **+12,50 %** | Reste positif dans cette variante |
| Coût initial | 50 h au lieu de 30 h | 2 800 € / 3 622,50 € | **+29,38 %** | Positif, mais plus fragile |
| Maintenance et mesure | 20 h/an au lieu de 10 h/an | 3 150 € / 3 622,50 € | **+15,00 %** | Positif, mais plus fragile |

Pour le jeu de variations choisi, **le gain de reprise par fiche** est le paramètre qui fait basculer le ROI dans la zone explorée. Il faudrait vérifier aussi tous les seuils de bascule des autres paramètres avant d'affirmer formellement que c'est l'hypothèse critique *globale*.

## 8. Attribution, plan de vérification et décision

Le calcul financier doit être confronté à **une comparaison avant/après sur des fiches de difficulté similaire**, avec méthode manuelle versus protocole de contrôle de l'objectif O1 ; horodatage des reprises/corrections, volume annuel de fiches, temps de contrôle et qualité. Compléter le plan `04_attribution.md` pour traiter **O1/H01**, car ce fichier porte actuellement sur **O4/P04**, test distinct du dashboard.

**Condition de validation du bénéfice :** constater une réduction crédible des heures de reprise H01, sans détérioration de G01 ni baisse de P01, après prise en compte des différences entre communes, testeurs, versions de données et de l'effet d'apprentissage. Sans mesures comparatives, le bénéfice reste supposé.

**Décision à prendre :** mesurer d'abord H01 et les coûts incrémentaux réels ; actualiser les scénarios ; retenir le dispositif uniquement si la qualité des fiches est conforme et si le gain économique *ou* le bénéfice non monétaire justifie les coûts. Ne pas dire que l'action évite un nombre déterminé d'incendies.

## 9. Journal de décisions à reporter dans `07_decisions.md`

- **D-S4-05 (proposée) :** O1 comme recommandation de rang 1 pour la simulation ROI ; statut provisoire.
- **D-S4-06 (hypothèse pédagogique) :** horizon 3 ans ; 46 fiches/an ; 35 €/h ; 30 h initiales ; 10 h/an récurrentes ; gains 0,25/0,75/1,50 h par fiche ; **aucun montant sourcé auprès du SDIS**.
- **D-S4-07 :** instrumenter H01, P01 et G01 avant toute affirmation de bénéfice ; compléter le plan d'attribution O1.
- **D-S4-08 :** ne pas comptabiliser les feux évités, les moyens non mobilisés ou les hectares préservés comme bénéfices financiers avec la donnée actuelle.


## Note de coherence des hypotheses du ROI — 10/12/2026

**64 communes** est le nombre observe sur la periode BDIFF 2019–2025. **46 fiches/an**, utilisees dans le scenario de ROI ci-dessus, reste une **hypothese pedagogique independante de volume annuel** ; elle ne doit pas etre transformee automatiquement en 64 fiches/an. Les couts, le point mort et les scenarios restent des simulations sans mesure de productivite terrain.
