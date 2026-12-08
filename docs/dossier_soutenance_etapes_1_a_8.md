# Dossier de Soutenance — Étapes 1 à 8
## Optimisation de la Prévention et du Pré-positionnement Feux de Forêt — SDIS 77 (Saison Feux 2027)

---

| Métadonnée | Détail |
| :--- | :--- |
| **Commanditaire** | Direction du Service Départemental d'Incendie et de Secours de Seine-et-Marne (**SDIS 77**) — Arbitrage CASDIS |
| **Formation & Projet** | **Master MD5 HETIC** — Projet Data & IA Appliquée (*Fire-Prediction-Wall*) |
| **Équipe (Groupe 8)** | **Théophane (Théo) Kengni** *(Chef de projet)* · **Harald Maforikan** *(Data Sources, Qualité & Conformité)* · **Mikael (Mike) Ndedi** *(Data Engineering, IA & Prototype 2D/3D)* · **Linda Makamta** *(Data Analytics, KPIs RACER & ROI BI)* |
| **Horizon opérationnel** | Préparation de la **Saison Feux 2027** (déploiement dès le 1er mars 2027) |
| **Date de soutenance** | **11 décembre 2026** |
| **Sources officielles vérifiées** | BDIFF 77 (2019–2025, `221` feux) · Météo des Forêts 77 (2024–2026, `371` jours) · INSEE COG 77 (`507` communes) + IGN `geo.api.gouv.fr` · IGN BD Forêt v2 · Bilan ouvert Mégafeu Juillet 2026 (ONF/SDIS 77/CD77) · Arrêté SPV du 29 septembre 2026 |

---

### Synthèse Exécutive — 5 Chiffres Clés Vérifiés

1. **`221` feux / `52,91 ha` (BDIFF 2019–2025) vs `1 960 ha` en 48 heures (12–13 juillet 2026) :** Sur sept années officielles BDIFF, le SDIS 77 contient **`93,21 %`** des départs sous `1 ha` (médiane `50 m²`). Mais la rupture historique des 12–13 juillet 2026 à Trois-Pignons / Faisanderie (`1 960 ha`, soit **`37×`** les sept années cumulées et ~`10 %` du massif de Fontainebleau) démontre un régime de risque à **queue lourde** (*fat tail*).
2. **`0 %` de couverture Orange & `34,39 %` des feux hors-saison :** Sur la matrice réelle 2024–2025 (`56` jours-feux), le niveau **Orange** ne couvre **`0,00 %`** des journées-feux et le niveau **Jaune** seulement **`20,00 %`** en saison (`10,71 %` sur l'année). Parallèlement, **`34,39 %`** des feux BDIFF (`76/221`, dont **`38` en avril**) surviennent hors de la campagne juin–septembre de Météo des Forêts.
3. **`66,97 %` des feux & `90,25 %` des surfaces entre `12h00` et `19h59` :** L'analyse horaire prouve qu'un pré-positionnement ciblé sur la fenêtre **`12h–20h`** (8h/24h) capture l'essentiel du risque destructeur (`13h–19h59` = `62,90 %` des feux et `80,38 %` des surfaces ; inclure `12h` capture `90,25 %` des surfaces) tout en protégeant la disponibilité SPV lors du **pic mardi–mercredi (`35,29 %` des feux)**.
4. **Dualité territoriale `+64,83 %` hors Fontainebleau :** Le Massif de Fontainebleau (12 communes) concentre **`71,95 %`** des départs (`159/221`, `60,87 %` des surfaces), mais chaque feu du **Reste du 77** brûle en moyenne **`+64,83 %`** de surface supplémentaire (`0,3339 ha` vs `0,2026 ha`, médiane `2×` plus élevée) et représente **6 des 10 plus grands feux** BDIFF (dont 4 liés aux travaux).
5. **Option C (`150–250 k€/saison`) vs Option B (`800 k€–1,07 M€`) → ROI `×10 à ×20` :** En été sec type 2026 (`89` jours Jaune+Orange), l'Option C (`12h–20h` + ciblage territorial IDOT-77 mars–octobre) ramène la veille calendaire à **`~38 j` équiv. 24h (`-57,3 %`)** et réduit de **`-79 % à -83 %`** les heures-GIFF mobilisées (`~712 à 900 GIFF-h` vs `4 272 GIFF-h`, dépassant largement le plancher cible de **`≥ -65 %`**) face au coût de plusieurs millions d'euros d'un seul mégafeu.

---

### Sommaire

- [Étape 1 — Comprendre les données : périmètre, audit des 4 sources & 5 angles morts](#étape-1--comprendre-les-données)
- [Étape 2 — EDA 1 Brute : bilan BDIFF 2019–2025 & volatilité Météo des Forêts 2024–2026](#étape-2--eda-1-brute)
- [Étape 3 — Problématique SMART, arbre GQM & arbitrage Options A / B / C](#étape-3--problématique-smart)
- [Étape 4 — EDA 2 Ciblée : les 6 preuves analytiques de l'Option C](#étape-4--eda-2-ciblée)
- [Étape 5 — Étude Ouverte, Rupture Juillet 2026, Preuve Pyronear & Benchmark 5 Pays](#étape-5--étude-ouverte-rupture-2026--benchmark-international)
- [Étape 6 — Les 5 KPIs RACER Verrouillés & Garde-fous Éthiques](#étape-6--les-5-kpis-racer-verrouillés)
- [Étape 7 — ROI Sourcé CASDIS & Plan de Co-financement](#étape-7--roi-sourcé-casdis)
- [Étape 8 — Solution Choisie, Architecture 6 Agents, Prototype 2D/3D, Feuille de Route 2027 & Discours Oral Complet](#étape-8--solution-choisie-architecture-feuille-de-route-2027--discours-oral-complet)
  - [8.1 Portefeuille des 10 solutions optimisées (S1–S10)](#81-les-10-solutions-optimisées-et-classées-s1s10)
  - [8.2 Architecture 6 Agents White-Box + World Model](#82-architecture-6-agents-white-box--world-model)
  - [8.3 Prototype géospatial 2D/3D monochrome + Talk-to-Data](#83-le-prototype-géospatial-2d3d-monochrome--talk-to-data)
  - [8.4 Feuille de route incrémentale 2026–2030](#84-feuille-de-route-incrémentale-en-3-niveaux-20262030)
  - [8.5 Discours oral complet prêt à lire (18 minutes — 11 décembre 2026)](#85-discours-oral-complet-prêt-à-lire--soutenance-du-11-décembre-2026-18-minutes)
  - [8.6 Fiche Q&A de défense — Les 8 questions pièges du jury](#86-fiche-qa-de-défense--les-8-questions-pièges-du-jury)

---

## Étape 1 — Comprendre les données

### 1.1 Périmètre opérationnel de la Seine-et-Marne (SDIS 77)

La Seine-et-Marne constitue un territoire à **double vulnérabilité opérationnelle** unique en Île-de-France :
- **Superficie & démographie :** **`5 922,5 km²`** selon le référentiel communal INSEE (`592 250 ha`, couramment arrondi à `~5 915 km²` en emprise géographique IGN), **`507` communes** et **`1 468 108` habitants** (`communes_77.json`).
- **Couverture forestière :** **`> 140 000 ha` boisés** (taux de boisement de **`24 %`**, représentant plus de la moitié des massifs forestiers franciliens selon l'IGN BD Forêt v2 / Observatoire des Forêts).
- **Dualité biophysique et humaine :**
  1. **Au sud-ouest — Le Massif de Fontainebleau (`~22 000 ha`) :** pins sylvestres et landes à callune sur chaos gréseux et sols sableux à très faible rétention d'eau, entrecoupés de tourbières, soumis à une hyper-fréquentation (~15 millions de visites/an) et à des interfaces forêt-habitat (WUI) denses (Fontainebleau, Avon, Barbizon, Nemours, Trois-Pignons).
  2. **Au nord, à l'est et au centre — Le Reste du 77 (Brie, Gâtinais, massifs de Crécy, Villefermoy, Armainvilliers) :** grandes plaines céréalières et boisements morcelés, exposés aux feux de travaux/moissons estivaux, aux longs temps de transit des engins (CIS plus espacés) et au risque de simultanéité opérationnelle avec Fontainebleau.

### 1.2 Audit technique des 4 sources officielles vérifiées

Chaque source a été auditée directement sur fichier brut et intégrée dans notre pipeline ETL déterministe (`scripts/build_data.py`) :

| Source officielle | Fichier / API vérifié | Périmètre exact | Qualité, dérives de schéma & règles ETL |
| :--- | :--- | :--- | :--- |
| **1. BDIFF** *(IGN / Min. Agriculture & Intérieur)* | `bdiff/Incendies.csv` (`26 971` octets, UTF-8, séparateur `;`) | **`221` feux** (Type `F`), du **`2019-03-27`** au **`2025-11-05`** | **3 lignes d'en-tête métadonnées** à ignorer (alerte explicite sur la coexistence de l'ancien et du nouveau formulaire). **24 colonnes**. **`0 %` manquant** sur les clés cœur (`Année`, `Numéro`, `Code INSEE`, `Nom de la commune`, `Date de première alerte`, `Surface parcourue (m2)`). Surfaces **`166/221` (`75,11 %`) `Estimées`** contre **`55/221` (`24,89 %`) `Mesurées`**. |
| **2. Météo des Forêts** *(Météo-France)* | `mdf_2024.csv.gz`, `mdf_2025.csv.gz`, `mdf_2026.csv.gz` | **`371` jours** Dep 77 (`2024` : `120 j` ; `2025` : `120 j` ; `2026` : `131 j`) | **Dérive de schéma interannuelle critique :** `2024` (séparateur `,`, colonne `nom_dep`, `num_dep` non paddé `77`/`1`) → `2025` (séparateur `,`, colonne renommée **`dep_nom`**, `num_dep` non paddé) → `2026` (séparateur **`;`**, retour à `nom_dep`, **`num_dep` paddé sur 2 chiffres** `01`..`77`). **Convention métier :** bulletin publié jour `J` (~15h–16h UTC) donnant **`niveau_j1`** pour la validité **`J+1`** et `niveau_j2` pour `J+2` (`1=Vert`, `2=Jaune`, `3=Orange`, `4=Rouge`). |
| **3. INSEE COG 77 + IGN GeoAPI** | `communes_77.json` + `geo.api.gouv.fr` | **`507` communes** (`code`, `nom`, `population`, `surface`) | **Appariement `100,0 %` (`64/64` communes BDIFF)** sur `Code INSEE` et `Nom`. `communes_77.json` ne contenant pas de géométrie lat/lon, enrichissement déterministe via l'API officielle `geo.api.gouv.fr` (centroïdes **WGS84** appariés à **`64/64 = 100 %`** + contours simplifiés embarqués pour fonctionnement hors-ligne). |
| **4. IGN BD Forêt v2** *(Observatoire des Forêts)* | Référentiel national forestier (`data.gouv.fr`) | **`> 140 000 ha`** boisés (77) ; **`~22 000 ha`** Massif de Fontainebleau | Dénominateur fixe de normalisation pour `K03` (`140 × 1 000 ha boisés`) et socle de caractérisation des combustibles (pins/landes sableux vs feuillus) pour l'indice territorialisé IDOT-77. *Règle anti-biais :* ne jamais sommer la surface boisée par ligne d'incendie. |

### 1.3 Les 5 limites et angles morts documentés

Une démarche Data rigoureuse impose d'exposer les biais de collecte avant toute modélisation :

1. **Feux agricoles et de chaumes absents de BDIFF (`Type de feu = F` uniquement) :** Les feux de récoltes et de chaumes de la Brie ne sont comptabilisés dans la BDIFF que lorsqu'ils atteignent une parcelle forestière. Ils constituent pourtant une charge estivale majeure pour le SDIS 77 (simultanéité avec Fontainebleau).
2. **`52,49 %` de causes non renseignées (`116 / 221`) :** Sur les `105` feux à cause renseignée, on recense `Involontaire (particulier)` = **`60`** (`27,15 %`), `Involontaire (travaux)` = **`20`** (`9,05 %`), `Accidentelle` = **`13`** (`5,88 %`) et `Malveillance` = **`12`** (`5,43 %`). Toute analyse causale doit donc s'accompagner d'un indicateur de complétude.
3. **`0 %` de `Type de peuplement` renseigné (`221 / 221` vides) et ruptures de formulaire :** La transition entre ancien et nouveau formulaire BDIFF laisse `97,74 %` de valeurs manquantes sur `Précision de la donnée`, `78,28 %` (`173/221` vides) sur les compteurs `Nombre de décès` et `Nombre de bâtiments totalement/partiellement détruits`, et `62,44 %` (`138/221` vides) sur l'indicateur booléen `Décès ou bâtiments touchés` ainsi que sur `Surfaces agricoles`. La nature du combustible doit donc être reconstruite via IGN BD Forêt v2.
4. **Fenêtre Météo des Forêts restreinte à juin–septembre :** Publiée sur `120` jours en 2024 et 2025 (`03/06–30/09`) et `131` jours en 2026 (`28/05–05/10`), l'alerte nationale laisse un **angle mort complet d'octobre à mai**, précisément au moment du pic printanier d'avril.
5. **Délai de saisie BDIFF 2026 & absence d'accès 1st-Party CODIS / Nexsis :** L'export officiel BDIFF s'arrête au `5 novembre 2025` (la saison 2026, incluant le mégafeu de juillet, est en cours de consolidation nationale et donc traitée séparément en Étape 5). De plus, les horodatages exacts d'engagement et d'arrivée sur site (nécessaires au calcul du temps de contenir initial `TCI_10`) relèvent des données 1st-Party CODIS/Nexsis à conventionner — d'où l'adoption transparente du proxy officiel **`K09` (`< 1 ha`)** en Vague 1.

---

## Étape 2 — EDA 1 Brute

### 2.1 Bilan brut BDIFF 77 (2019–2025)

Sur la période officielle consolidée `2019–2025`, la Seine-et-Marne enregistre **`221` incendies de forêt** ayant parcouru **`52,9133 ha`** (`52,91 ha`, soit `529 133 m²`) répartis sur **`64` communes** (`12,62 %` des 507 communes).
- **Distribution fortement asymétrique :** moyenne **`0,2394 ha`** (`2 394 m²`), médiane **`0,0050 ha`** (**`50 m²`**), minimum **`1 m²`**, maximum **`5,00 ha`** (`50 000 m²`, Fontainebleau le 7 août 2020).
- **Efficacité tactique ordinaire :** **`206 / 221` feux (`93,21 %`)** sont contenus sous `1 ha`, contre **`15 / 221` (`6,79 %`)** atteignant ou dépassant `1 ha`.

| Année | Nb feux | % feux | Surface brûlée (ha) | % surface | Moyenne / feu (ha) | `K03` (ha / 1 000 ha boisés) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **2019** | 12 | 5,43 % | 3,8777 | 7,33 % | 0,3231 | 0,028 |
| **2020** | 62 | 28,05 % | 24,1118 | 45,57 % | 0,3889 | 0,172 |
| **2021** | 29 | 13,12 % | 5,7140 | 10,80 % | 0,1970 | 0,041 |
| **2022** | 35 | 15,84 % | 10,9841 | 20,76 % | 0,3138 | 0,078 |
| **2023** | 18 | 8,14 % | 4,2300 | 7,99 % | 0,2350 | **0,030** *(médiane 21–25)* |
| **2024** | 10 | 4,52 % | 0,2519 | 0,48 % | 0,0252 | 0,002 |
| **2025** | 55 | 24,89 % | 3,7438 | 7,08 % | 0,0681 | 0,027 |
| **Total 2019–2025** | **221** | **100,00 %** | **52,9133** | **100,00 %** | **0,2394** | *Méd. 21–25 : **0,030*** |

### 2.2 Volatilité extrême — Météo des Forêts 77 (2024–2026, `niveau_j1`)

L'audit des trois campagnes officielles disponibles pour le département `77` met en lumière un basculement brutal du régime climatique :

| Campagne MDF (Dep 77) | Jours publiés | Vert (`1`) | Jaune (`2`) | Orange (`3`) | Rouge (`4`) | Total Jaune + Orange |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **2024** *(03/06 – 30/09)* | 120 | **120** | 0 | 0 | 0 | **0 j** |
| **2025** *(03/06 – 30/09)* | 120 | **98** | **21** | **1** *(val. 02/07)* | 0 | **22 j** |
| **2026** *(28/05 – 05/10)* | 131 | **42** | **62** | **27** | 0 | **89 j** *(×4,05 vs 2025)* |

### 2.3 Constat de l'EDA 1 Brute

Deux phénomènes rendent tout dimensionnement statique inopérant :
1. **Volatilité interannuelle extrême :** On passe de `10` feux (`0,25 ha`) et `0` jour Jaune/Orange en 2024 à `55` feux en 2025 (`22 j` Jaune+Orange), puis à **`89` jours Jaune+Orange en 2026** (dont `27` jours Orange).
2. **Illusion de la moyenne :** Un écart de près de `50×` entre la médiane (`50 m²`) et la moyenne (`2 394 m²`) indique que la quasi-totalité des dommages provient d'une minorité d'événements qui échappent à l'attaque initiale — un risque que la rupture de juillet 2026 confirmera de façon spectaculaire.

---

## Étape 3 — Problématique SMART

### 3.1 Formulation SMART pour la Saison Feux 2027

> **Comment le SDIS 77 peut-il redéfinir son seuil de déclenchement et son pré-positionnement DFCI sur une saison étendue de mars à octobre et sur son double territoire (Massif de Fontainebleau + Reste du 77), afin de couvrir plus de 80 % des journées-feux et de contenir au moins 95 % des départs sous 1 hectare, tout en maîtrisant la charge SPV/SUAP et le budget dans une enveloppe de 150 à 250 k€ par saison dès le 1er mars 2027 ?**

| Critère | Ancrage vérifié pour la Direction du SDIS 77 |
| :--- | :--- |
| **S — Spécifique** | Double périmètre opérationnel : **Massif de Fontainebleau** (haute fréquence, sols sableux) **+ Reste du 77** (sévérité unitaire `+64,83 %`, travaux/moissons en Brie), avec veille étendue **mars–octobre**. |
| **M — Mesurable** | Porter la couverture `K06` de `20,0 %` (Jaune saison 2024–2025) / `0 %` (Orange) à **`> 80 %`** (mars–octobre), porter `K09` (`< 1 ha`) de `93,21 %` à **`≥ 95 %`** (proxy `TCI_10 ≥ 85 %`), et réduire d'au moins **`≥ -65 %`** les heures-GIFF mobilisées (`~712 à 900 GIFF-h`, soit **`-79 % à -83 %`** vs Option B `4 272 GIFF-h`, pour `K07 ≈ 38 j` équiv. 24h soit `-57,3 %` en jours calendaires équiv. 24h). |
| **A — Atteignable** | Leviers déjà matures ou co-finançables : fenêtre horaire ciblée `12h–20h`, extension du réseau optique **Pyronear** (déjà actif à Fontainebleau), indice White-Box **IDOT-77**, et conventionnement agricole 77. |
| **R — Réaliste** | Enveloppe saisonnière **`150–250 k€`** (contre `800 k€–1,07 M€` en mobilisation Jaune 24h), protégeant les effectifs SPV et la réponse SUAP lors des pics en semaine ouvrée (mardi–mercredi). |
| **T — Temporellement définie** | Validation CASDIS au **T1 2027**, mise en service opérationnelle le **1er mars 2027** (Saison Feux 2027), bilan contradictoire post-campagne en **novembre 2027**. |

### 3.2 Arbre GQM (Goal → Questions → Metrics)

```
GOAL (CASDIS / SDIS 77 — Saison 2027)
└── Maximiser l'attaque initiale (< 1 ha) sur tout le 77 (mars–octobre) sans saturer les SPV ni le budget
    ├── Q1. Le risque destructeur est-il contenu dans le temps ?        ──► K03 (Sévérité ha / 1 000 ha boisés)
    ├── Q2. Le seuil de déclenchement capture-t-il les vrais départs ? ──► K06 (Couverture incluant hors-saison)
    ├── Q3. La charge SPV/SUAP reste-t-elle soutenable en été sec ?    ──► K07 (Charge fenêtre 12h–20h en j équiv. 24h)
    ├── Q4. Les feux sont-ils stoppés avant l'échappement (> 1 ha) ?   ──► K09 (% < 1 ha, proxy officiel TCI_10)
    └── Q5. Les moyens reflètent-ils la dualité Fontainebleau / Brie ? ──► Concentration (FB vs Reste 77)
```

### 3.3 Arbitrage des trois options opérationnelles (A / B / C)

| Dimension d'arbitrage | Option A — Statu quo *(Orange 24h)* | Option B — Uniforme *(Jaune 24h)* | **Option C — Retenue** *(12h–20h + IDOT-77 mars–oct.)* |
| :--- | :--- | :--- | :--- |
| **Couverture 2024–2025 (`K06`)** | **`0,00 %`** (`0/30` saison, `0/56` annuel) | `20,00 %` saison / `10,71 %` annuel | **Cible `> 80 %`** sur mars–octobre (via IDOT-77 + Pyronear) |
| **Couverture printanière (mars–mai)** | `0 %` (hors MDF) | `0 %` (hors MDF) | **Active dès le 1er mars** (couvre `96,83 %` feux / `99,66 %` surfaces) |
| **Charge été sec 2026 (`K07`)** | `27 j` 24h (`1 296 GIFF-h`) | **`89 j` 24h** (`4 272 GIFF-h`) — *insoutenable* | **`~38 j` équiv. 24h** (`-57,3 %` en j-équiv.) / **`~712 à 900 GIFF-h`** (**`-79 % à -83 %`** vs Option B, plancher `≥ -65 %`) |
| **Coût saisonnier été sec** | `≈ 240 – 320 k€` *(exact `243–324 k€`)* | **`≈ 800 k€ – 1,07 M€`** *(exact `801 k€–1,068 M€`)* | **`150 – 250 k€`** *(économie `550–820 k€` vs Option B)* |
| **Décision recommandée** | **Rejetée** *(aveugle en amont des crises)* | **Rejetée** *(explose budget & SPV/SUAP)* | **RETENUE** *(efficience maximale & soutenabilité RH)* |

---

## Étape 4 — EDA 2 Ciblée

L'analyse exploratoire ciblée sur les `221` feux BDIFF (2019–2025) et leur croisement exact avec les archives Météo des Forêts (2024–2025) fournit **six preuves quantitatives irréfutables** en faveur de l'Option C.

### 4.1 Profil horaire (00h–23h) : la preuve de la fenêtre `12h–20h`

| Tranche horaire | Feux | % feux | Surface (ha) | Tranche horaire | Feux | % feux | Surface (ha) |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| `00h` | 2 | 0,90 % | 0,0011 | **`12h`** | **9** | **4,07 %** | **5,2220** |
| `01h` | 1 | 0,45 % | 0,0010 | **`13h`** | **18** | **8,14 %** | **7,5941** |
| `02h` | 0 | 0,00 % | 0,0000 | **`14h`** | **24** | **10,86 %** | **8,9688** |
| `03h` | 0 | 0,00 % | 0,0000 | **`15h`** | **28** | **12,67 %** | **13,5525** |
| `04h` | 3 | 1,36 % | 0,2750 | **`16h`** | **19** | **8,60 %** | **4,4814** |
| `05h` | 0 | 0,00 % | 0,0000 | **`17h`** | **29** | **13,12 %** | **7,1616** |
| `06h` | 2 | 0,90 % | 1,3001 | **`18h`** | **9** | **4,07 %** | **0,0614** |
| `07h` | 4 | 1,81 % | 0,0620 | **`19h`** | **12** | **5,43 %** | **0,7139** |
| `08h` | 10 | 4,52 % | 2,0598 | `20h` | 6 | 2,71 % | 0,0424 |
| `09h` | 14 | 6,33 % | 0,3914 | `21h` | 5 | 2,26 % | 0,3853 |
| `10h` | 15 | 6,79 % | 0,4639 | `22h` | 3 | 1,36 % | 0,1160 |
| `11h` | 7 | 3,17 % | 0,0146 | `23h` | 1 | 0,45 % | 0,0450 |

- **Fenêtre `13h00–19h59` (7 heures) :** **`139 / 221` feux (`62,90 %`)** et **`42,5337 ha` (`80,38 %` des surfaces brûlées)**.
- **Fenêtre `12h00–19h59` (8 heures — socle Option C / `K07`) :** **`148 / 221` feux (`66,97 %`)** et **`47,7557 ha` (`90,25 %` des surfaces brûlées !)**. L'inclusion de l'heure `12h` capture notamment le plus grand incendie BDIFF de la période (`5,00 ha` à Fontainebleau, le 7 août 2020 à `12h53`).
- **Implication tactique :** Mobiliser en préventif sur **8 heures (`12h–20h`)** plutôt que `24h/24` divise par **3** le volume d'heures engagées tout en couvrant **plus de 90 % des surfaces détruites**.

### 4.2 Profil hebdomadaire : réfutation du mythe « week-end uniquement »

| Jour de la semaine | Nb feux | % feux | Surface brûlée (ha) | % surface |
| :--- | ---: | ---: | ---: | ---: |
| Lundi | 27 | 12,22 % | 10,5079 | 19,86 % |
| **Mardi** | **37** | **16,74 %** | 6,5062 | 12,30 % |
| **Mercredi** | **41** | **18,55 %** | 3,4250 | 6,47 % |
| Jeudi | 20 | 9,05 % | 6,9371 | 13,11 % |
| Vendredi | 31 | 14,03 % | 12,3557 | 23,35 % |
| Samedi | 31 | 14,03 % | 6,3558 | 12,01 % |
| Dimanche | 34 | 15,38 % | 6,8256 | 12,90 % |
| **Total** | **221** | **100,00 %** | **52,9133** | **100,00 %** |

- **Pic mardi–mercredi :** **`78 / 221` feux (`35,29 %`)** surviennent en deux jours ouvrés (mardi `37` / `16,74 %` + mercredi `41` / `18,55 %`), dépassant le week-end (`65` feux / `29,41 %`).
- **Contrainte RH majeure :** Ce pic coïncide avec les jours où la disponibilité des sapeurs-pompiers volontaires (SPV) est la plus contrainte par leurs employeurs, confirmant l'impossibilité d'une garde 24h uniforme (Option B).

### 4.3 Profil mensuel (Jan–Déc) : l'angle mort du printemps

| Mois | Nb feux | % feux | Surface (ha) | % surface | Statut campagne MDF |
| :--- | ---: | ---: | ---: | ---: | :--- |
| 01 Janvier | 2 | 0,90 % | 0,0006 | 0,00 % | Hors saison |
| 02 Février | 2 | 0,90 % | 0,1801 | 0,34 % | Hors saison |
| 03 Mars | 9 | 4,07 % | 5,9172 | 11,18 % | Hors saison *(dans Mars–Oct.)* |
| **04 Avril** | **38** | **17,19 %** | **6,3706** | **12,04 %** | **Hors saison — Pic printanier** |
| 05 Mai | 17 | 7,69 % | 3,2492 | 6,14 % | Hors saison *(dans Mars–Oct.)* |
| 06 Juin | 32 | 14,48 % | 2,4438 | 4,62 % | En saison MDF |
| 07 Juillet | 44 | 19,91 % | 11,9119 | 22,51 % | En saison MDF |
| 08 Août | 45 | 20,36 % | 14,4268 | 27,26 % | En saison MDF |
| 09 Septembre | 24 | 10,86 % | 8,4119 | 15,90 % | En saison MDF |
| 10 Octobre | 5 | 2,26 % | 0,0008 | 0,00 % | Hors saison *(dans Mars–Oct.)* |
| 11 Novembre | 2 | 0,90 % | 0,0003 | 0,00 % | Hors saison |
| 12 Décembre | 1 | 0,45 % | 0,0001 | 0,00 % | Hors saison |

- **Hors saison MDF (octobre–mai) :** **`76 / 221` feux (`34,39 %`)** et **`15,7189 ha` (`29,71 %` des surfaces)** surviennent en dehors de juin–septembre. **Avril (`38` feux, `17,19 %`, `6,3706 ha`)** est plus actif que juin (`32`) et septembre (`24`) ! De plus, **`4 / 15` feux `≥ 1 ha` (`26,67 %`)** éclatent au printemps (Recloses `3,40 ha`, Fontainebleau `3,00 ha` & `1,50 ha`, Vendrest `2,00 ha`).
- **Fenêtre étendue Mars–Octobre :** couvre **`214 / 221` feux (`96,83 %`)** et **`52,7322 ha` (`99,66 %` des surfaces)**.

### 4.4 Matrice réelle Météo des Forêts × Feux (2024–2025)

Sur les deux années de recouvrement exact entre BDIFF et Météo des Forêts (`2024–2025`), le département recense **`65` feux** (`3,9957 ha`) répartis sur **`56` jours-feux uniques** (`30` en campagne MDF, `26` hors campagne). La jointure est réalisée sur le niveau de validité du jour `J` (`niveau_j1` du bulletin publié à `J-1`) :

| Niveau MDF (validité jour `J`) | Jours-feux uniques (`n=56`) | % Année (`n=56`) | % En campagne (`n=30`) | Feux individuels (`n=65`) | % Année (`n=65`) | % En campagne (`n=36`) | Surface (`ha`) | % Surface |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Hors campagne (Oct–Mai)** | 26 | **46,43 %** | — | 29 | 44,62 % | — | 3,1115 | **77,87 %** |
| **Vert (`1`)** | 24 | 42,86 % | 80,00 % | 26 | 40,00 % | 72,22 % | 0,8318 | 20,82 % |
| **Jaune (`2`)** | **6** | **10,71 %** | **20,00 %** | **10** | **15,38 %** | **27,78 %** | **0,0524** | **1,31 %** |
| **Orange (`3`)** | **0** | **0,00 %** | **0,00 %** | **0** | **0,00 %** | **0,00 %** | **0,0000** | **0,00 %** |
| **Rouge (`4`)** | 0 | 0,00 % | 0,00 % | 0 | 0,00 % | 0,00 % | 0,0000 | 0,00 % |

**Enseignement clé :** En années ordinaires à modérées (`2024–2025`), le seuil **Orange** n'a couvert **`0,00 %`** des départs, et le seuil **Jaune** n'a couvert que **`20,00 %`** des jours-feux en saison (**`10,71 %`** sur l'année ; `27,78 %` des feux individuels en saison / `15,38 %` annuel / **`1,31 %`** des surfaces), tandis que le hors-campagne concentrait **`77,87 %`** des surfaces brûlées. La maille départementale de Météo des Forêts ne suffit donc pas, à elle seule, à piloter le déclenchement tactique du SDIS 77.

### 4.5 Dualité territoriale : Massif de Fontainebleau vs Reste du 77

| Périmètre territorial | Nb feux | % feux | Surface brûlée (ha) | % surface | Moyenne / feu (ha) | Médiane / feu | Écart moyenne vs FB |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Massif de Fontainebleau (12 communes)** *(périmètre retenu)* | **159** | **71,95 %** | **32,2105** | **60,87 %** | **0,2026** | **50 m²** | *Référence* |
| **Reste du 77 (52 autres communes touchées)** | **62** | **28,05 %** | **20,7028** | **39,13 %** | **0,3339** | **100 m²** *(2×)* | **`+64,83 %`** |
| **Total 77 (64 communes touchées)** | **221** | **100,00 %** | **52,9133** | **100,00 %** | **0,2394** | **50 m²** | — |

- **Périmètre exact des 12 communes du Massif de Fontainebleau élargi :** Fontainebleau (`107` feux / `21,4095 ha`), Nemours (`12` / `2,2532 ha`), Noisy-sur-École (`10` / `2,3928 ha`), Le Vaudoué (`7` / `1,6715 ha`), Larchant (`5` / `0,0116 ha`), Arbonne-la-Forêt (`5` / `0,7305 ha`), Montigny-sur-Loing (`4` / `0,1190 ha`), Villiers-sous-Grez (`3` / `0,2102 ha`), Recloses (`2` / `3,4010 ha`), Avon (`2` / `0,0108 ha`), Achères-la-Forêt (`1` / `0,0001 ha`), Samoreau (`1` / `0,0003 ha`).
- **Note de transparence méthodologique :** En variante stricte à **11 communes** (excluant Samoreau en bord de Seine), le Massif représente **`158 / 221` feux (`71,49 %`)** et **`32,2102 ha` (`60,87 %`)**, portant l'écart de surface moyenne du Reste du 77 à **`+61,20 %`**. Les conclusions opérationnelles sont strictement identiques.

### 4.6 Top 10 des plus grands feux BDIFF (2019–2025) & Concentration `K11`

| Rang | Date & heure | INSEE | Commune | Zone | Surface (ha) | Cause (`Nature`) |
| ---: | :--- | :--- | :--- | :--- | ---: | :--- |
| 1 | `2020-08-07 12:53` | 77186 | Fontainebleau | Massif FB | **5,0000** | Involontaire (particulier) |
| 2 | `2022-07-19 13:52` | 77066 | **Cerneux** | **Reste 77** | **4,0200** | *(Non renseignée)* |
| 3 | `2020-03-26 15:52` | 77386 | Recloses | Massif FB | **3,4000** | *(Non renseignée)* |
| 4 | `2020-08-09 15:47` | 77194 | **Forges** | **Reste 77** | **3,0000** | **Involontaire (travaux)** |
| 5 | `2025-05-16 14:11` | 77186 | Fontainebleau | Massif FB | **3,0000** | Involontaire (particulier) |
| 6 | `2020-08-15 15:52` | 77159 | **Donnemarie-Dontilly** | **Reste 77** | **2,5000** | **Involontaire (travaux)** |
| 7 | `2020-09-06 14:55` | 77175 | **Évry-Grégy-sur-Yerre** | **Reste 77** | **2,5000** | **Involontaire (travaux)** |
| 8 | `2022-07-18 17:36` | 77159 | **Donnemarie-Dontilly** | **Reste 77** | **2,2000** | **Involontaire (travaux)** |
| 9 | `2021-04-26 15:52` | 77490 | **Vendrest** | **Reste 77** | **2,0000** | *(Non renseignée)* |
| 10 | `2020-03-23 13:25` | 77186 | Fontainebleau | Massif FB | **1,5000** | *(Non renseignée)* |

- **Constat décisif :** **6 des 10 plus grands feux** BDIFF ont éclaté **hors du Massif de Fontainebleau**, et **4 d'entre eux** sont explicitement qualifiés `Involontaire (travaux)`.
- **Complément `K11` (Concentration Top 5 communes en surface) :** Les 5 communes les plus touchées en surface totalisent **`69,06 %`** des surfaces brûlées (`36,54 ha / 52,91 ha` : Fontainebleau `21,41 ha`, Donnemarie-Dontilly `4,71 ha`, Cerneux `4,02 ha`, Recloses `3,40 ha`, Forges `3,00 ha` — dont **3 sur 5 hors Fontainebleau**).

---

## Étape 5 — Étude Ouverte, Rupture 2026 & Benchmark International

### 5.1 La rupture historique des 12–13 juillet 2026 (fait vérifié hors BDIFF)

> **Précision méthodologique :** La saison 2026 est **hors BDIFF 2019–2025** (en cours de saisie nationale). Les données ci-dessous proviennent du bilan opérationnel ouvert (ONF / SDIS 77 / Conseil départemental 77) croisé avec l'archive officielle **`mdf_2026.csv.gz`**.

| Fait vérifié | Chiffre exact | Portée stratégique pour le SDIS 77 |
| :--- | :--- | :--- |
| **Événement & localisation** | **12–13 juillet 2026** — Massif de Fontainebleau (**Trois-Pignons / Faisanderie**) | Confirme la vulnérabilité extrême des landes et pins sur sols sableux/gréseux. |
| **Surface détruite** | **`1 960 ha`** (`~10 %` du massif) | **`37×`** les 7 années BDIFF 2019–2025 cumulées (`52,9133 ha`, exactement `37,04×`). Preuve irréfutable d'un risque à **queue lourde**. |
| **Séquence MDF (`mdf_2026.csv.gz`)** | **`11` jours Orange consécutifs (validité `5–15 juillet 2026`)**, dont pic paroxystique `9–15 juillet` (`89 j` Jaune+Orange sur la saison : `42V / 62J / 27O`) | Valide l'utilité de Météo des Forêts sur les paroxysmes, mais prouve qu'un été sec multiplie par `×4,05` les jours Jaune+Orange et rend l'Option B 24h financièrement intenable. |
| **Mobilisation pompiers** | **`1 000` sapeurs-pompiers** engagés | Saturation départementale et nécessité de renforts extrazonaux. |
| **Renfort agricole mobilisé** | **`104` agriculteurs** (dont **`45` en 77** indemnisés **`70 000 €`** à **`50 € HT/h`** = **`1 400` tracteur-heures**) | Démontre le rôle tactique irremplaçable des cuves mobiles et du déchaumage coupe-feu, et ancre le barème économique réel de l'Étape 7. |
| **Feu de tourbe souterrain** | Extinction définitive le **29 août 2026**, soit **`48` jours** | Révèle le coût caché de la sécheresse profonde (`DC / SIM2`) et des reprises souterraines (justifie les drones thermiques / patrouilles IR S9 sur sinistre actif et la veille optique diurne Pyronear S3 sur les panaches). |

### 5.2 Preuve terrain francilienne : Pyronear déjà opérationnel en Île-de-France

L'écosystème local offre déjà une brique technologique frugale, souveraine et prouvée sur le terrain (`https://pyronear.org`) :
- **SDIS 77 (Fontainebleau) :** Déjà partenaire de Pyronear. **Preuve terrain décisive : un départ de feu a été détecté par Pyronear en avril 2026, `20 minutes` avant le premier appel au `18`** — validant simultanément l'efficacité de la détection optique IA et la réalité du risque printanier hors-saison.
- **SDIS 91 (Essonne) :** `2` stations déployées en autonomie en `1` journée (19 juin 2026), financées par mécénat territorial (**Crédit Agricole d'Île-de-France**).
- **SDIS 78 / ONF (Rambouillet) :** Également équipé de cette solution **open-source** (licences Apache 2.0 / AGPL-3.0, **zéro coût de licence**, edge computing solaire/4G + 2 caméras PTZ 360°).
- **Effet réseau :** Étendre Pyronear sur **`6 à 10` points hauts** en 77 (Crécy, Villefermoy, Armainvilliers, lisières Est) crée une **triangulation interdépartementale 77–91–78** à coût marginal très faible.

### 5.3 Cadre réglementaire et dispositifs français

- **Loi n° 2023-580 du 10 juillet 2023 & décrets/arrêté du 29 mars 2024 (OLD) :** Renforcement des Obligations Légales de Débroussaillement (`50 m` autour des constructions / `200 m` en zone exposée), annexion aux PLU, attestation notariale lors des ventes immobilières et mesures d'évitement biodiversité (essentielles en zone Natura 2000 / UNESCO à Fontainebleau).
- **FR-Alert (Cell Broadcast 4G/5G + LB-SMS) :** Alerte population géolocalisée sans application, réservée aux crises graves (Palier N3 / ORSEC) avec messages pré-rédigés.
- **Consignes agricoles Préfecture 77 (juin 2025) :** Recommandations de déchaumage préventif, cuves mobiles et évitement du créneau critique `17h–19h`, à transformer en convention opérationnelle active (Solution S4).

### 5.4 Benchmark international — 5 pays de référence (+ complément européen)

| Pays / Programme | Innovation clé & résultats vérifiés | Transposition directe pour le SDIS 77 |
| :--- | :--- | :--- |
| **1. Allemagne — Brandebourg (*IQ FireWatch* + FEADER M8.3)** | **Jumeau biophysique de Fontainebleau** (`1,1 M ha` de pins sur sols sableux ; `501 feux / 1 411 ha` en 2022). **`> 105` capteurs optiques** (`700 km²` scannés en `6 min`, portée `20 km`, précision `100 m` par triangulation *Kreuzpeilung*, `15 min` moyenne détection→extinction). Filtrage IA réduisant les alertes opérateurs de `4 000–5 000` à `200–400/j` (**`> 90 %` de baisse**). **FEADER M8.3 :** `4,2 M€` (capteurs + `200` points d'eau sur bail 12 ans). *Limite empirique :* satellites *OroraTech* trop lents (heures, seuil `1–4 ha`). | Valide empiriquement **S3** (triangulation Pyronear 77–91–78) et **S5** (baux points d'eau DECI cofinancés FEADER M8.3 jusqu'à 80 %). |
| **2. Australie — *AFDRS* (2022–2026)** | Remplacement d'un indice unique vieux de 60 ans par un **Fire Behaviour Index (FBI)** calculé sur **`8` types de combustibles distincts** et l'humidité fine. | Réponse scientifique directe au paradoxe du seuil 77 (**S1 IDOT-77**) : distinguer pins/landes sableux (Fontainebleau), feuillus (Crécy/Villefermoy) et chaumes (Brie). |
| **3. Portugal — *AGIF / SGIFR* & *Aldeia Segura*** | Post-2017 (`1,5 Md€` de pertes), rééquilibrage budgétaire à **`58 %` prévention / `42 %` lutte** (`647 M€/an` pour `701 M€/an` de bénéfices estimés), gouvernance **RACI** sur 6 étapes, protection WUI *Aldeia Segura* et campagnes *Portugal Chama*. | Modèle de gouvernance départementale (**S10** RACI SDIS/ONF/Préfecture/Maires/Agriculteurs), protection WUI (**S6**) et dissuasion grand public (**S7**). |
| **4. Californie (USA) — *ALERTCalifornia* & *Pano AI*** | **`> 1 300` caméras PTZ IA** (nov. 2026), `~3 600` feux suivis en 2025 (**`> 50 %` détectés avant le 911**), cofinancement État + énergéticiens + mécénat. *Vigilance :* coût *Pano AI* `~50 000 $/an/station` ; et l'incendie de **Palisades (janv. 2025)** a prouvé que la détection IA seule échoue sans débroussaillement (OLD) ni attaque `< 10 min`. | Privilégier **Pyronear open-source** (zéro licence) face aux SaaS onéreux, et toujours coupler détection (**S3**) + combustible/OLD (**S6**) + attaque `< 10 min` (**S5**). |
| **5. Canada (Québec) — *SOPFEU* & *CFFDRS*** | Décomposition de l'IFM entre **FFMC** (inflammabilité fine de surface) et **DMC/DC** (sécheresse profonde des sols/tourbes) + zonage différencié. | Calibrer **S1 IDOT-77** sur **FFMC + vent** (feux éclairs landes/chaumes) et **DC / SIM2** (risque feu de tourbe type juillet–août 2026). |
| **Complément Europe** | *GRAF / EFIRECOM* (Espagne, communication segmentée) · *Dryad Silvanet* (capteurs gaz sous-canopée) · *NASA FIRMS / Copernicus EFFIS* (contre-audit thermique satellitaire gratuit). | Segmentation communication (**S7**), IoT chirurgical SEVESO/UNESCO (**S9**) et contre-audit anti-Goodhart gratuit (**S8**). |

---

## Étape 6 — Les 5 KPIs RACER Verrouillés

### 6.1 Tableau maître des 5 KPIs RACER (Saison Feux 2027)

| # | KPI | Formule exacte & calcul vérifié | Baseline vérifiée | Cible Saison 2027 | Source & périodicité |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **`K03`** — Sévérité normalisée *(ha / 1 000 ha boisés)* | `1 000 × Surface_brûlée_ha / 140 000 ha` (`÷ 140`). Surfaces 2021–2025 triées : `[0,2519 ; 3,7438 ; 4,2300 ; 5,7140 ; 10,9841]` → Médiane = `4,2300 ha` (`4,23 / 140 = 0,03021` ≈ **`0,030`**). Rupture 2026 : `1 960 / 140` = **`14,000`** (**`×463,4`** vs médiane 21–25). | **`0,030`** *(méd. 21–25)* vs **`14,0`** *(2026)* | Maintenir **`< 0,05`** *(zéro événement `> 1,0`)* | BDIFF + IGN BD Forêt v2 *(annuel + suivi saison)* |
| **2** | **`K06`** — Couverture du seuil *(hors-saison inclus)* | `100 × VP / (VP + FN)` sur **mars–octobre**. Matrice réelle 2024–2025 (`n=56` jours-feux, `30` en saison) : Orange = **`0,00 %`**, Jaune = **`20,00 %`** en saison (`6/30`) / **`10,71 %`** annuel (`6/56`). Hors juin–sept. = **`34,39 %`** (`76/221`). | **`20,0 %`** Jaune saison / **`10,71 %`** annuel / **`0 %`** Orange | **`> 80 %`** sur mars–octobre *(IDOT-77 + Pyronear)* | MDF / IDOT-77 × BDIFF *(mensuel)* |
| **3** | **`K07`** — Charge opérationnelle *(fenêtre 12h–20h)* | `Jours_activés × (8 h / 24 h)` en jours équiv. 24h. Été sec 2026 (`89 j` J+O) : `89 × (8/24) = 29,67 j` + `~25 j` vigilance printemps/oct. `× (8/24) = 8,33 j` = **`38,0 j` équiv. 24h** (**`-57,3 %`** en jours calendaires équiv. 24h vs `89 j`). Avec ciblage territorial IDOT-77 (`1 GIFF` vs `2 GIFF`) : **`~712 à 900 GIFF-h`**, soit **`-79 % à -83 %`** d'heures-GIFF vs Option B (`4 272 GIFF-h`, dépassant le plancher cible **`≥ -65 %`**). | **`89 j` 24h** (`4 272 GIFF-h`, Option B) | **`~38 j` équiv. 24h** (`-57,3 %`) & **`~712–900 GIFF-h`** (**`-79 % à -83 %`**, cible `≥ -65 %`) | CODIS / RH SPV *(hebdomadaire)* |
| **4** | **`K09`** — Contenus `< 1 ha` *(Proxy officiel `TCI_10`)* | `100 × Nb(surface < 10 000 m²) / Nb_total` = `206 / 221` = **`93,21 %`** (`15` feux `≥ 1 ha`, dont `4/15` au printemps). Proxy transparent du futur **`TCI_10`** (`%` feux attaqués `< 10 min`, 1st-Party CODIS/Nexsis). | **`93,21 %`** (`206/221`) | **`≥ 95 %`** *(`TCI_10 ≥ 85 %` dès accès CODIS)* | BDIFF *(V1)* → CODIS/Nexsis *(V2)* |
| **5** | **`Concentration`** — Dualité territoriale | Part Massif de Fontainebleau (12 communes) vs Reste 77 en fréquence et en surface moyenne par feu. | **FB : `71,95 %`** feux / **`60,87 %`** ha *(11 comm. : `71,49 %`)* ; **Reste 77 : `+64,83 %`** moy. (`2×` méd.) | Réduire l'écart Reste 77 **`< +30 %`** *(Pacte Moissons & pré-pos.)* | BDIFF + INSEE COG *(trimestriel)* |

### 6.2 Audit de conformité RACER

| KPI | **R** *(Pertinent)* | **A** *(Accepté)* | **C** *(Crédible)* | **E** *(Facile)* | **R** *(Robuste)* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`K03`** | Mesure l'enjeu patrimonial réel | Standard ONF / DGSCGC | Normalisé sur `140 000 ha` IGN | Calcul direct BDIFF | Médiane immunisée aux extrêmes + suivi rupture 2026 |
| **`K06`** | Évalue directement le déclencheur | Parle au CODIS et au Préfet | Jointure exacte validité `J+1` | Automatisé en Python | Inclut le hors-saison (`34,39 %`) pour éviter l'angle mort |
| **`K07`** | Pilote la fatigue SPV & le SUAP | Critère clé du CASDIS & syndicats | Converti en heures GIFF auditables | Suivi feuille de garde | Couplé au plafond hebdomadaire mardi–mercredi |
| **`K09`** | Reflète la doctrine d'attaque initiale | Universel chez les pompiers | Seuil objectif `10 000 m²` | Déjà disponible en BDIFF | Contre-audité par NASA FIRMS / EFFIS (anti-Goodhart) |
| **`Concentration`** | Empêche le biais « tout-Fontainebleau » | Fédère les élus Brie & Gâtinais | Périmètre 12/11 communes explicite | Appariement INSEE `100 %` | Agrégé à la maille massif (anti-stigmatisation) |

### 6.3 Garde-fous éthiques et méthodologiques

1. **Anti-Goodhart (contre la sous-déclaration) :** Fixer une cible `K09 ≥ 95 %` pourrait inciter à sous-estimer les surfaces proches de `1 ha`. Parade intégrée dans l'Agent 6 : **contre-audit mensuel indépendant** par détection thermique satellitaire gratuite (**NASA FIRMS / VIIRS** et **Copernicus EFFIS**).
2. **Anti-stigmatisation territoriale :** Aucune restitution publique ne classe les communes ou les exploitants agricoles. Les tableaux de bord externes sont strictement agrégés à la **maille massif / secteur** afin d'éviter toute décote foncière, assurantielle ou touristique.
3. **Paradoxe de la prévention :** Une saison calme après investissement ne signifie pas que le dispositif était « inutile ». Chaque bilan CASDIS est systématiquement contextualisé par l'indice de sévérité météo (`SIM2` / jours Orange) et le nombre d'alertes précoces traitées avant échappement (ex. Pyronear).
4. **Conformité RGPD & 1st-Party :** Les futures données CODIS/Nexsis (`TCI_10`) seront strictement anonymisées (suppression des numéros appelants et adresses privées, agrégation horaire/sectorielle).

---

## Étape 7 — ROI Sourcé CASDIS

### 7.1 Bases réglementaires et unitaires sourcées (100 % auditables)

1. **Indemnités horaires SPV — Arrêté du 29 septembre 2026 :** de **`8,77 €/h`** (sapeur) à **`13,21 €/h`** (officier).
   - **Coût d'un GIFF** (18 personnels : 1 officier chef de groupe, 4 sous-officiers chefs d'agrès, 13 caporaux/sapeurs → moyenne pondérée `~10,50 €/h` SPV).
   - **Dispositif départemental de référence (`2 GIFF` = `36` SPV + `4 à 6` personnels soutien/CODIS sur `24h`) :**
     - Indemnités SPV seules : `36 × 24 h × 10,50 €/h = 9 072 €/j` (fourchette `7 577 €/j` à `11 413 €/j` selon grade/astreinte).
     - **Coût complet journalier auditable** (indemnités SPV + carburant/entretien CCF + soutien CODIS) : **`9 000 € à 12 000 € / jour 24h`** (soit **`4 500–6 000 € / GIFF / 24h`** ou **`187,5–250 € / GIFF-heure`**).
2. **Barème renfort agricole 77 (fait vérifié Juillet 2026) :** **`70 000 €`** versés à **`45` agriculteurs** de Seine-et-Marne au tarif **`50 € HT/h`** = **`1 400` tracteur-heures** (soit `31,1 h` en moyenne par exploitant sur Trois-Pignons).

### 7.2 Comparatif budgétaire transparent (Été sec type 2026 : `89` jours Jaune+Orange)

| Scénario | Hypothèse de déploiement vérifiable | Volume annuel | Coût estimé / saison | Impact SPV / SUAP |
| :--- | :--- | :--- | ---: | :--- |
| **Option A — Orange 24h** *(statu quo)* | `2 GIFF × 24h × 27 j` Orange (juin–sept.) | `27 j` 24h (`1 296 GIFF-h`) | `27 × [9–12 k€] = 243–324 k€` (**`≈ 240 – 320 k€`**) | Faible, mais **`0 %` couverture** en 2024–2025 & au printemps |
| **Option B — Jaune 24h uniforme** | `2 GIFF × 24h × 89 j` Jaune+Orange | `89 j` 24h (`4 272 GIFF-h`) | `89 × [9–12 k€] = 801 k€–1,068 M€` (**`≈ 800 k€ – 1,07 M€`**) | **Critique** *(sature SPV/SUAP sur pics mardi–mercredi)* |
| **Option C — Fenêtre `12h–20h` + IDOT-77** *(mars–oct.)* | **(1)** Veille calendaire `12h–20h` (`8h/24h = 1/3`) sur `89 j` été + `~25 j` printemps/oct. = **`38,0 j` équiv. 24h (`-57,3 %` vs `89 j`)** ; **(2)** Ciblage territorial IDOT-77 : **`~35 à 58 j`** filtrés (Jaune estival + vigilance printanière mars–mai/oct.) à `1 GIFF × 8h` (`280–464 GIFF-h`) + **`27 j`** Orange à `2 GIFF × 8h` (`432 GIFF-h`) + OPEX digital/Pyronear/alerte agricole (`16,5–25 k€`) | **`~712 à 900 GIFF-h`** (**`-79 % à -83 %`** d'heures-GIFF vs Option B, plancher cible **`≥ -65 %`**) | `712–900 GIFF-h × [187,5–250 €]` = `133,5–225 k€` SPV/CCF + `16,5–25 k€` OPEX = **`150 – 250 k€`** *(exact)* | **Maîtrisé** *(`-79 % à -83 %` heures-GIFF, préserve SUAP)* |

### 7.3 Calcul du ROI & Plan de co-financement CASDIS

- **Coût évité d'un seul mégafeu (type 12–13 juillet 2026 — `1 960 ha`) :** **plusieurs millions d'euros** (estimé `2 à 5+ M€` : mobilisation de `1 000` pompiers + `48` jours de noyage de tourbe + `70 000 €` agriculteurs 77 + pertes sylvicoles et reboisement ONF sur `1 960 ha` + manque à gagner touristique et écologique sur `~10 %` du massif).
- **Retour sur investissement :** Investissement récurrent Option C (**`150–250 k€/saison`**) rapporté à un seul sinistre majeur évité (`2 à 5+ M€`) → **ROI de `×10 à ×20`**, doublé d'une **économie nette immédiate de `550 à 820 k€/saison`** par rapport à l'Option B en été sec.
- **Plan de co-financement (réduction du reste à charge du Département 77) :**
  1. **FEADER — Mesure 8.3** *(prévention des dommages forestiers, réserves DECI, caméras — modèle Brandebourg)* : subvention jusqu'à **`80 %`** des dépenses d'investissement (CAPEX).
  2. **Mécénat territorial (Crédit Agricole d'Île-de-France)** : modèle déjà actif et prouvé sur le **SDIS 91** pour le financement des stations Pyronear.
  3. **Fonds Vert / État (DGSCGC)** : co-financement adaptation au changement climatique et modernisation CODIS/Nexsis.

---

## Étape 8 — Solution Choisie, Architecture, Feuille de Route 2027 & Discours Oral Complet

### 8.1 Les 10 solutions optimisées et classées (S1–S10)

Chaque solution a été scorée sur **100 points** selon 5 critères pondérés : Impact KPIs (`30`), Faisabilité 2027 (`25`), Soutenabilité Budget/RH (`20`), Adéquation Territoire 77 (`15`), Éthique/Juridique/Terrain (`10`).

| Rang | Code | Solution | Pilier | KPI (`/30`) | Fais. (`/25`) | Coût/RH (`/20`) | Terr. 77 (`/15`) | Éth. (`/10`) | **Score** | Vague |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **S2** | **Dispositif gradué 3 paliers (Option C `12h–20h`) + Simulateur BI CASDIS** | Décision & Seuil | 27 | 24 | 19 | 13 | 9 | **92** | **Vague 1 (2027)** |
| **2** | **S3** | **Maillage optique IA frugal 77–91–78 (Extension Pyronear)** | Détection précoce | 26 | 23 | 18 | 14 | 9 | **90** | **Vague 1 (2027)** |
| **3** | **S1** | **Indice composite explicable « IDOT-77 / Bio-FWI » (mars–octobre)** | Prévision & IA | 28 | 20 | 18 | 15 | 9 | **90** | **Vague 1 (2027)** |
| **4** | **S4** | **Pacte agricole « Moissons Sûres en Brie » & alerte chaumes** | Territoire agricole | 24 | 22 | 19 | 15 | 8 | **88** | **Vague 1 (2027)** |
| **5** | **S5** | **Pré-positionnement isochrone (`< 10 min`) & Plan DECI Forestier** | Tactique & Eau | 27 | 18 | 15 | 14 | 8 | **82** | **Vague 2 (2027–28)** |
| **6** | **S7** | **Dissuasion comportementale (PMV A4/A5/A6, patrouilles, FR-Alert)** | Comportement | 22 | 21 | 16 | 14 | 8 | **81** | **Vague 1–2 (2027)** |
| **7** | **S8** | **Socle Data 1st-Party anonymisé & contre-audit satellitaire (FIRMS/EFFIS)** | Qualité & Gouv. | 23 | 17 | 17 | 12 | 10 | **79** | **Vague 2 (2027–28)** |
| **8** | **S6** | **Programme « Lisières & Villages Sûrs 77 » (OLD Loi 2023 data-driven)** | Interface WUI | 23 | 15 | 15 | 14 | 9 | **76** | **Vague 2 (2027–28)** |
| **9** | **S9** | **Capteurs IoT gaz sous-canopée & drones thermiques (SEVESO/UNESCO)** | Chirurgical | 19 | 15 | 12 | 12 | 8 | **66** | **Vague 2–3 (2028)** |
| **10** | **S10** | **Gouvernance intégrée RACI (AGIF-like) + Jumeau Numérique 4D / GraphRAG** | Prospective 4D | 24 | 10 | 11 | 13 | 8 | **66** | **Vague 3 (2028–30)** |

**Le Top 4 Vague 1 (Quick Wins Saison Feux 2027) :**
1. **S2 (`92/100`) — Option C graduée `12h–20h` :** Paliers N1 (Veille), N2 (Prévention ciblée `12h–20h` sur massifs critiques) et N3 (Choc initial GIFF/CCF + arrêtés). Capture **`66,97 %` des feux et `90,25 %` des surfaces** sur `12h–19h59`, **`96,83 %` des feux / `99,66 %` des surfaces** sur mars–octobre, pour **`150–250 k€/saison`** (`~712 à 900 GIFF-h`, soit **`-79 % à -83 %`** d'heures-GIFF vs Option B, plancher `≥ -65 %`).
2. **S3 (`90/100`) — Extension Pyronear 77–91–78 :** `+6 à 10` points hauts (Crécy, Villefermoy, Armainvilliers, lisières Est), open-source sans licence, actif 365 j/an (avril inclus), cofinancé mécénat Crédit Agricole ÎdF + FEADER M8.3, piloté sous **`TFAD < 15 %`**.
3. **S1 (`90/100`) — Indice White-Box IDOT-77 / Bio-FWI (mars–octobre) :** Combine inflammabilité fine (*FFMC + vent*), sécheresse/combustible (*SIM2 8 km + Sentinel-2 NDVI/NDMI + BD Forêt sables vs feuillus*) et pression humaine (moissons, week-ends) avec **3 facteurs explicites** affichés pour chaque alerte.
4. **S4 (`88/100`) — Pacte Agricole « Moissons Sûres en Brie » :** Convention Chambre d'Agriculture 77, alerte SMS créneau `16h–20h`, bandes déchaumées, cuves mobiles (capitalisant sur les `104` agriculteurs mobilisés en juillet 2026 / barème `50 € HT/h`), neutralisant le risque de simultanéité Brie + Fontainebleau.

### 8.2 Architecture 6 Agents White-Box + World Model

Pour orchestrer S1–S10 sans boîte noire, nous proposons une architecture **6 Agents White-Box + World Model** nourrie par **6 familles de données** :
1. *Atmosphère & Météo fine* (`FFMC`, `DMC/DC`, `ISI`, vent horaire, foudre Météorage — mars à octobre).
2. *Combustible, Sol & Biomasse* (`BD Forêt v2`, sables drainants Fontainebleau vs feuillus, `SIM2 8 km`, `Sentinel-2 NDVI/NDMI`, `MNT IGN`).
3. *Territoire Dual & Activité Humaine* (moissons Brie `16h–20h`, `15 M` visiteurs Fontainebleau, axes `A4/A5/A6/LGV`, WUI `50 m/200 m`, statut OLD).
4. *Capacité Opérationnelle & Infrastructure* (CIS, isochrones `< 10 min`, points d'eau `DECI`, pistes `DFCI`, sites `SEVESO`, UNESCO/Natura 2000, disponibilité SPP/SPV/SUAP).
5. *Détection Temps Réel & Contre-Audit* (Pyronear 77–91–78, satellites `NASA FIRMS / Copernicus EFFIS`, IoT gaz ciblé, appels 18/112 anonymisés).
6. *Économie, KPIs & Garde-fous* (Arrêté SPV 29 sept. 2026 `8,77–13,21 €/h`, barème agriculteurs `50 € HT/h`, 5 KPIs RACER, RGPD, maille massif).

```mermaid
flowchart LR
    D["6 Familles de Données\n(Météo, Sol/Forêt, Activité,\nCIS/DECI, Pyronear/FIRMS, Éco)"] --> A1["Agent 1 · Sentinelle\n(Fusion 24/7, S3/S8/S9)"]
    A1 --> A2["Agent 2 · Cartographe\n(World Model Territorial, S5/S6)"]
    A2 --> A3["Agent 3 · Prédicteur White-Box\n(IDOT-77 + 3 facteurs SHAP, S1)"]
    A3 --> A4["Agent 4 · Simulateur\n(What-If & Simultanéité, S2/S4/S10)"]
    A4 --> A5["Agent 5 · Arbitre Tactique\n(Paliers N1-N3 & Coût SPV, S2/S5/S7)"]
    A5 --> HITL{"Validation Humaine\nOBLIGATOIRE (HITL)\nOfficier CODIS / Préfet"}
    HITL -->|"1 clic validé"| OPS["Déploiement 2D/3D\nGIFF · Police · Dragon 77\nAgriculteurs · Pyronear"]
    OPS --> A6["Agent 6 · Auditeur\n(FIRMS/EFFIS, TFAD, RGPD, S8)"]
    A6 -->|"Boucle fermée"| A2
```

- **Garde-fou Human-in-the-Loop (HITL) absolu :** Aucune mobilisation d'engin, aucun message PMV/SMS ni aucun arrêté préfectoral / FR-Alert n'est exécuté automatiquement. L'IA expose systématiquement **3 facteurs physiques explicites** et le **coût SPV estimé**, puis l'officier CODIS ou le Préfet valide en un clic.

### 8.3 Le Prototype Géospatial 2D/3D Monochrome + Talk-to-Data

Pour passer d'un rapport statique à un véritable **outil d'aide à la décision exploitable en CODIS et en CASDIS**, nous livrons un prototype web temps réel (`prototype/index.html`) conçu autour de quatre exigences :

- **Esthétique éditoriale noir & blanc épurée :** Plein écran `100vw × 100vh`, **`≥ 85 %` de carte dégagée** (zéro tableau de bord surchargé), palette monochrome obsidienne (`#050507`, `#FFFFFF`, gris `#A3A3A3`, filets `1px`).
- **Moteur cartographique & 3D réel :**
  - **MapLibre GL JS v4.7.1** sur vraies coordonnées **WGS84** de Seine-et-Marne (tuiles vectorielles OpenFreeMap sombres + bâtiments 3D, relief DEM 3D AWS Terrarium, repli CartoDB `dark_all` et repli GeoJSON local hors-ligne `communes_77_offline.geojson`), avec bascule instantanée **`2D | 3D`** (`pitch 0° ↔ 60°`).
  - **Three.js v0.170.0** (`CustomLayerInterface` sur `maplibregl.MercatorCoordinate`) rendant **6 types d'unités 3D procédurales reconnaissables** (aucun emoji) :
    1. **Pompiers** (équipes sapeurs-pompiers),
    2. **Camions pompiers** (CCF / GIFF),
    3. **Police / Gendarmerie** (patrouilles & bouclage axes/WUI),
    4. **Hélicoptère Dragon 77** (rotors animés + trajectoire aérienne),
    5. **Agriculteurs** (tracteurs + citernes mobiles Brie),
    6. **Tours Pyronear** (cônes de balayage optique IA 360°),
    ainsi que les panaches volumétriques 3D et l'empreinte réelle **`1 960 ha`** du mégafeu Trois-Pignons / Faisanderie (juillet 2026).
- **HUD minimal à divulgation progressive :** Haut-gauche marque + bascule `2D | 3D` ; Haut-droite ruban compact des **5 KPIs RACER** + tiroir escamotable `Données & ROI` (fermé par défaut) ; Bas-centre barre Spotlight **Talk-to-Data** combinant **voix (Web Speech API `fr-FR`/`en-US`)** et **texte NLP déterministe** + puces cliquables.
- **Les 4 commandes exactes de démonstration live en soutenance :**
  1. `« Montre le mégafeu juillet 2026 à Trois-Pignons en 3D »` → bascule 3D (`pitch 60°`), `flyTo` Trois-Pignons / Faisanderie, empreinte volumétrique `1 960 ha` (`37×` BDIFF, `11 j` Orange, `1 000` pompiers, `104` agriculteurs, `48 j` tourbe).
  2. `« Montre les feux d'avril et compare Fontainebleau au reste du 77 »` → filtre les `221` feux BDIFF réels, isole les `38` feux d'avril (`34,39 %` hors-saison) et affiche la dualité territoriale (`71,95 %` Fontainebleau vs `+64,83 %` surface moyenne Reste 77).
  3. `« Que proposes-tu pour demain en été sec ? Compare Option B et Option C »` → active l'overlay White-Box IDOT-77 (3 facteurs explicites), compare **Option C (`150–250 k€`)** vs **Option B (`800 k€–1,07 M€`)** et soumet un plan d'action HITL.
  4. `« Déploie 2 camions pompiers, la police, un hélicoptère Dragon, les agriculteurs en Brie et active Pyronear »` → validation humaine HITL (`Déployer sur la carte`) → animation 3D des 6 types d'unités depuis les CIS réels (Melun, Fontainebleau, Nemours, Provins), compteur d'unités et coût horaire SPV (`8,77–13,21 €/h`).

### 8.4 Feuille de route incrémentale en 3 niveaux (2026–2030)

Nous refusons toute surpromesse « science-fiction » : chaque niveau livre une valeur mesurable avant d'engager le suivant.

| Niveau | Horizon | Périmètre livré & critères de passage |
| :--- | :--- | :--- |
| **Niveau 1 — MVP Démontrable** | **Déc. 2026 – Printemps 2027** | Pipeline ETL déterministe (`build_data.py` sur BDIFF 2019–2025 + MDF 2024–2026 + INSEE 507 communes), Prototype géospatial 2D/3D monochrome + Talk-to-Data, Score White-Box IDOT-77 V1 (LightGBM/SHAP), Simulateur budgétaire Option A/B/C pour arbitrage CASDIS T1 2027. |
| **Niveau 2 — Pilote Opérationnel** | **Saison Feux 2027 (mars–oct.)** | Déploiement de la **Vague 1** : Option C `12h–20h` dès le 1er mars 2027, connexion flux API Météo-France / SIM2 / Sentinel-2, **extension Pyronear 77–91–78** (`+6 à 10` tours cofinancées Crédit Agricole ÎdF + FEADER M8.3), lancement du **Pacte Moissons Sûres en Brie** (SMS `16h–20h`), couplage PMV A4/A5/A6, activation du contre-audit `NASA FIRMS / EFFIS` (`TFAD < 15 %`). |
| **Niveau 3 — World Model & Jumeau 4D** | **2028 – 2030** | Knowledge Graph **Neo4j** (Massifs, DFCI, DECI, OLD, SEVESO — requêtable en GraphRAG), simulateur physique **Rothermel / Cell2Fire**, convention 1st-Party anonymisée **CODIS / Nexsis 18-112** (passage de `K09` au vrai `TCI_10`), gouvernance départementale **RACI** (modèle AGIF) et capteurs IoT gaz / drones thermiques chirurgicaux (S9). |

---

### 8.5 Discours Oral Complet Prêt à Lire — Soutenance du 11 Décembre 2026 (18 minutes)

#### Répartition des rôles (Groupe 8) & Conducteur minuté

| Créneau | Durée | Intervenant | Séquence |
| :--- | :---: | :--- | :--- |
| `00:00 – 01:30` | `1 min 30` | **Théo** | Ouverture exécutive & choc de réalité (Juillet 2026) |
| `01:30 – 03:30` | `2 min 00` | **Harald** | Étape 1 — Audit des 4 sources officielles & 5 angles morts |
| `03:30 – 05:00` | `1 min 30` | **Mike → Théo** | Étapes 2 & 3 — EDA 1 brute & Problématique SMART |
| `05:00 – 07:30` | `2 min 30` | **Linda** | Étape 4 — EDA 2 ciblée (les 4 preuves chiffrées) |
| `07:30 – 09:30` | `2 min 00` | **Théo** | Étape 5 — Rupture 2026, preuve Pyronear & Benchmark 5 pays |
| `09:30 – 12:00` | `2 min 30` | **Linda (+ Harald)** | Étapes 6 & 7 — 5 KPIs RACER, éthique & ROI sourcé CASDIS |
| `12:00 – 16:30` | `4 min 30` | **Mike** | Étape 8 — Top 4, 6 Agents White-Box & **DÉMO LIVE 2D/3D Talk-to-Data** |
| `16:30 – 18:00` | `1 min 30` | **Théo** | Feuille de route 2027–2030 & conclusion décisionnelle CASDIS |

---

#### Texte intégral verbatim (prêt à être lu à voix haute)

**[00:00 – 01:30] THÉO — Ouverture & Choc de Réalité**
*[SLIDE 1 : Titre — SDIS 77 Saison Feux 2027 — Groupe 8]*

« Bonjour à toutes et à tous, Mesdames et Messieurs du jury et de la Direction du SDIS 77. Nous sommes le Groupe 8 du Master MD5 HETIC : Harald Maforikan, Mikael Ndedi, Linda Makamta et moi-même, Théophane Kengni.

Un fait brutal a redéfini notre mission. Les 12 et 13 juillet 2026, à Trois-Pignons et La Faisanderie, un mégafeu a détruit **1 960 hectares** — près de **10 % du massif de Fontainebleau**. En quarante-huit heures, cet unique sinistre a brûlé **37 fois** plus de surface que les **sept années précédentes cumulées** dans la BDIFF (`52,91 ha`). Il a mobilisé **1 000 sapeurs-pompiers**, **104 agriculteurs** et **48 jours** de lutte jusqu'au 29 août pour éteindre le feu de tourbe.

Notre mandat pour la **Saison Feux 2027** est clair : doter le SDIS 77 d'un système de déclenchement et de pré-positionnement fondé sur les preuves, capable d'éviter le prochain mégafeu sans faire exploser ni le budget du CASDIS ni la disponibilité des volontaires.

Nous allons dérouler nos huit étapes — de l'audit brut au ROI sourcé — puis vous présenter en direct notre **prototype géospatial 2D/3D monochrome Talk-to-Data**. Je passe la parole à Harald pour l'Étape 1. »

---

**[01:30 – 03:30] HARALD — Étape 1 : Comprendre les données & 5 angles morts**
*[SLIDE 2 : Périmètre 77, Audit des 4 sources & 5 angles morts]*

« Merci Théo. Avant toute modélisation, nous avons audité le terrain et quatre sources officielles brutes.

La Seine-et-Marne, c'est **5 922,5 km²**, **507 communes**, **1,47 million d'habitants** et plus de **140 000 hectares boisés** (`24 %` du département). C'est surtout un territoire dual : au sud-ouest, les sables drainants et pins sylvestres de Fontainebleau ; au nord et à l'est, les plaines céréalières de la Brie et des massifs morcelés comme Crécy ou Villefermoy.

Nos quatre sources officielles croisées :
1. **BDIFF (2019–2025) :** **221 incendies de forêt**, `0 %` de valeurs manquantes sur les clés cœur, mais `75,11 %` de surfaces estimées contre `24,89 %` mesurées.
2. **Météo des Forêts (2024–2026) :** **371 jours** pour le 77, où nous avons corrigé une dérive de schéma interannuelle : virgule puis point-virgule en 2026, `nom_dep` renommé `dep_nom` en 2025, et codes départements paddés sur deux chiffres en 2026.
3. **INSEE COG 77 :** **507 communes**, appariées à **100 %** (`64/64`) avec la BDIFF et géolocalisées en WGS84 via `geo.api.gouv.fr`.
4. **IGN BD Forêt v2 :** socle des `140 000 hectares` boisés.

Nous assumons en toute transparence **cinq angles morts** :
- BDIFF n'enregistre que les feux de forêt : les feux de chaumes de la Brie y sont absents tant qu'ils n'atteignent pas un boisement.
- **`52,49 %` des causes** sont non renseignées (`116/221`).
- **`Type de peuplement`** est vide à **100 %** (`0 %` renseigné).
- Météo des Forêts ne couvre que juin–septembre, laissant un angle mort printanier.
- Enfin, l'export BDIFF s'arrête au 5 novembre 2025 (2026 en saisie) et l'absence d'accès 1st-Party CODIS/Nexsis nous conduit à utiliser un proxy officiel pour `TCI_10`.

Mike présente maintenant l'Étape 2. »

---

**[03:30 – 05:00] MIKE → THÉO — Étapes 2 & 3 : EDA 1 Brute & Problématique SMART**
*[SLIDE 3 : Bilan BDIFF 2019–2025, Volatilité MDF 2024–2026 & Arbitrage SMART]*

**Mike :** « Merci Harald. En EDA brute sur 2019–2025, le bilan semble rassurant : **221 feux** pour **52,91 hectares**, une médiane à **50 m²**, et **`93,21 %` des feux contenus sous 1 ha** (`206/221`). En année normale, l'attaque initiale du SDIS 77 est très efficace.

Mais la **volatilité climatique** dans Météo des Forêts est extrême : en **2024**, 120 jours Vert, zéro Jaune, zéro Orange ; en **2025**, 98 Vert, 21 Jaune, 1 Orange ; et en **2026**, **62 jours Jaune** et **27 jours Orange** — soit **89 jours**, quatre fois plus qu'en 2025. Tout dispositif rigide devient soit aveugle, soit ruineux. Théo ? »

**Théo :** « D'où notre **problématique SMART** pour le 1er mars 2027 : couvrir **Fontainebleau et le Reste du 77** de **mars à octobre**, porter la couverture des journées-feux au-delà de **80 %** et les feux `< 1 ha` à **`≥ 95 %`**, dans une enveloppe réaliste de **`150 à 250 k€`**.

L'**Option A** (Orange 24h) est aveugle hors crise ; l'**Option B** (Jaune 24h) explose à 89 jours et près d'un million d'euros. Nous retenons l'**Option C** : fenêtre **`12h–20h`** + ciblage territorial mars–octobre. Linda vous en apporte les quatre preuves. »

---

**[05:00 – 07:30] LINDA — Étape 4 : EDA 2 Ciblée — Les 4 Preuves Chiffrées**
*[SLIDE 4 : Profil horaire, Pic mardi–mercredi, Hors-saison avril, Matrice MDF 2024–2025 & Dualité 77]*

« Merci Théo. Nos données brutes apportent quatre preuves opérationnelles décisives.

**Preuve 1 — Concentration horaire et hebdomadaire.** Entre `13h00` et `19h59`, on relève déjà `62,90 %` des feux et `80,38 %` des surfaces. En ouvrant dès midi — **`12h00–19h59`**, soit 8 heures sur 24 — on capture **`66,97 %` des feux** (`148`) et **`90,25 %` des surfaces brûlées** (`47,76 ha`), dont le plus grand feu BDIFF de `5 ha` à Fontainebleau. Sur la semaine, le mythe du « week-end uniquement » tombe : le pic absolu survient le **mardi et le mercredi** (**`78` feux, `35,29 %`**), exactement quand nos SPV sont chez leurs employeurs !

**Preuve 2 — Angle mort du hors-saison.** **`34,39 %` des feux** (`76/221`) et **`29,71 %` des surfaces** surviennent hors juin–septembre. **Avril** compte à lui seul **38 feux** (`17,19 %`), devant juin et septembre. Étendre la veille à **mars–octobre** porte la couverture théorique à **`96,83 %` des feux et `99,66 %` des surfaces**.

**Preuve 3 — Matrice réelle Météo des Forêts 2024–2025.** Sur les `56` jours-feux uniques (`30` en campagne, `26` hors campagne), le niveau **Orange** couvre **`0,00 %`** des jours-feux, et le **Jaune** seulement **`20,00 %`** en saison — **`10,71 %`** sur l'année (`1,31 %` des surfaces), tandis que le hors-campagne pèse **`77,87 %`** des surfaces.

**Preuve 4 — Dualité territoriale.** Le Massif de Fontainebleau (12 communes) concentre **`71,95 %` des feux** (`159/221`, `71,49 %` sur 11 communes) et **`60,87 %` des surfaces**. Mais le **Reste du 77** pèse **`39,13 %` des surfaces** avec une surface moyenne supérieure de **`+64,83 %`** (`0,3339 ha` vs `0,2026 ha`), une médiane doublée (`100 m²` vs `50 m²`), et **6 des 10 plus grands feux** BDIFF — dont 4 liés aux travaux.

Il faut donc cibler `12h–20h`, élargir à mars–octobre et différencier les deux territoires. Théo reprend pour l'Étape 5. »

---

**[07:30 – 09:30] THÉO — Étape 5 : Rupture 2026, Pyronear & Benchmark 5 Pays**
*[SLIDE 5 : Mégafeu Juillet 2026, Preuve Pyronear ÎdF & Benchmark 5 pays]*

« Merci Linda. L'Étape 5 ancre nos choix dans la réalité 2026 et le benchmark mondial.

Sur la rupture de juillet 2026 à Trois-Pignons, `mdf_2026` confirme **11 jours Orange consécutifs du 5 au 15 juillet** (paroxysme `9–15`). Les **1 960 hectares** brûlés ont mobilisé 1 000 pompiers et 104 agriculteurs — dont 45 en 77 indemnisés **70 000 €** à **50 € HT/h** (`1 400` tracteur-heures).

Sur le terrain francilien, nous disposons d'une preuve immédiate : le SDIS 77 utilise déjà la solution open-source **Pyronear** à Fontainebleau, qui a détecté un départ de feu en **avril 2026** — hors-saison — **20 minutes avant le premier appel au 18**. Le SDIS 91 a déployé deux stations en un jour grâce au mécénat du Crédit Agricole Île-de-France, et le SDIS 78 est aussi équipé : un maillage 77–91–78 sans licence est immédiatement accessible.

Notre **benchmark sur cinq pays** verrouille la stratégie :
- **Brandebourg (Allemagne)** — jumeau sableux de Fontainebleau — valide la triangulation optique et le cofinancement européen **FEADER M8.3** (`4,2 M€`), tout en montrant que les satellites commerciaux restent trop lents (`1–4 ha`).
- **Australie (AFDRS)** inspire notre indice par combustible (sables/pins vs feuillus vs chaumes).
- **Portugal (AGIF)** démontre la rentabilité de `58 %` prévention et d'une gouvernance RACI.
- **Californie (ALERTCalifornia)** prouve `> 50 %` de détections avant le 911, mais **Palisades (janv. 2025)** rappelle que la détection échoue sans débroussaillement (Loi OLD) ni attaque `< 10 min`.
- **Canada (SOPFEU)** dissocie inflammabilité de surface (`FFMC`) et sécheresse profonde (`DC`) pour anticiper les feux de tourbe.

Linda et Harald enchaînent sur les KPIs et le ROI. »

---

**[09:30 – 12:00] LINDA (+ HARALD) — Étapes 6 & 7 : 5 KPIs RACER & ROI Sourcé CASDIS**
*[SLIDE 6 : Les 5 KPIs RACER, Garde-fous éthiques & Comparatif ROI Option A / B / C]*

**Linda :** « Nous verrouillons **5 KPIs audités RACER** pour 2027 :
1. **`K03` — Sévérité normalisée (ha / 1 000 ha boisés) :** médiane 2021–2025 à **`0,030`** contre **`14,0`** en 2026 (facteur `463`), justifiant de suivre médiane et rupture séparément.
2. **`K06` — Couverture hors-saison inclus :** de `20,0 %` en saison (`10,71 %` annuel) vers **`> 80 %`** sur mars–octobre.
3. **`K07` — Charge `12h–20h` :** de `89` jours 24h en été sec à **`38` jours équivalent 24h** (`-57,3 %` de veille calendaire) et **`712 à 900` heures-GIFF** grâce au ciblage IDOT-77 — soit **`-79 % à -83 %`** d'heures-GIFF vs Option B (bien au-delà du plancher `-65 %`).
4. **`K09` — Feux contenus `< 1 ha` :** **`93,21 %`**, cible **`≥ 95 %`**, proxy officiel du futur `TCI_10` CODIS/Nexsis.
5. **`Concentration` :** ramener l'écart de surface moyenne du Reste du 77 (`+64,83 %`) sous **`+30 %`**. »

**Harald *(20 secondes)* :** « Nos garde-fous éthiques verrouillent ces KPIs : **contre-audit mensuel gratuit NASA FIRMS / Copernicus EFFIS** contre la Loi de Goodhart, agrégation publique à la **maille massif** anti-stigmatisation, et contextualisation météo contre le paradoxe de la prévention. »

**Linda :** « Côté budget CASDIS (Étape 7), l'**Arrêté SPV du 29 septembre 2026** (`8,77` à `13,21 €/h`) fixe le coût complet de 2 GIFF sur 24h à **`9 000–12 000 €/j`** (`187,5–250 €/GIFF-h`). Sur un été sec type 2026 (`89 j`) :
- **Option A (Orange 24h) :** `243–324 k€` (**`≈ 240–320 k€`**), mais `0 %` de couverture en années normales et au printemps.
- **Option B (Jaune 24h) :** `801 k€–1,068 M€` (**`≈ 800 k€–1,07 M€`**) — insoutenable.
- **Option C (`12h–20h` + IDOT-77 mars–oct.) :** `712–900 GIFF-h` (`133,5–225 k€` SPV/CCF) + `16,5–25 k€` d'OPEX digital/agricole = **`150–250 k€/saison`** exact, soit **550 à 820 k€ d'économie** vs Option B.

Face aux plusieurs millions d'euros d'un seul mégafeu de `1 960 ha`, le **ROI atteint `×10 à ×20`**, avec un reste à charge réduit par **FEADER M8.3** (`80 %` CAPEX), le **mécénat Crédit Agricole ÎdF** et le **Fonds Vert**. Place à Mike pour la démo live ! »

---

**[12:00 – 16:30] MIKE — Étape 8 : Top 4 Solutions, 6 Agents White-Box & DÉMO LIVE 2D/3D Talk-to-Data**
*[SLIDE 7 : Top 4 Vague 1 & Architecture 6 Agents White-Box HITL → BASCULE ÉCRAN SUR `prototype/index.html`]*

« Merci Linda. Pour exécuter l'Option C dès 2027, nous avons scoré dix solutions de S1 à S10 et isolé un **Top 4 Vague 1** immédiatement actionnable : **S2** l'Option C graduée (`92/100`), **S3** l'extension Pyronear 77–91–78 (`90/100`), **S1** l'indice White-Box IDOT-77 mars–octobre (`90/100`), et **S4** le Pacte Agricole *Moissons Sûres en Brie* (`88/100`).

Ces briques sont orchestrées par une architecture **6 Agents White-Box + World Model** — Sentinelle, Cartographe, Prédicteur White-Box, Simulateur, Arbitre Tactique et Auditeur — avec une règle absolue : **100 % Human-in-the-Loop**. L'IA n'engage jamais un seul camion seule : elle justifie sa recommandation par **trois facteurs physiques explicites** et son coût SPV, puis l'officier CODIS valide en un clic.

Mais plutôt que de rester sur des schémas, passons en direct sur notre **prototype géospatial 2D/3D monochrome + Talk-to-Data**.

*[DÉMO LIVE — Vue initiale plein écran de la Seine-et-Marne sur MapLibre GL JS en noir & blanc épuré]*
Regardez l'interface : nous avons voulu une ergonomie radicalement épurée, en noir et blanc éditorial, avec plus de **85 % de la carte dégagée** — zéro tableau de bord touffu. En haut à gauche, la bascule `2D | 3D`. En haut à droite, le ruban compact de nos 5 KPIs RACER et le tiroir escamotable *Données & ROI*. En bas au centre, la barre **Talk-to-Data**, utilisable à la voix ou au clavier.

*[DÉMO LIVE TALK-TO-DATA — Prompt 1 : Taper ou dicter au micro : « Montre le mégafeu juillet 2026 à Trois-Pignons en 3D »]*
Première commande : je demande le mégafeu de juillet 2026 à Trois-Pignons en 3D. La carte bascule automatiquement en relief 3D à 60 degrés, vole directement sur les coordonnées réelles de Trois-Pignons et de La Faisanderie, et matérialise l'empreinte volumétrique des **1 960 hectares**, accompagnée de la fiche vérifiée : 11 jours Orange consécutifs du 5 au 15 juillet, 1 000 pompiers, 104 agriculteurs, 48 jours de feu de tourbe.

*[DÉMO LIVE TALK-TO-DATA — Prompt 2 : Taper : « Montre les feux d'avril et compare Fontainebleau au reste du 77 »]*
Deuxième commande : j'interroge nos données BDIFF réelles sur avril et la dualité territoriale. La carte filtre instantanément les 221 incendies géolocalisés sur les 64 communes INSEE, met en lumière les **38 feux d'avril** — notre pic hors-saison — et affiche le contraste chiffré entre Fontainebleau (`71,95 %` des feux) et le Reste du 77 (`+64,83 %` de surface moyenne par feu).

*[DÉMO LIVE TALK-TO-DATA — Prompt 3 : Taper : « Que proposes-tu pour demain en été sec ? Compare Option B et Option C »]*
Troisième commande : je sollicite l'Arbitre Tactique pour un lendemain d'été sec. L'overlay **IDOT-77** s'affiche sur les massifs, et la carte de réponse White-Box détaille les **trois facteurs explicites** (sables drainants + vent + sécheresse SIM2), compare en direct l'**Option C (`150–250 k€`)** à l'**Option B (`800 k€–1,07 M€`)**, et propose un plan d'action soumis à validation humaine.

*[DÉMO LIVE TALK-TO-DATA — Prompt 4 : Taper : « Déploie 2 camions pompiers, la police, un hélicoptère Dragon, les agriculteurs en Brie et active Pyronear » → Cliquer sur le bouton HITL « Déployer sur la carte »]*
Quatrième commande : je demande un déploiement interservices complet, puis j'appuie — en tant qu'officier CODIS — sur le bouton de validation humaine **« Déployer sur la carte »**. Vous voyez immédiatement apparaître et s'animer en **vraie 3D Three.js** nos six types d'unités depuis leurs bases réelles : les **camions CCF/GIFF** et **équipes pompiers** depuis Fontainebleau et Melun, la **Police/Gendarmerie** en bouclage d'axes, l'**hélicoptère Dragon 77** rotors en rotation, les **tracteurs-citernes agricoles** sur la Brie, et les **cônes de balayage optique 360° des tours Pyronear**, tandis que le compteur d'unités et le coût horaire SPV s'actualisent en temps réel.

C'est un outil immédiatement exploitable, sans dépendance lourde, et prêt pour le pilotage opérationnel. Je rends la parole à Théo pour la feuille de route et la conclusion. »

---

**[16:30 – 18:00] THÉO — Feuille de Route 2027–2030 & Conclusion Décisionnelle**
*[SLIDE 8 : Feuille de route 3 niveaux & Décision CASDIS T1 2027]*

« Merci Mike. Pour conclure, voici une **feuille de route pragmatique en trois niveaux** :
- **Niveau 1 — Aujourd'hui (déc. 2026 / printemps 2027) :** pipeline vérifié, simulateur Option A/B/C et prototype 2D/3D Talk-to-Data déjà livrés.
- **Niveau 2 — Saison Feux 2027 (dès le 1er mars) :** pilote opérationnel sur le Top 4 Vague 1 — Option C `12h–20h`, extension Pyronear 77–91–78 cofinancée mécénat et FEADER, indice IDOT-77 et Pacte Moissons Sûres en Brie — sous contre-audit NASA FIRMS / EFFIS.
- **Niveau 3 — 2028–2030 :** convention anonymisée CODIS/Nexsis (`TCI_10`), graphe Neo4j, propagation Rothermel et gouvernance RACI.

Monsieur le Directeur, Mesdames et Messieurs du jury : le statu quo coûte des millions d'euros et 10 % d'un massif unique ; l'Option B à un million d'euros n'est pas soutenable. Notre **Option C à `150–250 k€` par saison** offre une réponse mesurée, explicable et au **ROI de `×10 à ×20`**. Nous sollicitons votre feu vert au CASDIS du T1 2027 pour engager la Vague 1 dès le 1er mars.

Merci pour votre attention — nous sommes à votre disposition pour vos questions. »

---

### 8.6 Fiche Q&A de Défense — Les 8 Questions Pièges du Jury

#### Question 1 — « Comment expliquez-vous l'écart gigantesque entre `52,91 ha` sur 7 ans dans BDIFF et `1 960 ha` en 48 heures en juillet 2026 ? Vos données BDIFF ne sont-elles pas obsolètes ? »
**Réponse :** Non, BDIFF 2019–2025 est la base nationale officielle exhaustive la plus récente (la saison 2026 est en cours de consolidation). Cet écart de **`×37`** est précisément le cœur de notre diagnostic : la distribution des feux de forêt suit une loi à **queue lourde** (*fat tail*). BDIFF révèle la structure quotidienne des éclosions (quand : `12h–20h` et avril ; où : `71,95 %` Fontainebleau vs `+64,83 %` surface moyenne Reste 77), tandis que juillet 2026 prouve qu'un seul échappement en sécheresse profonde efface sept ans de bilans ordinaires — d'où notre choix de piloter `K03` en **médiane (`0,030`) vs rupture (`14,0`)** plutôt qu'en moyenne trompeuse.

#### Question 2 — « Votre matrice 2024–2025 montre `0 %` de couverture pour le niveau Orange. Cela veut-il dire que la Météo des Forêts est inutile ? »
**Réponse :** Absolument pas. Météo des Forêts reste indispensable pour l'alerte grand public et les épisodes paroxystiques : les **11 jours Orange consécutifs du 5 au 15 juillet 2026** vérifiés dans `mdf_2026.csv.gz` ont parfaitement encadré le mégafeu de Trois-Pignons. En revanche, elle est **insuffisante comme unique déclencheur tactique** en 77 pour deux raisons factuelles : sa maille départementale lisse la vulnérabilité des sables de Fontainebleau en années normales (`0 %` Orange, `20,0 %` Jaune en saison sur 2024–2025), et elle n'est pas diffusée d'octobre à mai (`34,39 %` des feux, `38` en avril). C'est ce vide précis que comble **IDOT-77 (S1)**.

#### Question 3 — « Avec l'Option C ciblée sur `12h–20h`, ne laissez-vous pas le département sans défense la nuit ou face à un feu de tourbe comme en juillet–août 2026 ? »
**Réponse :** Jamais. L'Option C ne réduit en rien la garde opérationnelle standard 24/7 des CIS (Palier N1) : elle concentre le **pré-positionnement préventif renforcé (GIFF/CCF)** sur la tranche `12h–19h59` qui regroupe **`66,97 %` des éclosions et `90,25 %` des surfaces brûlées**, réduisant de **`-79 % à -83 %`** les heures-GIFF mobilisées (plancher cible `≥ -65 %`). Sur la détection, chaque capteur assure son rôle physique exact : **Pyronear (S3)** utilise des caméras optiques en spectre visible pour la détection **diurne** (`aube → crépuscule`, 365 j/an, bien au-delà de la fenêtre `12h–20h`) des panaches de fumée ; la veille **nocturne** repose sur la permanence CIS 24/7 (Palier N1), les appels `18/112` et les passes satellitaires thermiques **NASA FIRMS / VIIRS** ; enfin, le suivi des **feux couvants de tourbe** post-incendie (`48` jours en juillet–août 2026) relève spécifiquement des **drones thermiques et patrouilles infrarouges (S9)**, et non des caméras optiques diurnes.

#### Question 4 — « `52,49 %` des causes BDIFF sont non renseignées (`116/221`), `75,11 %` des surfaces sont estimées (`166/221`) et les feux agricoles sont absents : vos recommandations (Option C, IDOT-77, Pacte Moissons S4) ne sont-elles pas biaisées ? »
**Réponse :** Non, pour deux raisons méthodologiques strictes. D'abord, le **cœur décisionnel de notre architecture** (Option C `12h–20h`, extension mars–octobre, ciblage territorial Fontainebleau vs Reste 77) repose à **100 % sur des variables BDIFF complètes (`0 %` de valeurs manquantes)** : date, heure d'alerte, commune INSEE et surface parcourue — et le biais potentiel des surfaces estimées (`75,11 %`, concentrées sur les petits départs `< 1 ha`) est verrouillé par le contre-audit thermique indépendant **NASA FIRMS / Copernicus EFFIS (S8)**. Ensuite, pour le levier agricole/travaux (**S4**), nous ne nous appuyons jamais sur les seules causes renseignées : nous triangulons trois preuves convergentes — (1) **6 des 10 plus grands feux BDIFF** hors Fontainebleau (dont **4** codés `Involontaire (travaux)`), (2) le fait terrain vérifié de juillet 2026 (**`104` agriculteurs** mobilisés, dont `45` en 77 indemnisés `70 000 €` à `50 € HT/h`), et (3) les consignes moissons Préfecture 77 (juin 2025) — tout en déployant la standardisation post-sinistre **S8** pour résorber durablement les non-réponses.

#### Question 5 — « Votre architecture 6 Agents + World Model + Jumeau Numérique 4D n'est-elle pas surdimensionnée ("science-fiction") pour un SDIS départemental ? »
**Réponse :** C'est exactement pour éviter l'écueil « science-fiction » que notre feuille de route est strictement découpée en **3 niveaux incrémentaux**. Dès aujourd'hui (Niveau 1), nous livrons un prototype 2D/3D déterministe, léger, zéro licence lourde, alimenté par les vraies données BDIFF/MDF. En 2027 (Niveau 2), seules les quatre briques matures de la Vague 1 (Option C, Pyronear, IDOT-77, Brie) entrent en pilote. Le graphe Neo4j et la simulation physique Rothermel (Niveau 3) ne sont engagés qu'en 2028–2030, une fois le socle 1st-Party validé.

#### Question 6 — « Comment évitez-vous la Loi de Goodhart (sous-déclaration des petits feux pour gonfler `K09`) et la stigmatisation des communes forestières ? »
**Réponse :** Par une double parade architecturale portée par l'Agent 6 et la solution S8 : (1) un **contre-audit mensuel indépendant et gratuit** croisant les déclarations locales avec les anomalies thermiques satellitaires **NASA FIRMS (VIIRS)** et **Copernicus EFFIS**, rendant toute manipulation statistique immédiatement détectable ; (2) une **agrégation obligatoire à la maille massif / secteur** pour toute diffusion externe, empêchant tout classement punitif de communes ou d'exploitations agricoles.

#### Question 7 — « Pourquoi miser sur Pyronear (open-source) plutôt que des solutions commerciales clés en main comme Pano AI ou la détection satellitaire (OroraTech) ? »
**Réponse :** Le benchmark international tranche sur trois faits objectifs : (1) **Pano AI** coûte environ `50 000 $/an/station`, ce qui est disproportionné pour un CASDIS ; (2) le retour d'expérience du **Brandebourg** montre que les satellites type **OroraTech** réagissent en heures avec un seuil de détection de `1 à 4 ha` — trop tard pour tenir l'objectif `< 1 ha` ; (3) **Pyronear** est déjà prouvé chez nous en 77 (**détection 20 minutes avant le 18 en avril 2026**), déployé chez nos voisins 91 et 78, sans aucun coût de licence, et cofinançable via le mécénat Crédit Agricole ÎdF et FEADER M8.3.

#### Question 8 — « Quelle est la valeur juridique d'une recommandation IA pour un arrêté préfectoral, et comment contournez-vous l'absence d'accès aux données CODIS/Nexsis (`TCI_10`) ? »
**Réponse :** Sur le plan juridique, notre système est **100 % White-Box** (3 facteurs physiques vérifiables : SIM2, vent, FFMC) et **100 % Human-in-the-Loop** : l'IA ne décide rien, elle instruit le dossier décisionnel et seul l'officier CODIS ou le Préfet engage les moyens ou signe l'arrêté, en pleine conformité administrative. Quant à `TCI_10`, en attendant la signature de la convention RGPD anonymisée CODIS/Nexsis (S8, Vague 2), nous utilisons **`K09` (`93,21 % < 1 ha`)** comme proxy officiel transparent, ce qui permet de lancer la Vague 1 dès le 1er mars 2027 sans aucun blocage technique ou juridique.
