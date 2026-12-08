# Système Agentique Prédictif & Simulateur de Réalité (« Agentic World Model ») — SDIS 77

> **Vision :** Dépasser le « simple modèle ML statique » pour doter le SDIS 77 d'un **système multi-agents connecté à une représentation vivante du territoire (World Model)** capable de **prédire**, **simuler la réalité en scénarios « What-If »**, **arbitrer sous contraintes humaines/budgétaires** et **apprendre en continu** à partir de l'ensemble des facteurs validés en France et à l'international.

---

## 1. Pourquoi un Système Agentique + World Model plutôt qu'un simple modèle ML ?

| Dimension | Modèle ML classique (ce que font la plupart des équipes) | **Système Agentique + World Model SDIS 77 (notre proposition)** |
| :--- | :--- | :--- |
| **Nature de la sortie** | Un score de probabilité statique par commune/jour. | Une **prévision explicable**, une **simulation de propagation**, et un **plan d'action arbitré** (seuils, pré-positionnement CCF, alertes ciblées). |
| **Compréhension du terrain** | Tableau plat (lignes/colonnes) qui ignore la topologie réelle (pistes DFCI, points d'eau, sites SEVESO, lisières). | **Graphe du monde réel (World Model)** reliant forêts, sols sableux, plaines céréalières, WUI 50 m, routes, DECI et casernes CIS. |
| **Capacité d'anticipation (« What-If »)** | Incapable de répondre à : *« Et si un feu part à Fontainebleau en même temps qu'un feu de moisson en Brie par vent NE 45 km/h ? »* | **Simulateur de réalité intégré** (physique + Monte Carlo) testant virtuellement plusieurs seuils et placements d'engins **avant** d'engager le budget. |
| **Ruptures climatiques & hors-saison** | Sur-apprend le passé (lisse l'anomalie 2022 ou rate un feu d'avril 2026). | **Hybride Physique + ML + Boucle fermée** : s'appuie sur les lois physiques du combustible (AFDRS/CFFDRS) et s'auto-recalibre après chaque événement. |
| **Adoption par les chefs de centre & le Préfet** | Effet « boîte noire » rejeté sur le terrain. | **White-Box native** : chaque recommandation cite ses facteurs physiques déclencheurs, son coût SPV estimé et reste validée par l'humain (**Human-in-the-Loop**). |

---

## 2. Le « World Model » : Cartographie de la Réalité & Facteurs Multi-Sources (France + International)

Le système ne dépend pas d'une seule variable (l'IFM). Il ingère et relie **6 familles de facteurs** directement inspirées de vos analyses Seine-et-Marne et des meilleures pratiques mondiales :

| Famille de facteurs | Paramètres & Métriques intégrés | Origine / Benchmark inspirant | Rôle dans la prédiction & simulation |
| :--- | :--- | :--- | :--- |
| **1. Atmosphère & Météo fine** | Sous-indices **FFMC** (inflammabilité fine), **DMC/DC** (sécheresse profonde), **ISI** (vitesse vent), température horaire, humidité relative min, rafales & direction du vent, foudre (Météorage). | **Canada (CFFDRS / SOPFEU)** + Météo-France | Distingue un feu rapide d'herbes/landes par vent fort d'un feu profond de sous-bois ; couvre **mars à octobre** (au-delà de juin–septembre). |
| **2. Combustible, Sol & Biomasse** | Essences **BD Forêt v2** (pins sylvestres, landes à callune/fougère aigle vs feuillus), nature du sol (**sables drainants** de Fontainebleau), humidité sols **SIM2 (8 km)**, stress hydrique foliaire **Sentinel-2 (NDVI/NDMI)**, pentes **MNT IGN**. | **Australie (AFDRS — 8 modèles de combustibles)** + **Brandebourg** | Corrige le biais majeur de l'IFM : un même temps sec rend les sables/landes de Fontainebleau inflammables bien avant les feuillus ou les plaines humides. |
| **3. Territoire Dual & Activité Humaine (90 % des causes)** | Calendrier et fenêtres critiques des **moissons en Brie** (pic 17h–20h), affluence touristique Fontainebleau (15 M/an, week-ends/jours fériés), trafic corridors **A4/A5/A6/LGV**, densité bâtie **WUI (zone 50 m / 200 m)**, statut **OLD**. | **Préfecture 77** + **Portugal (Aldeia Segura)** + **Catalogne (EFIRECOM)** | Anticipe les pics d'éclosions anthropiques et la **simultanéité Brie + Fontainebleau** (Q6) invisible dans la BDIFF seule. |
| **4. Capacité Opérationnelle & Infrastructure** | Localisation des **CIS**, **isochrones réels** (< 10 min / > 15 min), réseau des **Points d'Eau Incendie (DECI)**, praticabilité des **pistes DFCI**, sites **SEVESO** & zones classées **UNESCO/Natura 2000**, disponibilité **SPP/SPV** sans dégrader le **SUAP**. | **SDIS 77 (SDACR / DECI)** + **Brandebourg (M8.3)** | Permet au simulateur de calculer les délais réels d'attaque (`TCI_10`) et d'optimiser le pré-positionnement des CCF/GIFF. |
| **5. Détection Temps Réel & Contre-Audit** | Alertes caméras optiques **Pyronear** (77, 91, 78 — triangulation interdépartementale), détections thermiques satellitaires **NASA FIRMS / Copernicus EFFIS**, capteurs IoT gaz ciblés (micro-zones SEVESO/UNESCO), appels 18/112 anonymisés. | **Pyronear (Fontainebleau avr. 2026)** + **Brandebourg (FireWatch)** + **ALERTCalifornia** | Alimente la boucle temps réel, suit `TFAD < 15 %`, et neutralise la **Loi de Goodhart** (sous-déclaration) par contre-audit indépendant. |
| **6. Économie, KPIs & Garde-fous** | Barèmes coût jour-garde SPV/SPP/CCF, historique normalisé **K01–K15** (`ha / 1 000 ha boisés`, médiane 5 ans, Jaccard Top 10), `REP` (€/ha épargné), `IFC` (fiabilité cause), contraintes RGPD & maille de restitution *massif*. | **Atelier 1 KPI & Catalogue Groupe 8** + **Portugal (AGIF 58/42)** | Force le système à optimiser le **vrai compromis CASDIS** (couverture vs mobilisation à vide) sans biais ni stigmatisation communale. |

---

## 3. Architecture du Système Multi-Agents (6 Agents + Human-in-the-Loop)

```mermaid
flowchart TD
    subgraph DATA ["1. Couche Données & Capteurs (Architecture Médaillon Parquet)"]
        D1["Météo-France (IFM, FFMC, DC, SIM2, Vent)"]
        D2["IGN (BD Forêt, MNT) + Sentinel-2 (NDVI/NDMI)"]
        D3["BDIFF + CODIS 77 anonymisé + DECI/DFCI"]
        D4["Pyronear (77/91/78) + NASA FIRMS / EFFIS"]
        D5["Contexte Humain (Moissons Brie, Affluence, A4/A5/A6)"]
    end

    subgraph AGENTS ["2. Écosystème Multi-Agents Orchestré (Boucle Continue)"]
        A1["Agent 1 : SENTINELLE\nIngestion 24/7, contrôle qualité,\ndétection d'anomalies & alertes"]
        A2["Agent 2 : CARTOGRAPHE DU MONDE\nMise à jour du World Model\n(Graphe Spatial Massifs-DECI-WUI-SEVESO)"]
        A3["Agent 3 : PRÉDICTEUR HYBRIDE (White-Box)\nModèle ML (LightGBM+SHAP) +\nPhysique AFDRS/CFFDRS (IDOT-77)"]
        A4["Agent 4 : SIMULATEUR DE RÉALITÉ\nPropagation (Rothermel / Automates) +\nMonte Carlo & Simultanéité Brie/Fontainebleau"]
        A5["Agent 5 : ARBITRE TACTIQUE & BUDGET\nOptimisation Option C (Paliers N1/N2/N3),\npré-positionnement CCF & coût CASDIS/SPV"]
        A6["Agent 6 : AUDITEUR & APPRENTISSAGE\nComparaison Prévu vs Réel (FIRMS/CODIS),\nrecalibrage seuils, contrôle TFAD & éthique"]
    end

    subgraph HITL ["3. Décision Humaine & Action Terrain (Human-in-the-Loop)"]
        H1["Briefing État-Major SDIS 77 (17h00)\nDashboard Power BI + Explicabilité White-Box"]
        H2["Validation Officier CODIS / Préfet\nOrdres GIFF/CCF, PMV A4/A5/A6, SMS Brie, FR-Alert"]
    end

    DATA --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A5
    A5 --> H1 --> H2
    H2 -. "Retour terrain & sinistres réels" .-> A6
    D4 -. "Contre-audit satellitaire" .-> A6
    A6 -. "Recalibrage poids & seuils (Closed-Loop)" .-> A3
    A6 -. "Mise à jour état combustible" .-> A2
```

### Fiche détaillée des 6 Agents

#### Agent 1 — **Sentinelle** *(Perception & Fusion Continue)*
- **Mission :** Collecte et harmonise en continu les flux hétérogènes (API Météo-France, SIM2, Sentinel-2, Pyronear 77/91/78, NASA FIRMS, calendrier moissons, week-ends) dans votre couche **Parquet (Bronze → Silver)**.
- **Valeur ajoutée :** Détecte les ruptures hors saison (ex. sécheresse printanière d'avril) et impute automatiquement les capteurs manquants (stations Melun, Fontainebleau, Torcy) en journalisant la complétude.

#### Agent 2 — **Cartographe du Monde** *(World Model & Graphe Territorial)*
- **Mission :** Maintient une représentation sémantique et spatiale vivante de la Seine-et-Marne (maille **cellule 1 km² / massif** + **Knowledge Graph**) reliant : `Massif` ↔ `Substrat/Essence` ↔ `Humidité actuelle` ↔ `Piste DFCI` ↔ `Point d'Eau DECI` ↔ `Interface WUI 50 m / OLD` ↔ `Site SEVESO` ↔ `CIS & Isochrone`.
- **Valeur ajoutée :** Permet au système de *comprendre* la topologie réelle du risque (ex. : un feu sur sable sec à 800 m d'un site SEVESO sans point d'eau DECI n'a pas la même criticité qu'un feu de chaume isolé).

#### Agent 3 — **Prédicteur Hybride** *(Prévision Multi-Facteurs & Explicabilité White-Box)*
- **Mission :** Calcule à **J+1, J+3 et H+6** deux probabilités distinctes par massif/cellule :
  1. **Probabilité d'éclosion** (pilotée par *FFMC*, vent, affluence, moissons, historique normalisé).
  2. **Probabilité d'échappement `> 1 ha`** (pilotée par sécheresse profonde *DC/SIM2*, combustible *BD Forêt/NDVI*, pente, distance CIS/DECI).
- **Moteur hybride :** Modèle **biophysique** (type AFDRS/CFFDRS, robuste même hors distribution historique) + **Machine Learning interprétable** (*LightGBM / XGBoost* avec valeurs **SHAP**).
- **Sortie White-Box obligatoire :** Chaque alerte est accompagnée de sa décomposition causale en langage clair (*« Risque Élevé sur Fontainebleau-Sud : +38 % sécheresse sableuse SIM2, +29 % vent NE 42 km/h, +21 % pic affluence dimanche »*).

#### Agent 4 — **Simulateur de Réalité** *(Jumeau Numérique & Scénarios « What-If »)*
- **Mission :** Rejoue et anticipe la dynamique réelle du territoire **avant** la prise de décision via deux moteurs couplés :
  1. **Simulateur de propagation physique** (équations de **Rothermel** / automates cellulaires sur MNT IGN + BD Forêt + champ de vent) : estime la surface brûlée potentielle à H+15 min, H+30 min et H+60 min selon le délai d'arrivée en eau (`TCI_10`).
  2. **Simulateur de charge opérationnelle (Monte Carlo)** : simule 1 000 scénarios de journées critiques (dont la **simultanéité** feu de moisson en Brie + départ à Fontainebleau) pour tester la saturation des GIFF/CCF et l'impact sur le SUAP.
- **Usage direct pour l'État-Major :** Permet de comparer en un clic **Option A vs Option B vs Option C** sur les conditions météo de demain : *« Si on pré-positionne 2 CCF à la Croix de Toulouse et 1 à Crécy dès 12h, le risque de feu > 1 ha chute de 62 % pour un surcoût de X k€ sans entamer la réserve SUAP. »*

#### Agent 5 — **Arbitre Tactique & Budgétaire** *(Optimisation sous Contraintes & Préparation d'Ordres)*
- **Mission :** Traduit les résultats de prédiction et de simulation en **recommandations concrètes conformes au SDACR et au budget CASDIS** :
  - Choix du palier par massif (**N1 Veille / N2 Prévention ciblée / N3 Choc initial**).
  - Points optimaux de pré-positionnement CCF/GIFF maximisant `TCI_10 ≥ 85 %` sous plafond d'astreinte SPV.
  - Pré-génération (prête pour validation humaine en 1 clic) des messages ciblés : **PMV autoroutes A4/A5/A6**, **alerte SMS agriculteurs Brie**, **briefing patrouilles ONF/SDIS**, et gabarit d'arrêté préfectoral / **FR-Alert** si seuil extrême.
- **Garde-fou absolu :** Aucune décision opérationnelle ou réglementaire n'est déclenchée sans validation de l'officier CODIS / du Préfet (**Human-in-the-Loop**).

#### Agent 6 — **Auditeur & Apprentissage Continu** *(Closed-Loop, Qualité & Éthique)*
- **Mission :** Ferme la boucle après chaque journée de saison :
  - Confronte prédictions vs événements réels (CODIS 77 + BDIFF + **contre-audit satellitaire NASA FIRMS / Copernicus EFFIS** pour neutraliser la Loi de Goodhart).
  - Mesure les KPIs réels (`K03`, `K06`, `K07`, `K08`, `K15`, `TCI_10`, `TFAD`, `IFC`, `REP`) et trace les actes de dissuasion terrain (pour lever le **paradoxe de la prévention**).
  - Détecte les dérives (faux négatifs sur un massif, hausse de `TFAD > 15 %`) et propose un **recalibrage contrôlé** des poids de l'Agent Prédicteur et des seuils locaux.
  - Garantit la **conformité RGPD** (anonymisation 18/112) et la restitution publique à la **maille massif** (anti-stigmatisation communale).

---

## 4. Comment ce Système Agentique s'intègre et orchestre vos 10 Solutions

Ce système n'est pas une « 11e solution isolée » : il devient le **cerveau orchestrateur** qui unifie et démultiplie les 10 solutions terrain :

| Brique de notre Système Agentique | Solutions terrain qu'elle pilote / valorise directement |
| :--- | :--- |
| **Agent 1 (Sentinelle)** | **S3** (Pyronear 77–91–78), **S8** (Flux 1st-Party & NASA FIRMS/EFFIS), **S9** (IoT Gaz & Drones ciblés). |
| **Agent 2 (Cartographe World Model)** | **S5** (Cartographie isochrones & Points d'eau DECI), **S6** (Zonage OLD 50 m / 200 m & Villages Sûrs). |
| **Agent 3 (Prédicteur Hybride)** | **S1** (Indice composite explicable IDOT-77 / Bio-FWI mars–octobre). |
| **Agent 4 (Simulateur de Réalité)** | **S2** (Simulateur d'arbitrage Option A/B/C), **S4** (Simultanéité Moissons Brie + Fontainebleau), **S10** (Jumeau Numérique 4D). |
| **Agent 5 (Arbitre Tactique)** | **S2** (Paliers N1/N2/N3), **S4** (SMS Moissons Brie), **S5** (Pré-positionnement CCF), **S7** (PMV A4/A5/A6, Patrouilles, FR-Alert). |
| **Agent 6 (Auditeur Closed-Loop)** | **S8** (Anti-Goodhart, RGPD, `IFC`, `TCI_10`), **S10** (Gouvernance RACI AGIF-like & bilan CASDIS). |

---

## 5. Trajectoire Réaliste de Mise en Œuvre (Du MVP Soutenance au Déploiement 2027–2030)

Pour que cette ambition reste **100 % crédible devant la Direction du SDIS 77 et le jury HETIC** (zéro effet « science-fiction »), elle se déploie en **3 paliers incrémentaux** :

| Palier | Horizon | Ce qui est concrètement construit & livré | Stack technique réaliste |
| :--- | :--- | :--- | :--- |
| **Niveau 1 — MVP Démontrable** | **Soutenance Déc. 2026 / Printemps 2027** | • Pipeline Parquet existant enrichi (BDIFF + Météo-France + IGN BD Forêt + SIM2).<br>• **Agent Prédicteur Hybride** (Score IDOT-77 + LightGBM/SHAP White-Box par massif).<br>• **Mini-Simulateur « What-If »** rejouant 2019–2023 (comparaison Option A/B/C + simulation simultanéité Brie/Fontainebleau).<br>• **Orchestration agentique légère** générant le briefing quotidien 17h00 explicable + KPIs dans Power BI. | Python (`DuckDB`, `GeoPandas`, `LightGBM`, `SHAP`), orchestration légère (`LangGraph` / Python workflows), **Power BI** (`.pbip`) + démo interactive. |
| **Niveau 2 — Pilote Opérationnel** | **Saison Feux 2027 (mai–sept.)** | • Connexion temps réel API Météo-France / SIM2 / Sentinel-2 / **Pyronear (77–91–78)**.<br>• Intégration des alertes **Moissons Brie** et couplage **PMV autoroutes**.<br>• Début de la boucle fermée (**Agent Auditeur**) avec contre-audit **NASA FIRMS / EFFIS** et suivi `TFAD < 15 %`. | API REST, Airflow/Prefect, PostGIS, hébergement souverain cloud français ou infra SDIS 77. |
| **Niveau 3 — World Model & Jumeau 4D** | **2028–2030** | • **Knowledge Graph complet (Neo4j)** : Massifs, Pistes DFCI, Points d'eau DECI, OLD, Sites SEVESO (interrogeable en GraphRAG).<br>• **Simulateur physique Rothermel** haute résolution + couplage temps réel **Nexsis 18-112** (vrai `TCI_10`).<br>• Auto-recalibrage supervisé inter-saisons. | Neo4j / PostGIS, moteur propagation feu (ex. `Cell2Fire` / Rothermel Python/C++), connecteur Nexsis anonymisé. |
