# SDIS 77 — Fiches d'indicateurs et jeu v0 (S2)

> **Synchronisation du 10/12/2026 — convention analytique prioritaire.** Le perimetre BDIFF principal du projet est **2019–2025** (221 incendies, 64 communes, 52,9133 ha parcourus, 45,7175 ha forestiers). La serie **2021–2025** (147 feux, 46 communes) reste uniquement un **sous-ensemble historique comparatif** quand elle apparait ci-dessous. Les interventions SIS couvrent **2020–2024** (551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation). La comparaison SIS/BDIFF s'effectue sur **2020–2024** (154 BDIFF). L'appariement incendies/meteo reste limite a **2024–2025** (30/56 jours, 53,57 %, 240 jours meteo). Les chiffres 2026 ne sont pas des observations BDIFF ou SIS. Les decisions, essais terrain, gains de temps et ROI operationnels ne sont pas validates par cette synchronisation.


**Cours :** Définition des KPI — HETIC MD5, Marine Prost (2026–2027)
**Responsabilité :** Data Analytics, KPI & BI (Linda MAKAMTA)
**Version :** 10 décembre 2026 — **proposition à valider**, non un jeu de KPI approuvé par le SDIS 77.

## 0. Périmètre et conventions communes

- **Périmètre principal :** feux BDIFF de type `F`, Seine-et-Marne (`77`), **2019–2025**. La fenêtre **2021–2025** est une *ancienne sous-période comparative*. Ne jamais combiner des compteurs ou des surfaces provenant de périodes différentes.
- **Unités :** 1 hectare = 10 000 m² ; « surface totale parcourue » et « surface forestière parcourue » sont deux variables différentes. La composante forestière est issue de `Surface forêt (m2)` ; vérifier le dictionnaire BDIFF et le traitement ETL avant validation métier.
- **Localisation :** une commune n'est pas le périmètre exact d'un feu. Les distances habitat-forêt à 50, 100 ou 200 m ne sont pas des distances réglementaires.
- **Météo :** l'indice Météo des forêts est **départemental** ; il ne constitue pas un risque local ni une règle de mobilisation. Le panel initial comporte **240 jours météo 2024–2025** ; une extraction élargie mentionne 371 jours, y compris 2026 : **ne pas les mélanger pour calculer des matrices feu/météo**.
- **Statuts :** **établi** = calcul documenté sur la couche connue ; **à vérifier** = résultat publié dans l'analyse mais calcul pas réexécuté ici ; **hypothèse** = valeur non mesurée ; **non calculable** = donnée manquante.
- **Règle d'usage :** un indicateur principal par *question de décision*, selon les instructions du cours ; les autres sont secondaires, garde-fous ou contexte. Les propositions d'objectif renvoient à `kpi/01_diagnostic_objectifs.md`.

## 1. Jeu d'indicateurs v0 : rôle et décision

| ID | Question de décision / objectif | Rôle v0 | Statut | Décision associée |
|---|---|---|---|---|
| **P01** — complétude contrôlée des fiches territoriales | O1 / QA1, QA2, QA3, QA7 | **Principal pour O1** | À calculer | Peut-on remettre une fiche pour chaque commune du périmètre ? |
| **P02** — communes comparées avec au moins deux métriques | O2 / QA4, QA6 | **Principal pour O2** | À calculer | Le diagnostic territorial est-il suffisamment étayé pour être discuté ? |
| **P03** — couverture météo des jours avec feu | O3 / QA8, QA9 | **Principal pour O3** | À recalculer | Les données suffisent-elles à évaluer une coïncidence météo/feu ? |
| **P04** — temps médian de préparation d'une fiche | O4 / QA10 | **Principal pour O4 (pilote)** | **Non mesuré** | Faut-il poursuivre l'outil après un essai contrôlé ? |
| **K01** — nombre de feux | O1, O2 / QA1 | Secondaire / contexte | 147 événements, 2021–2025 | Quelles communes investiguer à partir de la fréquence observée ? |
| **K02** — surface totale parcourue | O1, O2 / QA2 | Secondaire / contexte | 24,9238 ha, 2021–2025 | Le classement change-t-il selon l'étendue observée ? |
| **K03** — surface forestière / 1 000 ha boisés | O1, O2 / QA3 | Secondaire, **sous réserve** | Calcul disponible sur historique élargi, validation métier nécessaire | Comparaison normalisée, avec garde-fou sur les petits dénominateurs |
| **K06** — part des jours avec feu et vigilance ≥ seuil | O3 / QA8, QA9 | Secondaire / contexte | 20 % au seuil jaune sur 30 jours appariables de l'extraction initiale | Documenter les limites des scénarios météo |
| **K07** — jours observés avec niveau ≥ seuil | O3 / QA9 | Garde-fou de charge théorique | 22 jours jaunes ou plus sur 240 jours initiaux | Montrer l'ampleur d'une vigilance théorique, **pas** des patrouilles réelles |
| **G01** — taux de fiches rejetées après contrôle | O1 et O4 | Garde-fou | Non mesuré | Détecter un gain apparent de couverture/temps au prix d'erreurs |

**Indicateurs du catalogue non retenus comme principaux :** K04 (superficie administrative homogène à préparer), K05 (contexte de saisonnalité), K08 et K15 (dérivés des matrices météo, redondants pour la décision), K09 et K14 (distribution des tailles, contexte), K10 (série courte et bruit important), K11 (concentration, contexte), K12 et K13 (robustesse après harmonisation des périmètres et définitions). **Test de retrait du cours :** si la valeur double sans provoquer de décision distincte, l'indicateur reste un indicateur de contexte ou est écarté ; ne pas multiplier les KPI principaux.

## 2. Fiches opérationnelles — neuf rubriques, RACER, détournement et garde-fou

### P01 — Taux de fiches territoriales complètes et contrôlées

1. **Question/objectif :** O1 — quelles communes ont une fiche exploitable et vérifiée ?
2. **Formule :** `100 × nombre de communes avec fiche conforme / nombre de communes du périmètre ayant ≥1 feu` ; unité : %. Une fiche conforme possède code INSEE, période, K01, K02, K03 ou motif de non-calcul, sources, contrôles et limites explicites.
3. **Paramètres :** période 2021–2025 (principal) ou 2019–2025 (sensibilité) ; définition de « conforme » et liste des communes figées **avant** calcul. Élargir la période modifie le dénominateur (46 → 64 dans les analyses disponibles).
4. **Périmètre/période/granularité/fréquence :** 77 ; commune ; bilan du rendu au 11/12/2026, puis à chaque actualisation documentée.
5. **Source exacte/champs :** table Gold des incendies (`code_insee`, `id_incendie`, date, surfaces), référentiel forestier communal (`code_insee`, `surface_boisee_ha`), sorties du script de contrôle à créer dans `kpi/calculs/` ; dictionnaire technique et noms des tables à figer.
6. **Lignes utilisables :** **à mesurer sur la couche réellement utilisée** ; **46/46 communes recensées** ne démontre pas 46/46 fiches *contrôlées*.
7. **Proxy/biais :** la présence d'une ligne CSV est un **mauvais proxy** de qualité ; surestime la complétude métier et doit être refusée comme mesure principale.
8. **Décision :** produire/revoir les fiches ; si le taux est inférieur à l'objectif fixé *avant mesure*, identifier les communes et champs à corriger.
9. **Propriétaire :** Linda (calcul) ; responsable qualité du groupe (relecture) ; validation métier SDIS à obtenir.

**RACER :** **Relevant** — mesure la livraison du diagnostic ; **Accepted** — règles de conformité à faire accepter par groupe/SDIS ; **Credible** — contrôles et liste figée auditables ; **Easy** — extraction automatisable ; **Robust** — dépend de tests indépendants, pas d'une simple présence de fichier. **Statut RACER : provisoire, Accepted et Robust à tester.**

**Détournement :** compter toute commune avec une ligne pour atteindre artificiellement 100 %. **Garde-fou :** G01, taux de fiches rejetées après relecture indépendante, plus contrôle d'un échantillon de fiches. **Risque résiduel :** erreurs partagées entre script et contrôle, non détectées.

### P02 — Taux de communes comparées selon deux métriques indépendantes

1. **Question/objectif :** O2 — combien de communes disposent d'une analyse à la fois de fréquence et de surface/impact ?
2. **Formule :** `100 × communes dont K01 et mesure de surface harmonisée sont calculés et commentés / communes avec ≥1 feu` ; unité : %.
3. **Paramètres :** choisir *avant calcul* K02 total parcouru ou `surface_foret_ha` pour la seconde métrique ; changer la métrique change interprétation et potentiellement le classement ; conserver le même millésime.
4. **Périmètre/période/granularité/fréquence :** commune, 2021–2025 ; révision à chaque nouvelle extraction.
5. **Source exacte/champs :** BDIFF harmonisé (`id_incendie`, `code_insee`, `Surface parcourue (m2)`, `Surface forêt (m2)`, année) ; table Gold `fact_incendies.csv` ou sortie équivalente validée.
6. **Lignes utilisables :** à compter ; un numérateur absent ou incohérent doit être exclu et son motif documenté.
7. **Proxy/biais :** utiliser la surface totale à la place de la composante forestière **surestime potentiellement** la surface forestière touchée.
8. **Décision :** compléter la préparation avant classement ; fournir deux lectures et signaler les effets d'événements extrêmes.
9. **Propriétaire :** Linda ; relecture données par Mike/Harald selon responsabilité de l'équipe.

**RACER :** Relevant — évite le classement fondé sur le seul volume ; Accepted — métriques à valider avec le SDIS ; Credible — champs de surface distincts et vérifiés ; Easy — agrégation reproductible ; Robust — tester les résultats par année et sans le plus grand événement. **Statut provisoire.**

**Détournement :** sélectionner la surface qui avantage une commune. **Garde-fou :** afficher simultanément K01, K02 et nombre d'années avec feu ; conserver le classement alternatif. **Risque résiduel :** sous-déclaration ou différence de périmètre des feux enregistrés.

### P03 — Taux de jours avec feu appariables à une météo valide

1. **Question/objectif :** O3 — peut-on réellement évaluer la correspondance historique météo/feux ?
2. **Formule :** `100 × jours distincts avec ≥1 feu ET météo valide pour le 77 à la même date / jours distincts avec ≥1 feu dans la période d'étude retenue` ; unité : %.
3. **Paramètres :** date de validité `J+1`, saisons couvertes, années communes aux deux sources ; toute restriction modifie numérateur **et** dénominateur. Publier aussi les effectifs bruts.
4. **Périmètre/période/granularité/fréquence :** 77 × jour ; période commune **2024–2025 pour l'extraction initiale**, saisonnière et non annuelle complète ; mise à jour par extraction.
5. **Source exacte/champs :** BDIFF (`date_heure_alerte`/date), météo des forêts (`departement`, date d'émission et **date de validité**, niveau), table `jointure_meteo_feu_jour` et dictionnaire de conversion J+1.
6. **Lignes utilisables :** **30 jours avec feu appariés** sur les 240 jours météo initiaux ; **92 autres journées avec feu hors appariement dans l'historique 2021–2025**, selon le rapport d'origine. Le **pourcentage définitif doit être recalculé** sur un dénominateur temporel strictement identique ; ne pas présenter `30/(30+92)` comme une couverture 2024–2025.
7. **Proxy/biais :** absence de météo dans l'archive ≠ météo « verte » ; traiter l'absence comme vert **sous-estimerait** la vigilance.
8. **Décision :** publier ou non une comparaison de seuils et demander les archives manquantes ; aucune décision automatique de mobilisation.
9. **Propriétaire :** Linda (calcul/usage) ; Mike (contrôle jointure), Harald (provenance), sous réserve de validation des rôles.

**RACER :** Relevant — mesure la faisabilité de l'analyse météo ; Accepted — méthodologie à approuver ; Credible — appariement documenté ; Easy — jointure calculable ; Robust — tester dates UTC/J+1, doublons et fenêtres. **Statut provisoire.**

**Détournement :** améliorer le taux en ne gardant que les journées avec météo. **Garde-fou :** afficher le nombre de jours exclus et les raisons, plus le nombre de jours météo disponibles hors période des feux. **Risque résiduel :** différence de granularité et validité des données météorologiques.

### P04 — Temps médian de préparation d'une fiche territoriale (pilote)

1. **Question/objectif :** O4 — l'outil réduit-il le travail de préparation sans dégrader la qualité ?
2. **Formule :** médiane des durées `heure_fin - heure_début`, en minutes, de la demande à la fiche prête à relire ; comparer même protocole **avec** et **sans** outil. Mesurer aussi la dispersion.
3. **Paramètres :** type de commune, complexité de dossier, expérience opérateur, inclusion/exclusion du temps de contrôle ; toutes les conditions doivent être identiques entre groupes.
4. **Périmètre/période/granularité/fréquence :** fiche × opérateur × essai ; pilote avant mise en service éventuelle en 2027 ; mesure non réalisée à ce jour.
5. **Source exacte/champs :** journal d'essai **à créer** (`id_fiche`, `commune`, `groupe`, `operateur`, `debut`, `fin`, `controle_qualite`, `corrections`). Pas de données d'exploitation SDIS accessibles.
6. **Lignes utilisables :** **0 mesure actuelle ; non calculable**, baseline inconnue. Un essai sera nécessaire.
7. **Proxy/biais :** temps auto-déclaré pouvant être sous-estimé ; privilégier un chronométrage standardisé. Biais d'apprentissage et différences de complexité à contrôler.
8. **Décision :** poursuivre, modifier ou abandonner l'outil **après** pilote et comparaison de qualité ; ne pas promettre un gain chiffré sans référence.
9. **Propriétaire :** Linda (protocole/calcul) ; chef de projet (validation) ; testeurs et métier à identifier.

**RACER :** Relevant — directement lié au bénéfice temps ; Accepted — non validé par le métier ; Credible — protocole comparatif requis ; Easy — chronométrage faisable ; Robust — contrôle des tâches et de l'apprentissage à concevoir. **Statut : non finalisé tant que le pilote manque.**

**Détournement :** produire des fiches plus vite, mais moins fiables. **Garde-fou :** G01, proportion de fiches rejetées après relecture, et nombre de corrections. **Risque résiduel :** qualité des décisions ultérieures non observée.

### K01 — Nombre d'incendies déclarés (contexte du diagnostic)

1. **Question/objectif :** O1/O2 — où les feux ont-ils été enregistrés le plus souvent ?
2. **Formule :** `COUNT DISTINCT(id_incendie)` ; unité : événements ; exclure les autres types de feu si périmètre `F` retenu.
3. **Paramètres :** période, type, commune ; une période de sept ans tend à augmenter le volume cumulé par rapport à cinq ans.
4. **Périmètre/période/granularité/fréquence :** 77, commune/année, 2021–2025 principal.
5. **Source exacte/champs :** BDIFF Incendies (`identifiant`, `code INSEE`, `date de première alerte`, `type de feu`) → `fact_incendies` (`id_incendie`, `code_insee`, date/année) ; vérifier les noms exacts via dictionnaire du pipeline.
6. **Lignes utilisables :** le catalogue d'analyse rapporte **147/147 événements sans date/code/identifiant manquant** dans l'extraction principale ; confirmer par réexécution après mise à jour.
7. **Proxy/biais :** événements *déclarés* comme proxy de tous les feux ; sous-estimation possible des feux non enregistrés ou hors type `F`.
8. **Décision :** sélectionner des communes pour examen ; jamais déduire une probabilité individuelle d'incendie.
9. **Propriétaire :** Linda (agrégation), équipe Data Engineering (traçabilité).

**RACER :** Relevant — situe la fréquence ; Accepted — définition du type de feu à faire approuver ; Credible — source officielle et doublons contrôlables ; Easy — comptage reproductible ; Robust — comparer les années et périodes. **Statut : utilisable descriptivement.**

**Détournement :** classer automatiquement les moyens par nombre de feux. **Garde-fou :** K02 (surface), années de récurrence, exposés des limites. **Risque résiduel :** écart de gravité entre événements.

### K02 — Surface totale parcourue par les feux (contexte)

1. **Question/objectif :** O1/O2 — quelle étendue totale a été enregistrée ?
2. **Formule :** `SUM(Surface parcourue (m2))/10 000` ; unité : hectares.
3. **Paramètres :** période, commune, filtrage de valeurs nulles/incohérentes, type de feu.
4. **Périmètre/période/granularité/fréquence :** 77, commune/année, 2021–2025 principal.
5. **Source exacte/champs :** BDIFF `Surface parcourue (m2)` ; transformation Gold `surface_brulee_ha` (nom interne historique **à ne pas afficher** comme « forêt brûlée »).
6. **Lignes utilisables :** catalogue : pas de surface manquante sur les 147 enregistrements filtrés ; **24,9238 ha** total, à recontrôler sur extraction courante.
7. **Proxy/biais :** le total comprend potentiellement des surfaces non forestières ; si utilisé comme surface forestière, **surestimation potentielle**.
8. **Décision :** comparer fréquence et ampleur ; ne pas en déduire le coût des interventions.
9. **Propriétaire :** Linda ; revue de définition avec responsable sources.

**RACER :** Relevant — ampleur observée ; Accepted — vocabulaire métier à valider ; Credible — champ source explicite ; Easy — somme simple ; Robust — contrôle d'événements extrêmes et valeurs absentes. **Statut : descriptif.**

**Détournement :** sélectionner uniquement la commune avec le plus grand événement isolé. **Garde-fou :** K01 et part du plus grand événement par commune. **Risque résiduel :** incertitude sur superficies déclarées.

### K03 — Surface forestière parcourue pour 1 000 ha boisés (contexte conditionnel)

1. **Question/objectif :** O1/O2 — quelles communes ressortent après normalisation par la superficie boisée ?
2. **Formule :** `1 000 × SUM(surface_foret_ha) / surface_boisee_ha` ; unité : hectares forestiers parcourus / 1 000 ha boisés, **cumulé sur la période choisie**.
3. **Paramètres :** période, nomenclature des formations retenues, millésime IGN et géométrie des communes ; faibles dénominateurs gonflent mécaniquement le ratio. Ne pas l'appeler taux annuel si calcul cumulé.
4. **Périmètre/période/granularité/fréquence :** 77, commune sur période 2021–2025 ; étude élargie 2019–2025 séparée. Le dénominateur doit être fixe et documenté.
5. **Source exacte/champs :** BDIFF `Surface forêt (m2)` → `surface_foret_ha` dans Gold ; IGN BD Forêt V2 `FORMATION_VEGETALE`, codes `CODE_TFV`, géométries communales → `surface_boisee_ha`.
6. **Lignes utilisables :** l'EDA élargie signale **0 commune avec feu sans surface boisée** ; **ne pas transposer ce contrôle à 2021–2025 sans nouveau calcul**.
7. **Proxy/biais :** forêt IGN de millésime différent ≠ forêt réellement présente au moment de chaque feu ; sens du biais variable selon changements de couverture forestière.
8. **Décision :** déclencher une **revue analytique** des communes au ratio élevé, jamais une affectation automatique de moyens.
9. **Propriétaire :** Linda ; contrôle géospatial et nomenclature avec équipe sources.

**RACER :** Relevant — compare des tailles forestières différentes ; Accepted — définition non validée métier ; Credible — numérateur corrigé mais taxonomie à valider ; Easy — pipeline reproductible ; Robust — sensibilité aux petits dénominateurs et périodes obligatoire. **Statut : non finalisé pour une décision réelle.**

**Détournement :** placer en tête une commune très peu boisée sur un événement isolé. **Garde-fou :** afficher K01, `surface_boisee_ha`, `surface_foret_ha` et stabilité pluriannuelle ; pas de seuil plancher inventé. **Risque résiduel :** imprécision des géométries et déclarations.

### K06 et K07 — Lecture météo exploratoire (deux rôles distincts)

**K06 — Couverture des jours avec feu parmi les dates météo observables.**

1. **Question/objectif :** O3 — quelle part des jours avec feu *appariables* coïncide avec un niveau ≥ jaune ou orange ?
2. **Formule :** `100 × VP/(VP+FN)` ; unité : % ; VP = jour avec feu et niveau ≥ seuil ; FN = jour avec feu et niveau < seuil, uniquement sur dates météo valides.
3. **Paramètres :** jaune/orange, période commune, date J+1 ; changer le seuil change VP et FN, pas la définition des jours appariables.
4. **Périmètre/période/granularité/fréquence :** département 77 × jour météo valide, extraction initiale 2024–2025.
5. **Source exacte/champs :** BDIFF date première alerte + archives de Météo des forêts (département, émission, validité J+1, niveau), jointure `jointure_meteo_feu_jour`.
6. **Lignes utilisables :** **30 jours avec feu appariés** sur **240 jours météo** selon les calculs historiques ; les autres jours avec feu sans météo sont exclus et signalés.
7. **Proxy/biais :** coïncidence météo/feu **n'est ni causalité, ni performance de prévision d'éclosion**.
8. **Décision :** approfondir la collecte/validation des seuils ; aucune règle de patrouille automatique.
9. **Propriétaire :** Linda, contrôle dates par équipe technique.

**RACER K06 :** Relevant — informe la limite d'une lecture historique ; Accepted — usage opérationnel non validé ; Credible — dépend d'une jointure vérifiée ; Easy — comptage possible ; Robust — couverture incomplète/effet de saison à documenter. **Statut exploratoire.** **Détournement :** appeler les jours verts avec feu « erreurs météo ». **Garde-fou :** P03 (taux d'appariement), effectifs VP/FP/FN/VN, dates exclues. **Risque résiduel :** grille départementale peu spécifique aux secteurs.

**K07 — Nombre de jours au-dessus du seuil, dans la fenêtre observable.**

1. **Question/objectif :** O3 — quelle fréquence théorique de vigilance implique un seuil ?
2. **Formule :** `COUNT DISTINCT(date_validite WHERE niveau >= seuil)` ; unité : jours.
3. **Paramètres :** jaune/orange et fenêtre observable, à garder identique avec K06.
4. **Périmètre/période/granularité/fréquence :** 77 × jour, 240 jours météo initiaux 2024–2025.
5. **Source exacte/champs :** archives météo (`date_validite`, `departement`, `niveau`), sans utiliser une date de publication comme date de validité.
6. **Lignes utilisables :** **240 dates** ; **22 jours** pour seuil jaune, **1 jour** pour orange dans l'extraction initiale ; les **371 jours** du rapport élargi concernent une autre fenêtre.
7. **Proxy/biais :** jour de vigilance ≠ journée de mobilisation ; assimilation **surestimerait** le nombre de jours réellement patrouillés.
8. **Décision :** présenter la charge théorique des options au décideur, sans proposer automatiquement une dépense.
9. **Propriétaire :** Linda, avec contrôle métier du vocabulaire.

**RACER K07 :** Relevant — visualise le volume théorique ; Accepted — non validé comme critère de mobilisation ; Credible — dates uniques vérifiables ; Easy — comptage simple ; Robust — sensible aux années et saisons couvertes. **Statut exploratoire.** **Détournement :** convertir directement « 22 jours » en coût réel. **Garde-fou :** mention explicite « vigilance théorique » et indication du nombre de jours météo observables. **Risque résiduel :** écarts entre vigilance officielle et décision opérationnelle.

## 3. Pré-mortem du jeu v0 (sur un an)

| Rang de probabilité (hypothétique) | Échec plausible | Gravité qualitative (hypothétique) | Prévention / garde-fou |
|---|---|---|---|
| 1 — probable | Mélange de 2021–2025 et 2019–2025, ou fenêtre météo 2026 intégrée aux feux 2025 | Élevée | Verrouiller la période en paramètre, enregistrer filtres et produire un contrôle bloquant avant export |
| 2 — plausible | Classement K03 dominé par petits dénominateurs ou nomenclature forestière | Élevée | Contrôle indépendant des classes IGN, afficher les numérateurs et dénominateurs avec K01 |
| 3 — plausible | Un gain de temps apparent dégrade la qualité des fiches | Élevée | Mesurer G01 pendant le pilote, avec relecture à l'aveugle si possible |

Ces probabilités et gravités sont des **jugements qualitatifs à faire valider**, pas des fréquences statistiques mesurées.

## 4. Référence, bruit, seuil et attribution — dépendances S3

Conformément à la consigne de S3, **ne pas inventer de seuil d'alerte** : la référence saisonnière, le bruit usuel, l'éventuelle tendance et le seuil lié à une action seront ajoutés aux **fiches de ce fichier**, à partir de calculs versionnés dans `kpi/calculs/`. Un fichier de calcul peut détailler les méthodes ; il ne doit pas contenir une seconde fiche redondante.

- **K01 :** série annuelle principale `12, 62, 29, 35, 18, 10, 55` (2019–2025). La forte variation et le faible nombre d'années imposent une analyse du bruit avant toute alerte.
- **P01 / P02 :** pas de série historique homogène de *fiches contrôlées* ; **bruit non estimable** à ce stade. Référence = premier inventaire contrôlé, à calculer sur la couche de données du dossier.
- **P03 / K06 / K07 :** comparaison uniquement sur des saisons identiques et des dates réellement couvertes ; 2026 ne constitue pas une année de feu comparable sans données d'incendies correspondantes.
- **P04 :** aucune mesure avant/après ; **baseline et bruit non estimables**. Prévoir un protocole de pilote et une règle de décision ex ante.

**Attribution :** pour évaluer un futur gain de temps P04, comparer des dossiers de difficulté comparable préparés avec/sans outil, contrôler l'expérience du testeur et le taux de rejet G01. L'effet éventuel ne sera démontré qu'après le pilote (détail dans `kpi/04_attribution.md`).

## 5. Sources et traçabilité

**Documents de cadrage du dépôt :** `kpi/01_diagnostic_objectifs.md` ; `docs/analyse/kpis.md` ; `docs/analyse/fiches-kpis.md` ; `docs/analyse/arbre-kpis.md` ; `docs/analyse/questions-analytiques.md` ; `docs/analyse/eda-ciblee-resultats.md` ; `docs/analyse/robustesse-classements.md` ; `docs/analyse/validation-interface-habitat-foret.md`.

**Producteurs :** [BDIFF — incendies](https://bdiff.agriculture.gouv.fr/incendies) ; [IGN BD Forêt](https://geoservices.ign.fr/bdforet) ; [archives Météo des forêts](https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets) ; [INSEE](https://www.insee.fr/fr/information/2560452). **À compléter avant validation :** nom de l'export source, URL du jeu exact, version, date d'extraction, dictionnaire des colonnes et SHA ou méthode de reproduction. Une valeur copiée depuis un tableau interne ne constitue pas une citation de la source primaire.

**Contrôles prépublication :** réexécuter le pipeline sur la période principale, figer les colonnes utilisées, calculer les lignes utilisables pour P01/P02/P03, enregistrer tests et vérifications dans Git. Faire valider les rôles principal/secondaire par le groupe, les termes métier par le SDIS si possible, les seuils de S3 selon la méthode du cours.

### Complément S3 — référence, bruit et seuils (résultats reproductibles)

**Méthode et traçabilité.** Les mesures ci-dessous sont produites par `kpi/calculs/calculs_kpi.py` depuis les tables Gold locales `fact_incendies.csv`, `dim_commune_foret.csv` et `fact_meteo_danger.csv`. Le résultat daté de l'exécution est `kpi/calculs/resultats_s3.json`. La fenêtre principale est désormais **2019–2025** ; pour la météo, la fenêtre commune est **2024–2025**. Les données de 2026 ne sont pas incluses dans les matrices météo/feu. Le script a été exécuté sur les tables Gold locales le 10/12/2026 ; les résultats calculés sont consignés dans kpi/calculs/resultats_s3.json. Leur reproductibilité sur une autre machine nécessite les mêmes extractions sources et versions du pipeline ; ils ne constituent pas une validation métier par le SDIS 77.

| Indicateur | Référence choisie et statut | Bruit / tendance | Seuil d'alerte et décision |
|---|---|---|---|
| **P01 : fiches complètes contrôlées** | Première campagne de relecture selon une grille de conformité préalablement fixée. **Non mesurée** par Gold. | **Non estimable** : aucune série de fiches auditées. | Pas de seuil empirique. Toute fiche refusée est renvoyée à la correction selon les règles de qualité validées. |
| **P02 : communes comparées avec deux métriques** | Premier inventaire 2021–2025 calculé depuis Gold (K01 et surface forestière renseignées) ; résultat dans JSON. Il mesure la disponibilité de deux métriques et non leur interprétabilité métier. | **Non estimable** : pas de série homogène d'audits. | Pas de seuil statistique. Une ligne sans surface forestière connue nécessite vérification de source. |
| **P03 : jours avec feu appariables à la météo** | Nombre de jours avec feu sur **2024–2025** ayant une date météo valide, divisé par le nombre total de jours avec feu de **2024–2025**. Résultat dans JSON. | **Non estimable** sur seulement deux saisons météo partielles. | Pas de seuil opérationnel ; si des jours sont non appariés, signaler la couverture insuffisante avant toute interprétation de K06. |
| **P04 : temps médian de diagnostic** | **Non mesuré** : établir une référence lors d'un test standardisé avec/sans outil. | **Non estimable** avant plusieurs essais comparables. | Aucun pourcentage de gain ne peut être retenu avant la baseline et le plan d'attribution. |
| **K01 : feux déclarés** | Série annuelle 2019–2025, même type de feu et même territoire ; voir JSON. | Variations d'une année à l'autre calculées, mais **bruit habituel et tendance non estimés de manière robuste** avec sept points annuels ; pas de comparabilité saisonnière suffisante. | **Non fixé** : ne pas confondre maximum observé des variations et seuil statistique valide. Une hausse importante invite à une revue descriptive, pas à une mobilisation automatique. |
| **K02/K03 : surfaces** | Surface parcourue totale et surface forestière distinctes ; ratio K03 vérifié sur la même fenêtre. | **Non estimable de manière robuste** sans plus d'années, contrôle de la nomenclature forestière et des extrêmes. | Ne pas fixer de seuil sur un ratio instable ; examiner K01, surface absolue et dénominateur avec K03. |
| **K06/K07 : météo** | Matrices jaune/orange sur dates départementales 2024–2025 réellement observables ; les quatre effectifs figurent dans JSON. | **Non estimable de manière robuste** sur deux saisons partielles, pouvant varier avec les dates observables. | Les niveaux jaune/orange sont des paramètres météo externes, **pas** des seuils d'alerte S3 calibrés par le projet. Aucun déclenchement de patrouille n'est recommandé automatiquement. |

**Contrôle à reporter après exécution.** Vérifier les effectifs `k01_total`, `nombre_communes_avec_feu`, `jours_meteo_observables_2024_2025`, les jours météo manquants et les matrices de seuils. En cas d'écart avec les anciens rapports, **conserver la différence, rechercher sa cause et tracer la décision** au lieu de recopier une ancienne valeur.

**Limite de portée.** Les données ouvertes mesurent des occurrences et caractéristiques déclarées, pas des journées réelles de patrouille, des temps d'intervention, des économies réalisées ni des effets causaux de la recommandation.



## Mise a jour des fiches : indicateurs SIS 2020–2024

Les valeurs numeriques ci-dessous sont issues de `scripts/pipeline_modelisation/data/processed/gold/kpi_interventions_sis_77_2020_2024.csv` ; le code source est `scripts/pipeline_modelisation/pipeline/calcul_kpi_interventions_sis.py`. Chaque ligne du fichier correspond a une annee du SDIS 77. Ces indicateurs sont descriptifs, et non des seuils de mobilisation.

| Code | Definition et formule | Perimetre / limite |
|---|---|---|
| **K-SIS-01** | Volume annuel : `total_interventions` | 2020–2024 ; toutes categories SIS |
| **K-SIS-02** | Evolution annuelle : `100 × (N_t/N_{t-1} − 1)` | 2021–2024 ; 2020 sans annee de comparaison SIS |
| **K-SIS-03** | Part incendies : `100 × incendies_total/total_interventions` | Toutes categories d'incendies SIS |
| **K-SIS-04** | Part vegetation : `100 × feux_vegetations/incendies_total` | Part parmi les incendies SIS, pas parmi BDIFF |
| **K-SIS-05** | Part SUAP : `100 × secours_a_personne/total_interventions` | Volume de secours a personne, non charge horaire |
| **K-SIS-06** | Part carences : `100 × carences_ambulancieres/total_interventions` | Part de l'ensemble des interventions, non des seuls SUAP |
| **K-SIS-07** | Interventions/jour : `total_interventions/(365 ou 366)` | Annee bissextile prise en compte |
| **K-SIS-08** | Ratio descriptif : `feux_vegetations/bdiff_feux` | 2020–2024 ; sources non equivalentes, ni taux de couverture ni feux omis |

**Controle de validite :** les valeurs manquantes ne doivent pas etre remplacees par zero sans justification ; les totaux SIS 2020–2024 sont 551 641 interventions, 26 084 incendies et 2 518 feux de vegetation. Le taux de couverture meteo P03 reste 30/56 = 53,57 % pour 2024–2025 uniquement. Le KPI P01 reste non mesure faute de registre de fiches validees.
