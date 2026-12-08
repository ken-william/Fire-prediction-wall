# Convergence Finale — Projet Fire-prediction-wall (SDIS 77)

Ce document synthétise l'état final de convergence des branches, des livrables, des pipelines et du suivi GitHub pour le projet **Fire-prediction-wall (SDIS 77 — Saison Feux 2027)**, en alignement avec le *Dossier de Soutenance (Étapes 1 à 8)*.

---

## 1. État de convergence des branches

| Branche | Dernier commit | Rôle / Contenu | État |
|---|---|---|---|
| `origin/main` | `2e377c5` | Socle pur (`README.md`, `.gitignore`) | Cible de merge de la PR #32 |
| `integration/coherence-finale-sdis77` (**PR #32**) | `41e4256` (+ présent doc) | Branche d'intégration finale : Étapes 1–8, DataViz, Modélisation, Sources/Qualité, ETL & Tests | **Prête pour merge vers `main`** (9/9 tests unitaires OK) |
| `origin/docs/etapes-1-a-8-donnees-reelles` (PR #31) | `4ba7bf3` | Dossier soutenance Étapes 1–8, données réelles BDIFF/MdF, solutions & ETL | Intégrée dans PR #32 |
| `origin/feature/synthese-etapes-1-a-8` | `4449ba8` | Rapport maître Étapes 1–8 et consolidation initiale | Intégrée / alignée |
| `origin/feature/harald-sources-qualite` (PR #30) | `22bdf68` | Fiches sources, glossaire RGPD, règles qualité et évaluation RACER | Intégrée et harmonisée dans PR #32 |
| `origin/feature/modelisation-dataviz-mercredi` (PR #29) | `c84dd89` | Modélisation UML StarUML, données cibles Parquet et cadrage Power BI | Intégrée et harmonisée dans PR #32 |
| `origin/feature/sources-feux-seine-et-marne` (PR #4) | `c1d42d1` | Inventaire des 10 sources et matrice Questions × Sources SDIS 77 | Intégrée dans PR #32 |
| `origin/feature/cadrage-questions` (PR #3) | `2f7833a` | Cadrage initial 7 axes et livrable Atelier 1 KPIs SDIS 77 | Intégrée dans PR #32 |
| `origin/feature/pipeline-modelisation` *(Linda)* | `250a35b` | Conservation de `date_heure_alerte` BDIFF dans Gold | **Conservée intacte** (protégée) |
| `origin/feature/dataviz-maquettes-powerbi` *(Linda)* | `090a7f8` | Dashboard Streamlit V3 (`scripts/app_sdis77.py` sur `422d336`, analyse WUI 46 communes 2021–2025 / 64 communes en entrée) | **Conservée intacte** (protégée) |

---

## 2. Ajustements effectués sur la PR #32

Les commits `878cd8f` et `41e4256` sur `integration/coherence-finale-sdis77` ont assuré la cohérence complète avec le *Dossier de Soutenance Étapes 1 à 8* :

- **14 fichiers distincts harmonisés** (13 fichiers dans `878cd8f` et 2 fichiers dans `41e4256`, dont `docs/qualite/regles-qualite-et-audit.md` touché dans les deux commits) : `docs/analyse/validation-interface-habitat-foret.md`, `docs/dataviz/mesures-dax-specifications.md`, `docs/dataviz/wireframes-dashboard.md`, `docs/glossaire/glossaire-feux-de-foret.md`, `docs/modelisation/annexes-sources.md`, `docs/modelisation/diagramme-uml.md`, `docs/modelisation/donnees-cibles.md`, `docs/qualite/evaluation-racer-kpis.md`, `docs/qualite/recommandations-harald.txt`, `docs/qualite/regles-qualite-et-audit.md`, `docs/sources/fiches-sources-seine-et-marne.md`, `docs/solutions/analyse_ecosysteme_10_solutions_sdis77.md`, `scripts/analyse_interface_habitat_foret_consolidee.py`, `tests/unit/test_data_pipeline.py`.
- **3 bogues DAX corrigés** dans `docs/dataviz/mesures-dax-specifications.md` pour garantir l'exactitude des calculs Power BI.
- **Script WUI généralisé** : `scripts/analyse_interface_habitat_foret_consolidee.py` ne code plus en dur `len(codes) != 46` et accepte désormais dynamiquement **N communes**.
- **Suppression des chiffres obsolètes / erronés** (`82,1 %`, `161 feux`, `147 feux`, `240 jours`, `92 jours`, `0,45 ha`) au profit des 5 chiffres clés vérifiés issus de `docs/dossier_soutenance_etapes_1_a_8.md` (BDIFF/MdF), et clôture des points `Q-07` / `Q-08` :
  1. `221 feux` / `52,9133 ha` BDIFF `2019–2025` vs `1 960 ha` (12–13 juillet 2026) ;
  2. `0,00 %` Orange / `20,00 %` Jaune en saison (`10,71 %` annuel) & `34,39 %` hors-saison (`76/221`, dont `38` en avril) ; `371 jours` MdF `2024–2026` ;
  3. `66,97 %` des feux & `90,25 %` des surfaces sur `12h00–19h59` ;
  4. Dualité territoriale : `71,95 %` des départs à Fontainebleau vs `+64,83 %` de surface/feu hors Fontainebleau (`64/507` communes, `140 000 ha` boisés / `24 %` du 77, `K09 = 93,21 %`) ;
  5. Option C (`150–250 k€/saison`, `-79 % à -83 %` GIFF-h) vs Option B (`800 k€–1,07 M€`) → ROI `×10 à ×20`.
- **Tests unitaires** : `python3 -m unittest discover -s tests/unit -v` passe à **9/9 (100 %)** sur `integration/coherence-finale-sdis77`.

---

## 3. Évaluation détaillée des pipelines et métriques de Linda (branches conservées intactes)

Conformément à la contrainte stricte de non-modification des branches de Linda, les deux branches ont été auditées en lecture seule :

1. **`origin/feature/pipeline-modelisation` (`250a35b`) — Valide en l'état**
   - La colonne `date_heure_alerte` est préservée proprement dans la couche Gold.
   - La métrique `K03` utilise `surface_foret_ha / 151 046 ha` (périmètre IGN communal) alors que le Dossier 1–8 retient `surface_brulee_ha / 140 000 ha` (périmètre forestier départemental) : les deux définitions sont **compatibles et documentées**.

2. **`origin/feature/dataviz-maquettes-powerbi` (`090a7f8`, sur base `422d336`) — Méthode valide, script et DAX corrigés sur PR #32**
   - La méthode géospatiale `dwithin` (projection `EPSG:2154`) est **valide**, et le dernier commit de Linda (`090a7f8`, *feat: dashboard Streamlit V3 prevention et intervention*) ajoute `scripts/app_sdis77.py` par-dessus `422d336` (branche conservée intacte par l'équipe).
   - **Limites identifiées sur `422d336`** :
     - `422d336` a produit les livrables CSV/MD sur **46 communes** (`2021–2025`, `docs/analyse/interface-habitat-foret-46-communes.csv`), tandis que `classement-communes-insee.csv` (issu de `36daaed`) contenait **64 communes** (`2019–2025`), provoquant une `ValueError` à cause du garde-fou codé en dur `len(codes) != 46` dans `scripts/analyse_interface_habitat_foret_consolidee.py` (alors que le périmètre consolidé de la PR #32 est bien de **64 communes / 221 feux**).
     - `docs/dataviz/mesures-dax-specifications.md` contenait **3 bogues DAX**.
   - **Verdict** : **ne pas modifier les branches de Linda**. Les correctifs (généralisation N communes du script WUI sur le périmètre consolidé de 64 communes / 221 feux + correction des 3 bogues DAX) ont été intégrés sur `integration/coherence-finale-sdis77`. Si une exécution complète sur 64 communes avec les `.gpkg` IGN externes est relancée ultérieurement, il faudra **créer une nouvelle branche à partir de `090a7f8`** (ou `422d336`) en y appliquant la généralisation portée par `integration/coherence-finale-sdis77`.

---

## 4. État du GitHub Project (Kanban), Issues et PRs

### Pull Requests
- **PR #32** (`integration/coherence-finale-sdis77` → `main`) : **Ouverte**, assignée à `ken-william`, porte la convergence finale prête pour merge.
- **PR #31** (`docs/etapes-1-a-8-donnees-reelles` → `main`), **PR #30** (`feature/harald-sources-qualite` → `main`), **PR #29** (`feature/modelisation-dataviz-mercredi` → `main`), **PR #4** (`feature/sources-feux-seine-et-marne` → `main`), **PR #3** (`feature/cadrage-questions` → `main`) : **Ouvertes**, leurs livrables ont été intégrés et harmonisés dans **PR #32** (pourront être fermées après le merge de la PR #32).

### Issues `#6` à `#23` (alignées via API REST)
- **Assignations** alignées selon `role:*` : `role:theo` → `ken-william`, `role:harald` → `harald8`, `role:linda` → `LindaMakamta`, `role:mike` → `mikmikden`.
- **Correction doublon `#8`** : suppression de `status:en-cours` et `status:en-revue` en double au profit de `status:valide`.
- **`status:valide`** (livrables intégrés et vérifiés dans PR #32) : `#6`, `#7`, `#8`, `#9`, `#10`, `#12`, `#14`, `#15`, `#18`, `#19`, `#20`, `#21`.
- **`status:en-revue`** (éléments de soutenance / consolidation finale en revue) : `#11`, `#13`, `#16`, `#17`, `#22`, `#23`.

### GitHub Projects v2 (GraphQL)
- La requête `POST https://api.github.com/graphql` sur `projectsV2` a retourné `INSUFFICIENT_SCOPES` : le jeton actuel dispose de `['read:user', 'repo', 'user:email', 'workflow']` mais requiert le scope `read:project` (et `project` pour l'écriture).
- **Déplacements de colonnes Kanban à effectuer manuellement dans l'interface GitHub Project** :
  - Déplacer vers **Validé / Done** : `#6`, `#7`, `#8`, `#9`, `#10`, `#12`, `#14`, `#15`, `#18`, `#19`, `#20`, `#21`.
  - Déplacer vers **En revue / In Review** : `#11`, `#13`, `#16`, `#17`, `#22`, `#23`.
