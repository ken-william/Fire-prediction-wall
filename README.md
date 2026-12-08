# Feux de Forêt — Seine-et-Marne (Saison Feux 2027)

> **Projet de Modélisation et Pipeline de Données — Stratégie Business Data-Driven**  
> **Master MD5 (2026 / 2027) — Hétic**  
> **Commanditaire** : Direction du SDIS 77 (Service Départemental d'Incendie et de Secours de Seine-et-Marne)  
> **Région étudiée** : Île-de-France (Focus départemental : Seine-et-Marne - 77)  
> **Date cible de rendu** : 11 décembre 2026  

---

## Présentation du Projet

À la suite des saisons feux intenses et des épisodes de sécheresse estivale récents en Île-de-France, la Direction du **SDIS 77** prépare la saison estivale 2027 en sollicitant une analyse data-driven approfondie pour répondre à deux arbitrages stratégiques majeurs :

1. **Optimisation spatiale des moyens** : *Où concentrer les moyens humains et financiers pour lutter au mieux contre les départs de feux ?* (massif forestier de Fontainebleau, forêts de Crécy et de Villefermoy, zones agricoles céréalières de la Brie exposées aux feux de chaumes, interfaces habitat-forêt périurbaines franciliennes).
2. **Calibrage du seuil de déclenchement** : *À partir de quel niveau de la Météo des forêts déclencher le dispositif renforcé (patrouilles préventives, guet, pré-positionnement) ?*
   - Résoudre le paradoxe du seuil actuel : remédier aux **faux positifs** coûteux (sur-mobilisation sans départ de feu) et aux **faux négatifs** dangereux (feux réels déclenchés par indice bas).
   - Comparer le comportement de l'indice en Seine-et-Marne avec les départements voisins d'Île-de-France (Essonne, Yvelines, Val-d'Oise, etc.) et le reste du territoire national.

---

## Gouvernance & Répartition des Rôles (Groupe 8)

Conformément à la gouvernance d'équipe validée par l'encadrement pédagogique, les responsabilités sont attribuées selon les domaines d'expertise :

| Responsable | Rôle Officiel | Missions Clés | Livrables Engagés |
| :--- | :--- | :--- | :--- |
| **Théo**<br>*(Théophane KENGNI)*<br>`t_kengni@hetic.eu` | **Chef de projet** | Pilote le projet et veille au respect des échéances. Crée et organise le dépôt GitHub, attribue les tickets, gère les branches et PRs, organise les checkpoints et tient le journal des décisions. Coordonne la préparation de la restitution devant la direction du SDIS 77. | `README.md`, tableau des rôles, backlog GitHub, planning, journal des décisions (`docs/decisions/`), consolidation de la présentation finale. |
| **Linda**<br>*(Linda MAKAMTA)*<br>`l_makamtanjossu@hetic.eu` | **Responsable Data Analytics, KPIs & BI** | Définit les questions auxquelles les données doivent répondre et construit l'arbre de KPIs. Analyse les incendies par année, commune et niveau de danger météo, puis réalise les analyses comparatives Seine-et-Marne / Île-de-France / France. Conçoit le dashboard Power BI et traduit les résultats en recommandations opérationnelles. | Catalogue de KPIs, fiches indicateurs, calculs analytiques, maquettes puis rapport Power BI (`.pbix`), synthèse des recommandations. |
| **Mike**<br>*(Mikael NDEDI)* | **Responsable Data Engineering & Modélisation** | Développe le pipeline reproductible qui alimente les analyses. Charge et harmonise les données, construit les règles de jointure, modélise les tables de faits et dimensions, et produit un diagramme du modèle cible. Documente les transformations réalisées pour chaque champ. | Scripts Python/SQL, pipeline ETL médaillon, schéma UML ou équivalent, tables consolidées Parquet, dictionnaire technique et tableau de data lineage. |
| **Harald**<br>*(Harald MAFORIKAN)*<br>`h_maforikan@hetic.eu` | **Responsable Data Sources, Qualité & Conformité** | Identifie et documente les jeux de données nécessaires, établit la matrice questions × sources et vérifie la fiabilité des données. Définit les contrôles de qualité, examine les problèmes d'alignement entre sources et documente le choix des données lorsqu'il existe des doublons ou valeurs contradictoires. Traite les enjeux de conformité. | Fiches sources, glossaire, matrice questions × sources, rapport qualité, règles de validation, annexes des sources. |

---

## Architecture Cible du Dépôt

Le dépôt est structuré pour organiser l'ensemble des livrables de l'équipe (alimenté par les branches thématiques dédiées) :

```text
.
├── README.md                           # Présentation du projet, cadrage, chiffres clés et feuille de route
├── PROJECT.md                          # Contrat technique & fonctionnel (M1 ETL, M2 2D/3D, M3 Dossier)
├── TEST_INFRA.md                       # Infrastructure de tests unitaires et E2E (4 tiers)
├── .gitignore                          # Règles d'exclusion (caches, .agents/, secrets)
├── docs/                               # Livrables et documentation d'équipe
│   ├── dossier_soutenance_etapes_1_a_8.md  # Dossier narratif complet Étapes 1–8 + discours oral 18 min + Q&A
│   ├── analyse/                        # Rectificatif Atelier 1, EDA, cadrage SMART, KPIs RACER, ROI
│   ├── solutions/                      # Analyse 10 solutions & architecture 6 agents + World Model
│   ├── decisions/                      # Journal des décisions d'architecture et d'arbitrage CASDIS
│   └── prototype/maquettes/            # Maquettes HTML exploratoires (v0)
├── scripts/
│   └── build_data.py                   # Pipeline ETL Python 3 (stdlib) → prototype/data/
├── data/raw/                           # Archives officielles BDIFF, Météo des Forêts, INSEE COG 77
├── prototype/data/                     # Artefacts JSON/GeoJSON générés et vérifiés
└── tests/                              # Tests unitaires (8/8) et suite E2E (45 tests)
```

---

## Chiffres Clés Vérifiés (Audit Officiel BDIFF 2019–2025 & Météo des Forêts 2024–2026)

1. **`221` feux / `52,91 ha`** (BDIFF 2019–2025, `93,21 %` < 1 ha) vs **`1 960 ha` en 48h** lors du mégafeu des 12–13 juillet 2026 (Trois-Pignons / Faisanderie).
2. **`0,00 %` de couverture Orange** et **`20,00 %` Jaune** en saison (matrice réelle 2024–2025) ; **`34,39 %`** des feux surviennent hors-saison (`38` feux en avril).
3. **Fenêtre `12h–20h`** : capture **`66,97 %`** des feux et **`90,25 %`** des surfaces brûlées, tout en préservant les SPV lors du pic mardi–mercredi (`35,29 %`).
4. **Dualité territoriale** : Massif de Fontainebleau = `71,95 %` des feux, mais **Reste du 77 = `+64,83 %`** de surface moyenne par feu.
5. **Arbitrage Option C (`12h–20h` + IDOT-77)** : **`150–250 k€/saison`** (vs `800 k€–1,07 M€` Option B), soit **`-79 % à -83 %`** d'heures-GIFF mobilisées.

---

## Feuille de Route

- [x] **M1 — Pipeline ETL & Données vérifiées** (`scripts/build_data.py`, `prototype/data/`, 8/8 tests unitaires).
- [x] **M3 — Dossier narratif complet Étapes 1 à 8** (`docs/dossier_soutenance_etapes_1_a_8.md`, discours oral 18 min, Q&A).
- [ ] **M2 — Prototype Command Center 2D/3D Monochrome + Talk-to-Data** (à finaliser : carte interactive MapLibre/Three.js noir & blanc, déploiement d'unités sur vraies communes du 77).
