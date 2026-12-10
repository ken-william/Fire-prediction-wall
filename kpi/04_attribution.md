# SDIS 77 — Plan d'attribution de la recommandation (S3)

> **Synchronisation du 10/12/2026 — convention analytique prioritaire.** Le perimetre BDIFF principal du projet est **2019–2025** (221 incendies, 64 communes, 52,9133 ha parcourus, 45,7175 ha forestiers). La serie **2021–2025** (147 feux, 46 communes) reste uniquement un **sous-ensemble historique comparatif** quand elle apparait ci-dessous. Les interventions SIS couvrent **2020–2024** (551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation). La comparaison SIS/BDIFF s'effectue sur **2020–2024** (154 BDIFF). L'appariement incendies/meteo reste limite a **2024–2025** (30/56 jours, 53,57 %, 240 jours meteo). Les chiffres 2026 ne sont pas des observations BDIFF ou SIS. Les decisions, essais terrain, gains de temps et ROI operationnels ne sont pas validates par cette synchronisation.


**Cours :** Définition des KPI — HETIC MD5, Marine Prost (2026–2027)  
**Responsabilité :** Data Analytics, KPI & BI — Linda MAKAMTA  
**Version :** 10 décembre 2026 — protocole proposé, non déployé ni validé par le SDIS 77.  
**Documents liés :** `kpi/01_diagnostic_objectifs.md`, `kpi/02_fiches_indicateurs.md`, `kpi/calculs/resultats_s3.json`.

## 1. Action, effet recherché, indicateur, référence et bruit

**Action évaluée :** utiliser les fiches territoriales et le dashboard Streamlit pour préparer un diagnostic communal du SDIS 77, au lieu de la méthode de compilation manuelle actuelle (à décrire lors du pilote).

**Objectif associé :** O4 — tester la valeur d'usage du dashboard avant toute généralisation. **Indicateur principal :** P04, temps médian de préparation d'une fiche conforme, en minutes. **Garde-fou :** G01, part des fiches rejetées ou nécessitant correction lors d'un contrôle indépendant ; compléter par le nombre de corrections et la présence des informations obligatoires (P01).

**Variation attendue :** réduction du temps de préparation à qualité au moins équivalente. **Amplitude attendue : hypothèse non chiffrée** ; elle devra être fixée avant le pilote à partir d'une référence mesurée et d'un coût d'utilisation estimé. Ne pas annoncer un pourcentage de gain aujourd'hui.

**Référence :** temps médian observé avec la méthode manuelle, sur des dossiers de difficulté comparable. **Statut : non mesuré**. **Bruit : non estimable** à ce jour, faute de mesures répétées homogènes et de prise en compte des différences entre agents/dossiers.

**Données déjà calculées, qui ne mesurent pas l'effet du dashboard :** 221 feux et 64 communes sur 2019–2025 ; P02 = 64/64 communes comparables sur deux métriques ; P03 = 30/56 jours avec feu appariables à la météo de 2024–2025, soit 53,57 %. Sources : fichier versionné `kpi/calculs/resultats_s3.json`, produit sur les tables Gold locales. Aucune de ces valeurs ne prouve un gain de temps ni une prévention effective d'incendie.

## 2. Pourquoi un changement de P04 ne prouverait pas automatiquement un effet

| Explication possible | Ce qu'on observerait si elle était vraie | Comment vérifier |
|---|---|---|
| Le dashboard accélère la production de fiches | Pour des dossiers comparables, le même testeur termine plus vite avec le dashboard, sans augmentation des rejets | Comparaison croisée et chronométrée des deux méthodes ; contrôle de qualité indépendant |
| Les testeurs apprennent pendant les essais | Les dernières fiches sont plus rapides quelle que soit la méthode | Alterner l'ordre des méthodes, prévoir une prise en main standard, conserver l'ordre d'exécution |
| Les communes ne demandent pas le même travail | Les dossiers simples sont plus rapides, indépendamment de l'outil | Apparier les dossiers selon volume de feux, qualité des données, nombre de sources et complexité géographique |
| Les données ou la définition des fiches ont changé | Un écart apparaît en même temps qu'un changement de version, de période ou de champs | Figer le jeu de données, la version du code et la grille de conformité durant le test ; journaliser les écarts |
| Une différence relève du hasard ou du bruit | L'écart varie selon les testeurs ou disparaît sur des répétitions | Répéter les essais, publier dispersion/intervalle d'incertitude et effectifs ; ne pas conclure sur un cas isolé |
| Le temps baisse au prix d'une qualité moindre | P04 baisse mais G01 ou le nombre de corrections augmente | Relire les livrables sans connaître la méthode utilisée |

## 3. Point de comparaison et test de comparabilité

**Unité d'observation :** une fiche de diagnostic pour une commune, produite par une personne selon une méthode et sur une version de données figée.

**Comparaison proposée :** méthode manuelle (groupe témoin) versus dashboard (groupe testé). Prévoir, si possible, les mêmes personnes avec les deux méthodes, sur des dossiers appariés, et alterner l'ordre d'utilisation : groupe A manuel puis dashboard ; groupe B dashboard puis manuel. Une même fiche ne doit pas être simplement refaite de mémoire après le premier essai.

**Test préalable de comparabilité :** décrire et comparer nombre d'événements historiques, surface boisée, présence de valeurs manquantes, volume des éléments à vérifier, et expérience des testeurs. Documenter les écarts restants. Si les dossiers ne sont pas suffisamment comparables, ne pas interpréter la différence comme un effet causal établi.

**Limite actuelle :** aucune mesure de la méthode manuelle et aucune répartition test/témoin ne sont présentes dans les tables Gold ; le plan reste prospectif. Il n'est pas affirmé que des agents du SDIS ont réalisé l'essai.

## 4. Données à recueillir et calcul

Créer un journal d'essai avec au minimum :

| Champ | Définition / contrôle |
|---|---|
| `essai_id`, `fiche_id`, `code_insee` | Identifiants uniques de la tâche et de la commune |
| `testeur_id`, `experience` | Tester l'effet de l'expérience, avec identifiants pseudonymisés |
| `methode` | `manuel` ou `dashboard` |
| `ordre_passage`, `version_donnees`, `version_outil` | Détecter apprentissage et changements de périmètre |
| `debut`, `fin`, `duree_min` | Horodatages et durée positive, pauses traitées selon règle préalablement fixée |
| `fiche_conforme`, `nb_corrections`, `motif_rejet` | Vérification indépendante de la qualité |
| `niveau_complexite`, `commentaires` | Critères documentés avant la mesure |

**Calcul P04 :** médiane des `duree_min` parmi les fiches évaluées selon une règle identique de conformité et de gestion des rejets. Publier aussi les médianes de **toutes** les tentatives et les durées des reprises, afin de ne pas cacher le coût des erreurs.

**Différence descriptive :** `médiane_minutes_dashboard - médiane_minutes_manuel` ; une différence négative signifie un temps moindre sous dashboard. Pour des tâches appariées, calculer en complément les différences par paire et leur médiane. Ne pas sommer des médianes comme des heures réellement économisées.

**Contrôle de qualité G01 :** `100 × fiches rejetées / fiches soumises`, pour chaque méthode, avec mêmes critères de validation.

## 5. Règle de lecture fixée avant l'observation

- **Condition nécessaire de bénéfice opérationnel :** temps de préparation plus faible avec dashboard **et** taux de rejet non dégradé selon une marge de non-infériorité à fixer avec le responsable métier **avant** les essais.
- **Condition de conclusion :** nombre suffisant d'essais comparables, données et méthode figées, effet cohérent dans les deux ordres de passage ; l'incertitude et la variabilité devront être documentées. Le gain minimal jugé utile sera défini avant le test au regard du coût de maintenance et de contrôle.
- **Si la qualité se dégrade, si la comparabilité est insuffisante ou si l'incertitude est trop grande :** conclure « effet non démontré » et envisager une amélioration ou un nouveau test.
- **Aucun seuil numérique d'efficacité ni seuil statistique n'est inventé** en l'absence de référence, de coûts et d'effectif expérimental arrêté.
- **Décision à la fin du pilote :** poursuivre, modifier ou abandonner l'outil, sur la base de P04, G01, de l'acceptabilité et des coûts ; le ROI prévisionnel devra reprendre cette hypothèse de gain et sa vérification.

## 6. Limites de l'attribution

Ce plan ne permet pas de mesurer des feux évités, des hectares sauvés, un temps réel d'intervention ni des coûts de mobilisation réels. Les données BDIFF et la météo décrivent l'historique, pas l'effet du dashboard. L'essai décrit une amélioration éventuelle du **processus de préparation** ; il ne valide pas automatiquement une meilleure décision opérationnelle ni un effet sur la sécurité.

Il faut également obtenir une validation du protocole par l'équipe et, si possible, par le SDIS ; respecter la confidentialité des données opérationnelles et des participants.

## 7. Attribution spécifique à O1 — contrôle homogène des fiches (lien au ROI S4)

**Action évaluée :** finaliser des fiches territoriales homogènes et ajouter une grille de contrôle reproductible avant validation, comparativement à une préparation/relecture manuelle sans ce protocole supplémentaire. **Ne pas confondre avec l'essai du dashboard O4 présenté ci-dessus.**

**Objectif et effet attendu :** O1 — moins de reprises de fiches, à qualité au moins égale. L'indicateur principal **P01** est le taux de fiches effectivement contrôlées et conformes ; l'indicateur économique auxiliaire **H01** mesure le total annuel d'heures de reprise/correction effectivement évitées ; **G01**, le taux de rejet après contrôle indépendant, sert de garde-fou. **P02 = 46/46** ne prouve que la disponibilité de deux métriques sur les communes observées, et non la conformité des fiches.

**Référence, saisonnalité et bruit :** aucune mesure historique des temps de correction, du coût de contrôle ou des rejets n'existe dans les données Gold. **Baseline O1 et bruit : non estimables actuellement.** Avant les essais, choisir et consigner des fiches comparables selon la difficulté (nombre de feux, données manquantes, nombre de sources) et vérifier les effets de période, des mises à jour des sources et de l'apprentissage des testeurs.

**Comparaison proposée :** deux lots de fiches de difficulté comparable ; l'un avec le processus manuel de référence, l'autre avec le protocole de contrôle O1. Figer les versions des données et la grille de conformité. Alterner l'ordre des méthodes si les mêmes personnes participent ; éviter de refaire de mémoire la même fiche. Faire relire les productions par un contrôleur indépendant, sans lui indiquer la méthode si possible.

**Journal de pilote à collecter :** `fiche_id`, `code_insee`, `testeur_id`, `methode_controle` (`reference` ou `O1`), `ordre_passage`, `niveau_complexite`, `version_donnees`, `duree_preparation_min`, `duree_controle_min`, `duree_reprises_min`, `nb_corrections`, `fiche_conforme`, `fiche_rejetee`, `date`.

**Effet calculé avant interprétation :** sur chaque paire comparable, différence `duree_reprises_reference - duree_reprises_O1` (en heures), en comptant les corrections jusqu'à conformité. Publier effectifs, moyenne, médiane, dispersion et différences par paire. L'extrapolation vers **H01 annuel** nécessite un volume annuel de fiches réellement établi et un échantillon représentatif. Suivre séparément le **surcoût du contrôle** : un temps de reprise brut évité n'est pas nécessairement un gain net. Comparer P01 et G01 entre les deux lots.

**Autres explications à vérifier :** apprentissage, expérience des testeurs, complexité territoriale, mise à jour des données, modification des règles de contrôle, différences entre contrôleurs et hasard. Si la comparabilité est insuffisante, ne pas conclure que l'action a causé le changement.

**Lien avec `06_roi_previsionnel.md` :** 46 fiches/an, 35 €/h et 0,25/0,75/1,50 h évitées par fiche sont **des hypothèses pédagogiques non observées**. Le point mort simulé est d'environ **26,1 minutes évitées par fiche** sur trois ans, à coûts et volume supposés constants. Ce point mort n'est ni un objectif SMART validé, ni un seuil de risque incendie. Le plafond de bénéfice réel n'est pas calculable sans mesurer le temps de reprise initial.

**Règle de conclusion avant essai :** faire valider les exigences de conformité P01, une marge acceptable de variation G01 et un gain minimal utile tenant compte des coûts. Poursuivre O1 uniquement si la qualité reste acceptable et si son intérêt économique ou non monétaire est suffisamment démontré ; sinon modifier, prolonger l'essai ou arrêter. Aucune réduction d'incendies n'est attribuable à ce protocole avec les données actuelles.
## 8. Décisions et état d'avancement

- **Établi :** les résultats historiques techniques et les limitations de couverture publiés dans `kpi/calculs/resultats_s3.json`.
- **Supposé :** le dashboard pourrait accélérer la préparation sans dégrader la qualité.
- **Non mesuré :** référence P04, bruit P04, gain, rejets G01, coûts et acceptabilité utilisateur.
- **À valider avant test :** critère de conformité d'une fiche, modalités de comparaison, effectif, marge qualité acceptable, gain minimal utile et règle de conclusion.
- **Lien S4 :** chiffrer le ROI du temps potentiellement économisé comme hypothèse, avec scénarios prudent/central/optimiste, et ne pas comptabiliser un bénéfice qui n'a pas encore été démontré.
