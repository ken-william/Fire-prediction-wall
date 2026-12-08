# Analyse d'Écosystème (SDIS 77 & International) et 10 Propositions de Solutions Optimisées & Classées (Saison 2027–2030)

> [!NOTE]
> **Actualisation des données (Décembre 2026)** : Les chiffres préliminaires d'Atelier 1 ont été rectifiés par l'audit officiel (**`221` feux / `52,9133 ha` BDIFF 2019–2025**, rupture **`1 960 ha` juillet 2026**, matrice MdF `0,00 %` Orange / `20,00 %` Jaune en saison). Voir [rectificatif-atelier1.md](../analyse/rectificatif-atelier1.md) et [dossier_soutenance_etapes_1_a_8.md](../dossier_soutenance_etapes_1_a_8.md).

> **Projet :** Prévention, Détection et Aide à la Décision Feux de Forêt — Seine-et-Marne (SDIS 77)  
> **Base analytique :** Synthèse croisée des travaux du Groupe 8 (Atelier 1 KPI, Catalogue K01–K15, Fiches Sources, Architecture Parquet, Feuille de Route Prospective) + Benchmark terrain France & International vérifié (2025–2026)  
> **Horizon :** Préparation Saison Feux 2027 et trajectoire pluriannuelle 2027–2030

---

## 1. Analyse de l'Écosystème Étudié : Réalités de la Seine-et-Marne (SDIS 77)

### 1.1 Un territoire dual unique en Île-de-France

La Seine-et-Marne (5 915 km²) ne ressemble ni aux massifs méditerranéens (PACA/Corse) ni au massif homogène des Landes. Son profil de risque combine **quatre réalités simultanées** qui expliquent l'inadéquation des outils nationaux standardisés :

| Dimension territoriale | Réalité observée en Seine-et-Marne (77) | Conséquence opérationnelle pour le SDIS 77 |
| :--- | :--- | :--- |
| **Massifs forestiers emblématiques** | **> 140 000 ha boisés** (24 % du territoire, **> 50 % des forêts d'Île-de-France**). Le seul **massif de Fontainebleau** (22 000 ha, Réserve de Biosphère UNESCO, Natura 2000, > 15 millions de visites/an) concentre jusqu'à **80 % des feux de forêt** du département (Guide pratique SDIS 77, oct. 2026). Autres massifs sensibles : Crécy, Villefermoy, Armainvilliers, Notre-Dame. | Substrat **sableux/siliceux ultra-drainant** à Fontainebleau (pins sylvestres, landes à callune et fougère aigle) : s'assèche beaucoup plus vite que la moyenne départementale, déclenchant des feux même en niveau météo « Vert » ou « Jaune ». |
| **Plaines céréalières (Brie & Gâtinais)** | Immenses surfaces agricoles exposées aux **feux de récoltes et de chaumes** en juillet–août (étincelles de moissonneuses, pic de stress hydrique vers 17h–19h). | **Risque critique de simultanéité (Q6)** : un feu de moisson en Brie et un départ de feu à Fontainebleau mobilisent les mêmes engins (**CCF / GIFF**), alors que les feux agricoles sont **absents de la BDIFF**. |
| **Interfaces Habitat-Forêt (WUI) & Axes** | Mitage périurbain dense en lisière (zone des 50 m / 200 m) + corridors autoroutiers et ferroviaires majeurs (**A4, A5, A6, LGV**). | Plus de **90 % des départs sont anthropiques** (mégots, barbecues, chantiers, agriculture). Risque immédiat pour le bâti, les usagers et la coupure d'axes stratégiques franciliens. |
| **Modèle humain & budgétaire SDIS 77** | Mixité **SPP / SPV** sous contrainte francilienne (disponibilité SPV réduite en journée de semaine) + prédominance du secours d'urgence aux personnes (**SUAP**) + enveloppe contrôlée par le **CASDIS**. | Impossible de généraliser une garde postée permanente sur tout le département sans dérapage budgétaire ni fragilisation du SUAP. |

### 1.2 Synthèse des acquis analytiques, KPIs et contraintes déjà établis

Les travaux déjà menés par l'équipe posent un diagnostic chiffré solide qu'aucune solution ne peut ignorer :

- **Sinistralité consolidée (2019–2025, BDIFF × IGN, 140 000 ha boisés) :** `221` feux, `52,9133 ha` brûlés sur `64/507` communes ; **médiane `K03` (2021–2025)** = `0,030 ha / 1 000 ha boisés` (`4,2300 ha`), pic BDIFF en **2020** (`24,1118 ha`, `K03 = 0,172`). **Rupture juillet 2026 (hors BDIFF) :** `1 960 ha` brûlés (`K03 = 14,000`).
- **Attaque initiale (Proxy K09) :** `93,21 %` des feux contenus `< 1 ha` (`206/221` feux `< 1 ha` sur BDIFF 2019–2025).
- **Paradoxe du seuil Météo des forêts (K06 / K07 / K08 / K15, MdF 2024–2025) :**
  - **Option A (Seuil Orange `>=3` uniforme) :** `K06 = 0,00 %` (`0 VP / 1 FP / 30 FN` en saison) — aucune couverture des départs en saison.
  - **Option B (Seuil Jaune+Orange `>=2` uniforme) :** `K06 = 20,00 %` en saison (`6/30` j-feux) / `10,71 %` annuel (`6/56` j-feux) ; en été sec **2026** (`89 j` J+O), le coût explose à **`800 k€–1,07 M€`** (`4 272 GIFF-h`, fatigue SPV et mobilisation à vide insoutenables).
  - **Option C (Dispositif gradué et territorialisé) :** l'arbitrage optimal (`150–250 k€/saison`, **`-79 % à -83 %` GIFF-h**, cible `K06 > 80 %` sur `mars–octobre` `12h–20h`), mais qui exige de dépasser la seule maille départementale de la Météo des forêts.
- **Angles morts & contraintes critiques identifiées :**
  1. **Fenêtre temporelle trop courte :** Météo des forêts n'est diffusée que de juin à septembre (archives depuis 2023 seulement) — or un départ de feu réel a été détecté à Fontainebleau dès **avril 2026** !
  2. **Accès First-Party (1P) non encore ouvert :** délais réels d'attaque (`Systel / Artémis / Nexsis 18-112`) et cartographie fine des Points d'Eau Incendie (`DECI`) à sécuriser.
  3. **Biais & éthique :** Loi de Goodhart (risque de sous-déclaration des petits feux), **paradoxe de la prévention** (une journée sans feu peut être un succès dissuasif), **stigmatisation communale** (restitution à la maille *massif*), **explicabilité « White-Box »** indispensable pour convaincre les chefs de centre et fonder juridiquement les arrêtés préfectoraux.

---

## 2. Historique des Dispositifs (France & 77) et Benchmark International

### 2.1 Ce qui a déjà été fait en France et en Seine-et-Marne

| Dispositif / Jalons | Réalité & Apports | Limites constatées pour le 77 |
| :--- | :--- | :--- |
| **BDIFF (depuis 2006)** | Historique national communal des feux de forêt (IGN / Min. Agriculture / Intérieur). | Exclut les feux agricoles/chaumes de la Brie ; taux élevé de causes « inconnues » ; sous-déclaration variable des `< 100 m²`. |
| **Météo des forêts (depuis 2023)** | Indicateur grand public (Vert/Jaune/Orange/Rouge) fondé sur l'IFM canadien, utile à la sensibilisation nationale. | Maille départementale trop grossière pour les sables de Fontainebleau ; confond inflammabilité fine et combustibilité lourde ; limité à juin–septembre. |
| **Loi n° 2023-580 du 10 juillet 2023 & décrets du 29 mars 2024** | Renforce massivement la prévention : annexion obligatoire des **OLD** (50 m / 200 m) aux PLU, attestation sur l'honneur obligatoire à la vente immobilière (bloquée par le notaire en cas de défaut), extension du classement à risque hors Sud. | Application encore hétérogène dans les communes périurbaines franciliennes faute d'outillage cartographique et de médiation locale. |
| **FR-Alert (Cell Broadcast national)** | Alerte population géolocalisée 4G/5G + LB-SMS sans application, utilisable sur les feux de forêt (mode réel + exercice). | Réservé aux **urgences graves / risques létaux** (plan ORSEC), pas à la vigilance préventive ordinaire. |
| **Pyronear déjà présent en Île-de-France (2025–2026)** | **Fait terrain vérifié :** le **SDIS 77** est déjà partenaire de **Pyronear** en forêt de Fontainebleau (détection en **avril 2026** du premier feu de l'année **20 minutes avant le premier appel 18**). Les voisins **SDIS 91** (2 stations posées en autonomie en 1 jour le 19 juin 2026, financées par Crédit Agricole ÎdF) et **SDIS 78 / ONF** (Rambouillet) utilisent la même brique open-source. | Couverture encore concentrée sur Fontainebleau ; les autres massifs (Crécy, Villefermoy, Armainvilliers) et lisières restent à mailler, avec un suivi strict des fausses alertes (`TFAD`). |
| **Prévention agricole 77 (Préfecture)** | Recommandations annuelles (juin 2025) : coupe-feux déchaumés, cuves d'eau mobiles, extincteurs sur engins, éviter le créneau critique de 19h. | Démarche encore largement déclarative/volontaire et déconnectée du pilotage data temps réel du CODIS 77. |

### 2.2 Benchmark International : Les leçons transférables au SDIS 77

| Pays / Programme | Innovation clé & Résultats vérifiés | Transposition directe pour le SDIS 77 |
| :--- | :--- | :--- |
| **Allemagne — Brandebourg (*IQ FireWatch* + FEADER)** | Territoire **biophysiquement jumeau de Fontainebleau** (**1,1 M ha** de pins sur sols sableux à faible rétention d'eau ; 501 feux / 1 411 ha en 2022). **> 105 capteurs optiques** (700 km² scannés en **6 min**, portée **20 km**, précision **100 m** par triangulation inter-régionale *Kreuzpeilung*, **15 min** en moyenne entre détection et début d'extinction). Le filtrage IA a réduit les alertes opérateurs de **4 000–5 000 à 200–400/jour (> 90 % de baisse)**. Cofinancement **FEADER (M8.3)** : **4,2 M€** pour la modernisation FireWatch (50–60 capteurs) + **200 points d'eau** (bail 12 ans État/privés : **123 candidatures** pour 66 prévues). *Comparaison empirique terrain* : satellites **OroraTech** trop lents (heures, seuil **1–4 ha**) et **Dryad Silvanet** jugé pertinent uniquement pour des **infrastructures critiques localisées**. | **Validation empirique directe de nos solutions S3, S5 et S9** : triangulation interdépartementale 77–91–78 (Pyronear), baux/contrats points d'eau DECI cofinancés FEADER, et déploiement **strictement chirurgical** de l'IoT gaz sur micro-zones SEVESO/UNESCO. |
| **Australie — *AFDRS* (2022–2026)** | Remplacement d'un indice unique vieux de 60 ans par un **Fire Behaviour Index (FBI)** calculé sur **8 types de combustibles distincts** + humidité du combustible. | **Réponse scientifique directe au paradoxe du seuil 77** : différencier un sous-indice *landes/pins sableux* (Fontainebleau), *feuillus* (Crécy/Villefermoy) et *chaumes/herbes* (Brie). |
| **Portugal — *AGIF / SGIFR* & *Aldeia Segura* (post-2017)** | Après les mégafeux de 2017 (1,5 Md€ de pertes), réforme systémique : bascule budgétaire vers **58 % prévention / 42 % lutte** (647 M€/an, bénéfice estimé 701 M€/an et 47 Mt CO₂ évitées d'ici 2030), gouvernance **RACI** sur 6 étapes, brigades forestières intercommunales, programme **Aldeia Segura** (protection des villages WUI) et campagnes *Portugal Chama*. | **Modèle de gouvernance et de WUI** : structurer un RACI départemental SDIS 77 / ONF / Préfecture / Maires / Agriculteurs et un programme « Lisières & Villages Sûrs ». |
| **Californie (USA) — *ALERTCalifornia* & *Pano AI*** | > 1 300 caméras PTZ IA (nov. 2026), ~3 600 feux accompagnés en 2025 (> 50 % détectés avant l'appel 911). Co-financement État + opérateurs électriques + mécénat (Microsoft 5 M$). **Point de vigilance majeur :** Pano AI coûte ~50 000 $/an/station ; surtout, l'incendie de **Palisades (janv. 2025)** a prouvé que **la détection IA seule ne suffit pas** face au combustible non géré et aux vents violents. | Privilégier le modèle frugal open-source (**Pyronear**, zéro licence) plutôt que des offres SaaS onéreuses, et **toujours coupler détection + gestion du combustible (OLD) + attaque < 10 min**. |
| **Canada (Québec) — *SOPFEU* & *CFFDRS*** | Décomposition opérationnelle du FWI (**FFMC** pour l'inflammabilité fine vs **DC/DMC** pour la sécheresse profonde) + **zonage différencié** (zone intensive vs nordique) + co-financement public/privé (État, forestiers, Hydro-Québec). | Calibrer l'alerte du 77 sur le **FFMC + vent** pour les feux rapides d'herbes/landes, et sur le **DC/SIM2** pour la sécheresse profonde. |
| **Espagne (Catalogne) — *GRAF* & *EFIRECOM*** | Gestion proactive du combustible (coupures stratégiques) et **communication du risque segmentée par public** (résidents, touristes, agriculteurs). | Segmenter la communication 77 entre les **15 M de visiteurs** de Fontainebleau, les **riverains WUI** et les **céréaliers de la Brie**. |
| **Europe — *Dryad Silvanet* (IoT) & *Copernicus EFFIS / NASA FIRMS*** | Capteurs gaz solaires sous canopée détectant les **feux couvants en quelques minutes avant la fumée** ; satellites thermiques indépendants. | Déploiement **chirurgical** d'IoT gaz uniquement sur zones blanches optiques / sites SEVESO, et usage gratuit de **FIRMS/EFFIS** comme contre-audit anti-Goodhart. |

---

## 3. Méthodologie de Classification et de Scoring (/100)

Pour classer objectivement nos 10 solutions en intégrant **l'ensemble des KPIs, contraintes et réalités** analysés, chaque proposition est évaluée sur **5 critères pondérés (total 100 points)** :

| Critère | Poids | Ce qu'il mesure concrètement (lien direct avec vos travaux) |
| :--- | :---: | :--- |
| **1. Impact sur les KPIs critiques** | **30 pts** | Réduction de `K03` (ha brûlés / 1 000 ha), hausse de `K06` (couverture) et `TCI_10` / `K09` (`< 1 ha`), réduction de `K07/K08` (mobilisation à vide) et maîtrise du **pic de simultanéité**. |
| **2. Faisabilité & rapidité 2027** | **25 pts** | Déployable avant/pendant la saison 2027, maturité technologique, indépendance vis-à-vis des blocages d'accès aux données 1st-Party internes. |
| **3. Soutenabilité budgétaire & humaine (SPP/SPV)** | **20 pts** | Maîtrise CAPEX/OPEX pour le CASDIS, protection de la disponibilité SPV et du SUAP, accès aux co-financements (FEADER, mécénat, État). |
| **4. Adéquation territoriale 77** | **15 pts** | Capacité à traiter la **dualité** Fontainebleau (sables/UNESCO/15 M visiteurs) + Brie (moissons) + WUI francilienne + hors saison (printemps/automne). |
| **5. Robustesse juridique, éthique & terrain** | **10 pts** | Explicabilité « White-Box » (adhésion chefs de centre & arrêtés préfectoraux), conformité RGPD/Loi 2023/SDACR, parades anti-Goodhart et anti-stigmatisation. |

---

## 4. Les 10 Propositions de Solutions Optimisées (Classées du Rang 1 au Rang 10)

### Synthèse du Classement Général

| Rang | Code | Solution proposée | Pilier | Inspiration principale | Impact KPI (/30) | Faisab. 2027 (/25) | Coût/RH (/20) | Territoire 77 (/15) | Éthique/Terrain (/10) | **Score (/100)** | Horizon |
| :---: | :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **S2** | **Dispositif gradué 3 paliers + Simulateur BI d'arbitrage (Option C)** | Décision & Seuil | SDIS 77 (Option C) + SOPFEU | 27 | 24 | 19 | 13 | 9 | **92** | **Vague 1 (2027)** |
| **2** | **S3** | **Maillage optique IA frugal 77–91–78 (Extension Pyronear)** | Détection précoce | Pyronear (77/91/78) + Brandebourg | 26 | 23 | 18 | 14 | 9 | **90** | **Vague 1 (2027)** |
| **3** | **S1** | **Indice composite explicable « IDOT-77 / Bio-FWI » (mars–oct.)** | Prévision & IA | Australie AFDRS + Canada CFFDRS | 28 | 20 | 18 | 15 | 9 | **90** | **Vague 1 (2027)** |
| **4** | **S4** | **Pacte agricole « Moissons Sûres en Brie » & alerte chaumes** | Territoire agricole | Préfecture 77 + Portugal SGIFR | 24 | 22 | 19 | 15 | 8 | **88** | **Vague 1 (2027)** |
| **5** | **S5** | **Pré-positionnement isochrone (< 10 min) & Plan DECI Forestier** | Tactique & Eau | Brandebourg (M8.3) + SDIS Sud | 27 | 18 | 15 | 14 | 8 | **82** | **Vague 2 (2027–28)** |
| **6** | **S7** | **Dissuasion comportementale (PMV A4/A5/A6, patrouilles, FR-Alert)** | Comportement & Alerte | Portugal Chama + Catalogne EFIRECOM | 22 | 21 | 16 | 14 | 8 | **81** | **Vague 1–2 (2027)** |
| **7** | **S8** | **Socle Data 1st-Party anonymisé & contre-audit satellitaire (FIRMS/EFFIS)** | Qualité & Gouvernance | Copernicus EFFIS + Nexsis 18-112 | 23 | 17 | 17 | 12 | 10 | **79** | **Vague 2 (2027–28)** |
| **8** | **S6** | **Programme « Lisières & Villages Sûrs 77 » (OLD Loi 2023 data-driven)** | Interface WUI | Portugal Aldeia Segura + Loi 2023 | 23 | 15 | 15 | 14 | 9 | **76** | **Vague 2 (2027–28)** |
| **9** | **S9** | **Capteurs IoT gaz sous-canopée & drones thermiques sur micro-zones** | Détection chirurgicale | Allemagne Dryad Silvanet | 19 | 15 | 12 | 12 | 8 | **66** | **Vague 2–3 (2028)** |
| **10** | **S10** | **Gouvernance intégrée RACI + Jumeau Numérique / Ontologie GraphRAG** | Prospective 4D | Portugal AGIF + Roadmap Groupe 8 | 24 | 10 | 11 | 13 | 8 | **66** | **Vague 3 (2028–30)** |

---

### Détail opérationnel des 10 propositions

#### Rang 1 — S2 : Dispositif Gradué à 3 Paliers & Simulateur Power BI d'Arbitrage CASDIS (`92/100`)
- **Principe :** Mettre en œuvre immédiatement l'**Option C** en industrialisant le pipeline médaillon Parquet + le rapport Power BI (Écrans 1 à 3) dans le briefing quotidien d'état-major (veille à 17h) :
  - *Palier 1 (Veille active)* : caserne standard + monitoring caméras/météo.
  - *Palier 2 (Prévention ciblée — dès Jaune sur massifs critiques)* : patrouilles mobiles mixtes ONF/SDIS et guet armé sur Fontainebleau, Crécy, Villefermoy, sans mobilisation générale départementale.
  - *Palier 3 (Choc initial — Orange/Rouge)* : gardes postées GIFF/CCF et arrêtés d'accès.
- **KPIs impactés :** Réduit `K07/K08` (`-79 % à -83 %` GIFF-h vs Option B, soit `150–250 k€/saison` contre `800 k€–1,07 M€` en été sec 2026) tout en faisant passer `K06` de `20,00 %` (en saison, `10,71 %` annuel ; `0,00 %` en Option A) vers une cible `> 80 %` sur `mars–octobre` (`12h–20h`) ; maximise `REP` (€/ha épargné).
- **Pourquoi #1 :** Zéro coût d'infrastructure lourde, directement adossé aux livrables déjà construits par l'équipe (Power BI + Parquet), protège immédiatement le budget CASDIS et la disponibilité SPV/SUAP.

#### Rang 2 — S3 : Extension & Maillage Interdépartemental Francilien de Détection Optique IA Frugale — Pyronear (`90/100`)
- **Principe :** Capitaliser sur le déploiement **déjà prouvé** de Pyronear à Fontainebleau (feu détecté en avril 2026 **20 minutes avant le premier appel 18**) et chez les voisins (SDIS 91, SDIS 78/ONF) pour équiper 6 à 10 points hauts complémentaires (pylônes télécoms, châteaux d'eau) couvrant **Crécy, Villefermoy, Armainvilliers et les lisières Est**. Architecture open-source (Apache 2.0 / AGPL-3.0, **zéro frais de licence**, micro-ordinateur edge + 2 caméras PTZ 360°, solaire/4G, pose < ½ journée).
- **Modèle économique optimisé :** Co-financement mécénat territorial (sur le modèle déjà actif du **Crédit Agricole d'Île-de-France** en Essonne) + fonds européens FEADER (modèle Brandebourg), soit une fraction minime du coût d'offres commerciales (Pano AI ~50 k$/an/station).
- **KPIs impactés :** Améliore fortement `TCI_10` et `K09` (`< 1 ha`), couvre **toute l'année** (y compris avril–mai et octobre hors Météo des forêts), piloté par `TFAD < 15 %` (levée de doute zoom opérateur CODIS).

#### Rang 3 — S1 : Indice Composite Territorialisé & Explicable « IDOT-77 / Bio-FWI » (`90/100`)
- **Principe :** Inspiré de l'**AFDRS australien** (modèles par type de combustible) et du **CFFDRS canadien** (séparation FFMC vs DC), remplacer la lecture brute de la Météo des forêts par un score transparent calculé par **massif** de **mars à octobre** :
  - *Composante Inflammabilité fine (FFMC + vent horaire + humidité air)* : capte les départs éclairs sur landes sèches, bords d'autoroutes et chaumes.
  - *Composante Sécheresse & Combustible (SIM2 8 km + Sentinel-2 NDVI/NDMI + BD Forêt sables vs feuillus)* : capture la vulnérabilité spécifique des sables drainants de Fontainebleau.
  - *Composante Pression anthropique* : week-ends, vacances, affluence, période de moissons.
- **Exigence White-Box :** Chaque alerte affiche ses 3 facteurs déclencheurs en clair (*ex. : « Indice météo modéré MAIS sols sableux secs SIM2 + vent NE 40 km/h + pic week-end Fontainebleau »*), levant la défiance des chefs de centre et sécurisant les arrêtés préfectoraux.
- **KPIs impactés :** Cible directement `K06` (sensibilité) et `K15` (réduction des faux négatifs en Vert/Jaune).

#### Rang 4 — S4 : Pacte Agricole « Moissons Sûres en Brie » & Alerte Synchrone Chaumes/Forêts (`88/100`)
- **Principe :** Traiter l'angle mort majeur de la BDIFF (les plaines céréalières de la Brie/Gâtinais) en transformant les recommandations préfectorales en **convention opérationnelle active** avec la Chambre d'Agriculture 77, les syndicats et coopératives :
  - Flux SMS/alerte automatisé vers les exploitants dès que le couple vent + sécheresse rend la plage **16h–20h** critique (incitation au décalage nocturne/matinal).
  - Généralisation des **bandes déchaumées coupe-feux** en bordure de bois/routes et des **cuves d'eau mobiles** en bout de champ (attaque immédiate à la minute 1 par l'agriculteur).
  - Cartographie des accès champs et intégration des feux de chaumes dans le suivi CODIS.
- **KPIs impactés :** Réduit directement le **pic de départs simultanés (Q6)** en juillet–août, libérant les GIFF/CCF pour protéger Fontainebleau et les lisières.

#### Rang 5 — S5 : Pré-positionnement Tactique Isochrone (< 10 min) & Plan DECI Forestier (`82/100`)
- **Principe :** Croiser les temps de trajet réels depuis les CIS avec la cartographie des massifs et des Points d'Eau Incendie (DECI) pour résorber les « zones blanches » (> 15 min) :
  - Pré-positionnement mobile des CCF sur points stratégiques (Table du Roi, Croix de Toulouse, entrées de Crécy/Villefermoy) lors des jours Palier 2/3, ramenant le délai d'attaque de ~18 min à **< 6–10 min**.
  - Déploiement d'un programme incitatif de **réserves d'eau forestières** (citernes souples/enterrées, mares DFCI) inspiré du mécanisme *tenant-landlord* du **Brandebourg (FEADER)** associant ONF, communes et propriétaires privés.
- **KPIs impactés :** Agit directement sur `TCI_10` (cible `≥ 85 %`), `K09` (`< 1 ha`), `K14` (surface moyenne) et `K03`.

#### Rang 6 — S7 : Cellule de Dissuasion Comportementale & Alerte Multi-Canaux (`81/100`)
- **Principe :** Attaquer la racine des **90 % de feux anthropiques** avec une communication segmentée (modèle *Portugal Chama* / *Catalogne EFIRECOM*) :
  - Couplage API entre le niveau de vigilance 77 et les **Panneaux à Message Variable (PMV)** autoroutiers (SANEF/APRR sur A4, A5, A6) contre les jets de mégots.
  - Signalétique dynamique et patrouilles pédagogiques mixtes (SDIS / ONF / policiers municipaux) aux entrées et parkings de Fontainebleau les week-ends à risque (15 M visiteurs/an), **avec traçabilité des actes de dissuasion** pour lever le *paradoxe de la prévention* devant les élus.
  - Pré-rédaction et exercices de scénarios **FR-Alert (Cell Broadcast)** pour les évacuations rapides en WUI ou en forêt lors des crises extrêmes (Palier 3).
- **KPIs impactés :** Réduit `K01` (éclosions / 1 000 ha boisés) et documente l'efficacité des journées mobilisées sans feu (`K08`).

#### Rang 7 — S8 : Socle d'Intégrité Data 1st-Party Anonymisé & Contre-Audit Satellitaire (`79/100`)
- **Principe :** Résoudre durablement les limites de qualité de données identifiées par Harald et Linda :
  - Convention d'extraction anonymisée (RGPD) entre le CODIS 77 (`Systel / Artémis / Nexsis 18-112`) et le pipeline Parquet (horodatages alerte → arrivée eau, engins engagés, inclusion des feux de chaumes/broussailles).
  - **Double contrôle mensuel indépendant** croisant BDIFF + main courante CODIS avec les détections thermiques satellitaires gratuites (**NASA FIRMS / VIIRS** et **Copernicus EFFIS**).
  - Restitution publique systématiquement agrégée à la **maille massif** (et non communale) pour neutraliser la stigmatisation immobilière/touristique.
- **KPIs impactés :** Débloque le vrai `TCI_10` (remplace le proxy K09), fiabilise `IFC` (causes), mesure le vrai pic de simultanéité (Q6) et neutralise la **Loi de Goodhart**.

#### Rang 8 — S6 : Programme « Lisières & Villages Sûrs 77 » — Application Data-Driven des OLD (`76/100`)
- **Principe :** Transposer le programme portugais **Aldeia Segura** et opérationnaliser la **Loi du 10 juillet 2023** (décrets mars 2024) dans les communes riveraines des massifs prioritaires (Top 5 `K11` et lisières de Fontainebleau/Crécy/Villefermoy) :
  - Production automatique depuis le SIG (BD Forêt + Cadastre + zone 50 m / 200 m) des plans d'annexion **OLD au PLU** prêts à l'emploi pour les mairies rurales.
  - Priorisation des contrôles et accompagnements (notaires lors des ventes, copropriétés en lisière) sur les interfaces les plus combustibles, en veillant aux mesures d'évitement biodiversité (arrêté du 29 mars 2024, essentiel en zone Natura 2000).
- **KPIs impactés :** Réduit drastiquement la vulnérabilité des interfaces WUI, limite la propagation feu → bâti (`K02`, `K03`, `K14`) et protège les populations sans mobiliser de gardes SPV supplémentaires.

#### Rang 9 — S9 : Déploiement Chirurgical de Capteurs IoT Gaz Sous-Canopée & Drones Thermiques (`66/100`)
- **Principe :** Compléter les caméras optiques là où elles sont aveugles (reliefs de platières gréseuses, zones d'ombre, brume, nuit) sans tomber dans le surcoût d'une couverture totale :
  - Grappes ciblées de **capteurs gaz solaires ultra-précoces** (type *Dryad Silvanet*, détection des feux couvants avant apparition de la fumée) uniquement sur les **micro-zones ultra-sensibles** (abords de sites SEVESO adjacents aux bois, lisières ferroviaires, cœurs écologiques UNESCO de Fontainebleau).
  - Dotation en **drones thermiques** au niveau des groupements pour la levée de doute rapide et la détection de points chauds résiduels (prévention des reprises coûteuses en effectifs).
- **KPIs impactés :** Réduit les délais de détection en zones blanches (`TCI_10`) et les reprises d'incendie ; coût plus élevé que Pyronear, d'où un ciblage strict.

#### Rang 10 — S10 : Gouvernance Intégrée « Feu & Territoire 77 » & Trajectoire Jumeau Numérique / GraphRAG (`66/100`)
- **Principe :** Ancrer la transformation dans le temps long (2028–2030) sur le modèle de l'**AGIF portugaise** et de la feuille de route prospective du Groupe 8 :
  - **Volet Gouvernance :** Comité permanent léger (SDIS 77, Préfecture, ONF, Département, Chambre d'Agriculture, Maires forestiers) avec matrice **RACI** partagée, rééquilibrage progressif budget prévention/lutte et guichet unique de co-financement (État / Fonds Vert / FEADER / Mécénat).
  - **Volet Tech incrémental :**
    1. *2027* : Socle Parquet + Power BI + IDOT-77 (S1/S2/S8).
    2. *2028–2029* : **Knowledge Graph / Ontologie (Neo4j)** reliant Massifs, Pistes DFCI, Points d'Eau DECI et Sites SEVESO (interrogeable en GraphRAG en salle de crise).
    3. *2029–2030* : **Jumeau Numérique 4D** (MNT IGN + BD Forêt + modèle de propagation Rothermel) pour rejouer les saisons et calibrer les seuils par simulation avant déploiement.
- **Pourquoi Rang 10 au score 2027 mais indispensable stratégiquement :** Complexité technique et institutionnelle trop forte pour la seule saison 2027 (note faisabilité 10/25), mais **levier d'excellence et de différenciation majeur** à horizon 2028–2030.

---

## 5. Séquençage Stratégique (Feuille de Route 2027–2030)

```mermaid
flowchart LR
    subgraph V1 ["Vague 1 : Quick Wins Saison 2027 (0–6 mois)"]
        S2["#1 S2 — Option C graduée + Simulateur BI (92)"]
        S3["#2 S3 — Extension Pyronear 77-91-78 (90)"]
        S1["#3 S1 — Indice IDOT-77 / Bio-FWI (90)"]
        S4["#4 S4 — Pacte Moissons Sûres Brie (88)"]
        S7["#6 S7 — PMV A4/A5/A6 + Patrouilles + FR-Alert (81)"]
    end

    subgraph V2 ["Vague 2 : Consolidation Opérationnelle (2027–2028)"]
        S5["#5 S5 — Pré-positionnement <10 min & DECI (82)"]
        S8["#7 S8 — Protocole 1st-Party & Audit FIRMS/EFFIS (79)"]
        S6["#8 S6 — Programme OLD Lisières & Villages Sûrs (76)"]
    end

    subgraph V3 ["Vague 3 : Rupture & Résilience Long Terme (2028–2030)"]
        S9["#9 S9 — IoT Gaz ciblé SEVESO/UNESCO & Drones (66)"]
        S10["#10 S10 — Gouvernance RACI & Jumeau Numérique 4D (66)"]
    end

    V1 --> V2 --> V3
```

---

## 6. Matrice de Couverture : Solutions × KPIs × Contraintes SDIS 77

| Solution | KPIs principaux améliorés | Contrainte majeure levée | Risque résiduel & Parade |
| :--- | :--- | :--- | :--- |
| **S2 (Option C + BI)** | `K06`, `K07`, `K08`, `REP` | Budget CASDIS & disponibilité SPV/SUAP | Paradoxe prévention → publier avec contexte météo & actes dissuasifs. |
| **S3 (Pyronear 77-91-78)** | `TCI_10`, `K09`, `TFAD` | Détection hors juin–sept. (avril/oct.) & CAPEX | Fatigue opérateur CODIS → suivi strict `TFAD < 15 %` + réentraînement continu. |
| **S1 (IDOT-77 / Bio-FWI)** | `K06`, `K15`, `K03` | Maille départementale IFM & défiance terrain | Effet boîte noire → sortie **White-Box** obligatoire (3 facteurs explicites). |
| **S4 (Moissons Brie)** | Pic simultanéité (`Q6`), `K01` | Angle mort agricole hors BDIFF | Adhésion agriculteurs → co-construction Chambre d'Agriculture (incitatif > punitif). |
| **S5 (Isochrone & DECI)** | `TCI_10 ≥ 85 %`, `K09`, `K14` | Zones blanches > 15 min & manque d'eau forêt | Coût infrastructures DECI → co-financement FEADER + contrats bailleurs. |
| **S7 (Comportemental)** | `K01`, `K08` | 90 % causes anthropiques & 15 M visiteurs | Usure des messages → ciblage dynamique jours N2/N3 + exercices FR-Alert. |
| **S8 (1st-Party & Sat.)** | `TCI_10`, `IFC`, `K03` | Opacité délais réels & Loi de Goodhart | Sensibilité RGPD/stigmatisation → anonymisation stricte + maille massif. |
| **S6 (OLD Villages Sûrs)** | `K02`, `K03`, `K11`, `K14` | Pression WUI & faible outillage mairies | Conflit biodiversité Natura 2000 → respect arrêté 29 mars 2024 (évitement). |
| **S9 (IoT Gaz & Drones)** | `TCI_10` (zones blanches) | Zones d'ombre optique / reprises nocturnes | Coût/ha élevé → restriction stricte aux micro-zones SEVESO / UNESCO. |
| **S10 (AGIF + Jumeau 4D)** | Tous KPIs (horizon 2030) | Silos institutionnels & rupture climatique | Risque « effet vitrine » → n'activer Phase 2/3 qu'après consolidation Vague 1/2. |

---

## 7. Sources & Références Vérifiées

- **Travaux internes Groupe 8 (dépôt GitHub `ken-william/Fire-prediction-wall` & Drive) :** `README.md`, `Atelier1_KPI_Seine_et_Marne.md` (branche `feature/cadrage-questions`), `kpis.md` & `arbre-kpis.md` (`feature/dataviz-maquettes-powerbi`), `fiches-sources-seine-et-marne.md` (`feature/sources-feux-seine-et-marne`), `donnees-cibles.md` (`feature/modelisation-dataviz-mercredi`), `feuille_de_route_vision_prospective`.
- **Sources terrain France & Seine-et-Marne :** SDIS 77 (*Guide pratique*, oct. 2026 ; *Bilan d'activités 2025 / Perspectives 2026*), Préfecture de Seine-et-Marne (*Prévention feux de chaumes et de récoltes*, juin 2025), Loi n° 2023-580 du 10 juillet 2023 & décrets du 29 mars 2024 (OLD), Ministère de l'Intérieur (*FR-Alert*), **Pyronear** (`https://pyronear.org` — vérifié directement : déploiements SDIS 77 Fontainebleau, SDIS 91 Essonne, SDIS 78/ONF Rambouillet).
- **Sources internationales :** European Environment Agency / Climate-ADAPT (*Portuguese Integrated Rural Fire Management System — AGIF/SGIFR*, mars 2026), EU CAP Network (*FireWatch automated fire detection — Brandenburg Case Study*, juil. 2025), CSIRO / Bureau of Meteorology (*Australian Fire Danger Rating System — AFDRS*, 2024), UC San Diego / CAL FIRE (*ALERTCalifornia*, 2025–2026), SOPFEU Québec (*Statistiques & CFFDRS*, 2026), Dryad Networks (*Silvanet*, 2025–2026).
