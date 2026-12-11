# Glossaire partagé et cadre de conformité — Feux de forêt (SDIS 77)

**Responsable :** Harald MAFORIKAN (Data Sources, Qualité & Conformité)
**Issue :** #19 — Sprint 2
**Statut :** version 1.0 du 8 décembre 2026, à relire par l'équipe

Ce document fixe le sens des mots employés dans le projet. Quand un terme est utilisé dans un document, un script ou le tableau de bord, il a le sens donné ici. En cas de désaccord, on corrige ce glossaire plutôt que de laisser deux définitions coexister.

---

## 1. Acteurs et organisation

| Terme | Définition | Usage dans le projet |
| :--- | :--- | :--- |
| **SDIS 77** | Service départemental d'incendie et de secours de Seine-et-Marne. | Commanditaire. Sa direction prend la décision étudiée. |
| **CODIS** | Centre opérationnel départemental d'incendie et de secours : salle qui coordonne les moyens engagés. | Producteur des données d'intervention (non disponibles). |
| **CTA** | Centre de traitement de l'alerte : reçoit les appels 18 et 112. | Origine des horodatages d'alerte internes. |
| **CIS** | Centre d'incendie et de secours (caserne). | Maille possible pour Q5 (délais d'arrivée). |
| **SPP / SPV** | Sapeurs-pompiers professionnels / volontaires. La disponibilité des SPV dépend de leur emploi principal. | Contrainte humaine de la mobilisation (Q3, Q6). |
| **CASDIS** | Conseil d'administration du SDIS, qui vote le budget. | Destinataire final de l'arbitrage budgétaire. |
| **ONF** | Office national des forêts, gestionnaire des forêts publiques (dont Fontainebleau). | Partenaire, source DFCI. |
| **DDT 77** | Direction départementale des territoires de Seine-et-Marne. | Partenaire, réglementation et DFCI. |

## 2. Moyens et dispositif opérationnel

| Terme | Définition | Usage dans le projet |
| :--- | :--- | :--- |
| **FDF** | Feux de forêts : spécialité et qualification des sapeurs-pompiers pour ce type d'intervention. | Compétence à dimensionner (Q6). |
| **CCF** | Camion-citerne feux de forêts : engin tout-terrain équipé pour l'attaque des feux de végétation. | Moyen pré-positionnable (Q5, Q6). |
| **GIFF** | Groupe d'intervention feux de forêts : groupe de plusieurs engins (souvent des CCF) engagé ensemble. | Unité de mesure de la capacité simultanée (Q6). |
| **Dispositif renforcé** | Ensemble de mesures déclenchées par jour de danger : patrouilles, guet, gardes postées, pré-positionnement d'engins. | C'est ce que l'on décide de déclencher (ou non) selon le seuil. |
| **Guet armé** | Patrouille équipée capable d'attaquer un départ de feu dès sa découverte. | Composante du dispositif renforcé. |
| **Attaque initiale** | Première intervention sur un feu naissant. Plus elle est rapide, plus le feu reste petit. | Justifie l'indicateur « part des feux de moins de 1 ha » (K09). |
| **Options A / B / C** | A : déclenchement dès le niveau orange. B : dès le niveau jaune. C : dispositif gradué selon le territoire. | Les trois scénarios comparés. |

## 3. Météo et danger

| Terme | Définition | Usage dans le projet |
| :--- | :--- | :--- |
| **Météo des forêts** | Niveau officiel quotidien de danger de feu publié par Météo-France par département : 1 Vert (faible), 2 Jaune (modéré), 3 Orange (élevé), 4 Rouge (très élevé). Diffusé l'été, archives depuis 2023. | Variable « seuil » de la décision (K06, K07). |
| **IFM** | Indice forêt météo : indice numérique calculé à partir de la température, de l'humidité de l'air, du vent et des pluies passées. Version française de l'indice canadien **FWI** (*Fire Weather Index*). | Base scientifique de la Météo des forêts. On ne dispose que des niveaux 1 à 4, pas de l'IFM brut. |
| **Échéance J+1 / J+2** | Une prévision publiée le jour J porte sur le lendemain (J+1) ou le surlendemain (J+2). | Le pipeline retient J+1. |
| **Date de publication / date de validité** | La date où la prévision est émise / la date du jour qu'elle décrit. | On joint toujours les feux sur la **date de validité**. |
| **Seuil** | Niveau de la Météo des forêts à partir duquel on déclenche le dispositif renforcé. « Seuil jaune » = déclencher dès le niveau 2. | Objet de la décision. |
| **Saison feux** | Période où la Météo des forêts est publiée (été). Les feux hors saison n'ont pas de niveau associé. | Explique les « jours avec feu sans météo ». |

## 4. Mesures des feux

| Terme | Définition | Usage dans le projet |
| :--- | :--- | :--- |
| **BDIFF** | Base de données sur les incendies de forêts en France. Un enregistrement par feu, avec commune, date de première alerte et surface. | Source principale des feux. |
| **Éclosion / départ de feu** | Naissance d'un feu, quelle que soit sa taille finale. | Compté par K01. |
| **Date de première alerte** | Date et heure du premier signalement du feu. | Date de référence d'un feu dans toutes les jointures. |
| **Surface parcourue** | Surface totale traversée par le feu, toutes végétations confondues (forêt, landes, cultures). C'est le champ fourni par la BDIFF (en m², converti en ha). | Numérateur actuel de K02 et K03. |
| **Surface brûlée (de forêt)** | Partie de la surface parcourue qui est boisée. **Elle n'est pas égale à la surface parcourue.** | Tant qu'on n'a pas ce champ, écrire « surface parcourue » et non « surface de forêt brûlée ». |
| **Surface boisée** | Surface de forêt d'un territoire, calculée à partir de la BD Forêt IGN. Définition retenue à arrêter (voir §6). | Dénominateur de K03. |
| **Feu de forêt / feu d'espace naturel / feu de chaumes** | Forêt : touche un massif boisé. Espace naturel : landes, friches, talus. Chaumes : résidus de culture après moisson. La BDIFF ne couvre pas tous les feux agricoles. | Limite de périmètre de la BDIFF à annoncer. |
| **WUI (interface habitat-forêt)** | Zone de contact entre habitations et végétation, où naissent beaucoup de feux. | Facteur de risque territorial. |

## 5. Prévention et réglementation

| Terme | Définition | Usage dans le projet |
| :--- | :--- | :--- |
| **DFCI** | Défense des forêts contre l'incendie : pistes, points d'eau et coupures aménagés en forêt. | Source 11, Q5. |
| **OLD** | Obligations légales de débroussaillement : obligation pour les propriétaires de débroussailler autour des constructions situées près des bois. | Facteur de prévention, non mesuré à ce stade. |
| **PEI / DECI** | Points d'eau incendie / défense extérieure contre l'incendie (hydrants, réserves). | Q5 (zones sans eau). |
| **SDACR** | Schéma départemental d'analyse et de couverture des risques : document qui fixe les objectifs de couverture du SDIS. | Cadre dans lequel s'insèrent les recommandations. |

## 6. Données et analyse

| Terme | Définition | Usage dans le projet |
| :--- | :--- | :--- |
| **Code INSEE (COG)** | Code officiel à 5 caractères d'une commune (ex. `77186` Fontainebleau). Toujours stocké en **texte** pour ne pas perdre de zéro. | Clé de jointure entre BDIFF, IGN et INSEE. |
| **Commune nouvelle** | Commune née de la fusion de plusieurs communes ; elle reçoit un code unique, les anciens codes disparaissent. | Cause de lignes perdues à la jointure (règle Q-04). |
| **Table de passage INSEE** | Fichier qui donne, pour chaque ancien code commune, le code en vigueur. | Outil de la règle Q-04. |
| **Millésime** | Année de référence d'un fichier (ex. COG 2026, BD Forêt V2 de telle année). | À noter pour chaque source. |
| **Lambert-93 (EPSG:2154)** | Système de coordonnées officiel en France métropolitaine, en mètres, qui permet de calculer des surfaces correctes. | Projection des calculs de surface. |
| **Pipeline / ETL** | Chaîne de scripts qui extrait les données, les transforme et les charge dans des tables finales (*Extract, Transform, Load*). | `scripts/pipeline_modelisation/`. |
| **Bronze / Silver / Gold** | Architecture « médaillon » : brut tel que téléchargé / nettoyé et harmonisé / prêt pour l'analyse. | Les contrôles qualité se font avant le Gold. |
| **Table de faits / dimension** | Faits : événements mesurés (un feu, un jour de météo). Dimension : descriptions stables (une commune et sa surface boisée). | Modèle en étoile du tableau de bord. |
| **Doublon** | Deux lignes qui décrivent le même objet réel. Doublon **technique** : même identifiant. Doublon **de signalement** : même feu déclaré deux fois sous deux numéros. | Règles Q-01 et Q-02. |
| **KPI** | Indicateur clé de performance, qui sert à décider. Catalogue K01 à K15 dans `docs/analyse/kpis.md`. | — |
| **RACER** | Grille de qualité d'un indicateur : **R**elevant (pertinent), **A**ccepted (accepté), **C**redible (crédible), **E**asy (facile à produire), **R**obust (robuste). | Évaluation dans `docs/qualite/evaluation-racer-kpis.md`. |
| **Matrice de confusion (VP, FP, FN, VN)** | Pour chaque jour et chaque seuil. **VP** (vrai positif) : alerte et feu. **FP** (faux positif) : alerte sans feu, mobilisation « à vide ». **FN** (faux négatif) : feu sans alerte. **VN** (vrai négatif) : ni alerte ni feu. | Base de K06, K07, K08, K15. |
| **Sensibilité** | VP / (VP + FN) : part des jours avec feu qui étaient couverts par l'alerte. | K06. |
| **Normalisation** | Rapporter une valeur à une taille (ha brûlés pour 1 000 ha boisés) pour comparer des territoires de tailles différentes. | K03. |
| **Proxy** | Indicateur de remplacement quand le bon indicateur n'est pas mesurable. Ex. : « part des feux de moins de 1 ha » à la place du délai d'intervention. | K09. |
| **Médiane** | Valeur du milieu d'une série triée. Moins sensible qu'une moyenne à une année exceptionnelle comme 2022. | K12. |
| **Loi de Goodhart** | « Quand une mesure devient un objectif, elle cesse d'être une bonne mesure. » Ex. : juger un secteur sur son nombre de feux pousse à sous-déclarer les petits feux. | Raison de ne pas classer publiquement les communes. |
| **Paradoxe de la prévention** | Un jour d'alerte sans feu peut être un succès de la prévention, pas une erreur. | On ne parle pas d'« erreur météo » pour un FP. |
| **1st / 2nd / 3rd-party data** | Données internes au SDIS / de partenaires (ONF, Météo-France sous convention) / publiques ouvertes. | Classement des sources. |

## 7. Conventions de calcul communes

Ces règles évitent que deux membres de l'équipe obtiennent des chiffres différents :

1. **Période des feux** : `2019–2025` (`221` feux BDIFF, `52,9133 ha` sur `64` communes), années civiles complètes. La rupture `2026` hors BDIFF (`1 960 ha` les 12–13 juillet 2026 à Trois-Pignons / Faisanderie) est traitée séparément via le bilan opérationnel ouvert.
2. **Période des seuils** : `2024–2026` (`371` jours publiés Météo des Forêts Dep 77, validité `J+1` confirmée : `120` j en 2024, `120` j en 2025, `131` j en 2026). La matrice de couverture `K06` porte sur le recouvrement `2024–2025` (`56` jours-feux dont `30` en campagne ; `153` jours-feux sans météo sur `2019–2025`). Toujours afficher le nombre de jours observés à côté d'un pourcentage.
3. **Surfaces** : en hectares, quatre décimales pour la précision exacte (`52,9133 ha`) ou deux décimales en synthèse (`52,91 ha`). La BDIFF est en m² : diviser par `10 000`.
4. **Dates** : format `AAAA-MM-JJ`. Un feu est rattaché à la date de sa première alerte.
5. **Codes commune** : texte de 5 caractères, ramenés au COG en vigueur (`507` communes en 77, appariement `100 %` sur les `64` communes touchées).
6. **Surface boisée** : dénominateur fixe arbitré à `140 000 ha` boisés (IGN BD Forêt v2 / Observatoire des Forêts) pour `K03`. Ne jamais l'additionner une fois par feu.

---

## 8. Cadre de conformité et RGPD

### 8.1 Pourquoi c'est nécessaire

Le RGPD (Règlement général sur la protection des données) encadre l'usage des **données personnelles** : toute information qui permet d'identifier une personne, directement (un nom) ou indirectement (une adresse, un numéro de téléphone, une position GPS précise d'un domicile).

### 8.2 Classement des données du projet

| Donnée | Contient des données personnelles ? | Traitement |
| :--- | :--- | :--- |
| BDIFF, Météo des forêts, IGN, INSEE, EFFIS, FIRMS | Non : données publiques, agrégées à la commune ou à la maille. | Usage libre selon la licence (Licence Ouverte Etalab pour les sources françaises). Citer la source. |
| Interventions SDIS 77 (adresses, horodatages, appelants 18/112, coordonnées GPS) | **Oui, à traiter comme telles** : une adresse ou un point GPS d'intervention peut désigner un domicile. | Règles 8.3 obligatoires. |
| Effectifs et disponibilités nominatives SPP/SPV | **Oui** : ce sont des données sur des agents identifiables. | Seulement en effectifs agrégés (nombre par CIS et par jour), jamais nominatifs. |

### 8.3 Règles pour les données internes du SDIS 77 (si elles sont transmises)

1. **Minimisation** : demander uniquement les champs nécessaires aux questions Q5 et Q6 : date et heure d'alerte, de départ et d'arrivée, commune, CIS engagé, types et nombre d'engins. Pas de nom, pas de téléphone, pas d'adresse exacte.
2. **Réduction de précision** : si une localisation est fournie, la ramener à la commune ou à une maille d'au moins 1 km avant tout usage.
3. **Pseudonymisation** : remplacer les numéros d'intervention internes par un identifiant sans lien avec le système d'origine.
4. **Stockage** : les fichiers restent en local dans `data/raw/` (ignoré par Git). **Aucune donnée interne n'est versionnée sur GitHub**, même anonymisée, car le dépôt est public.
5. **Restitution** : n'afficher dans le rapport et le Power BI que des agrégats d'au moins 5 interventions par case, pour éviter de reconnaître un événement isolé.
6. **Durée** : supprimer les extractions à la fin du projet et le consigner dans le journal des décisions.
7. **Cadre** : l'accès doit être formalisé par le SDIS (accord écrit ou convention indiquant les champs, la finalité et la durée). La décision finale sur la base légale revient au délégué à la protection des données (DPO) du SDIS 77.

### 8.4 Règles de diffusion des résultats

- **Pas de classement public des communes** : risque de stigmatisation et effet Goodhart. Restituer par massif ou par secteur.
- Toujours indiquer la **période**, le **nombre d'observations** et les **limites** à côté d'un chiffre.
- Distinguer les **calculs** (issus du pipeline) des **hypothèses** et des **exemples**.
- **Explicabilité** : chaque seuil recommandé doit pouvoir être justifié par un tableau lisible (matrice VP/FP/FN/VN), sans modèle opaque.

### 8.5 Contrôle à faire avant chaque commit

- [ ] Aucun fichier de `data/` n'est ajouté (`git status` ne montre pas de `.csv`, `.parquet`, `.shp`, `.geojson`, `.gz`).
- [ ] Aucune adresse, aucun nom, aucun numéro de téléphone dans les documents.
- [ ] Les chiffres cités indiquent leur origine (pipeline, source officielle ou hypothèse).
