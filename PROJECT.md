# Project: Fire-prediction-wall (SDIS 77 — Saison Feux 2027)

## Architecture

Two tightly aligned deliverables grounded in verified official datasets (`BDIFF 2019–2025`, `Météo des forêts 2024–2026`, `INSEE COG 77`, `IGN GeoAPI`):

1. **Data Pipeline (`scripts/build_data.py` → `prototype/data/`)**:
   - Deterministic Python 3 ETL reading raw official datasets from `data/raw/`, normalizing MDF schema drift (2024/2025 `,` vs 2026 `;`, `nom_dep` vs `dep_nom`, zero-padded `num_dep`), joining all 221 BDIFF fires with official `geo.api.gouv.fr` WGS84 centroids (64/64 = 100% match) and simplified 77 department/massif contours for offline resilience.
   - Emits structured, self-contained JSON/GeoJSON artifacts consumed by the 2D/3D web application and verified by automated unit & E2E tests.
2. **Interactive 2D/3D Monochrome Geospatial Command Prototype (`prototype/`)**:
   - Zero-build ES-module web application served cleanly over HTTP (`python3 -m http.server`).
   - **Map Engine**: Full-bleed `100vw × 100vh` **MapLibre GL JS v4.7.1** real WGS84 map of Seine-et-Marne styled in strict **black-and-white / obsidian monochrome** (`#050507` canvas, `#ffffff` primary ink, `#a3a3a3` secondary grays, hairline borders) with OpenFreeMap dark vector tiles (3D buildings), AWS Terrarium 3D DEM terrain, CartoDB `dark_all` raster fallback, and embedded local GeoJSON offline fallback.
   - **True 3D Units Layer**: **Three.js v0.170.0** via MapLibre `CustomLayerInterface` (`maplibregl.MercatorCoordinate`) rendering zoom-adaptive procedural 3D models (NOT emojis): Pompiers (firefighter squads), Camions pompiers (CCF/GIFF), Police/Gendarmerie (patrol vehicles & officers), Hélicoptère Dragon 77 (animated spinning rotors), Agriculteurs (tractors + water tankers), Tours Pyronear (360° optical scan cones), plus volumetric 3D fire/smoke plumes and the 1 960 ha July 2026 Trois-Pignons / Faisanderie megafire footprint.
   - **Uncluttered UX & Talk-to-Data**: Progressive-disclosure HUD (≥ 85% unobstructed map) with minimal top-left brand + `2D | 3D` toggle, compact top-right 5-KPI RACER strip + collapsible `Données & ROI` slide-over drawer, and bottom-center Spotlight-style **Talk-to-Data** command bar (Web Speech API `fr-FR`/`en-US` voice + deterministic French/English NLP text engine + clickable chips) that flies the map, queries real verified data, proposes White-Box operational plans (Option C / Agents 1–6), and visually deploys/animates units on HITL confirmation.
3. **Soutenance Narrative Dossier « Étapes 1 à 8 » (`docs/dossier_soutenance_etapes_1_a_8.md`)**:
   - Complete, self-contained French Master MD5 HETIC defense dossier for 11 décembre 2026 (Groupe 8, SDIS 77), strictly grounded in verified raw BDIFF 2019–2025 & MDF 2024–2026 figures (zero legacy preliminary estimates like `315 ha` or `35,7%`), covering Steps 1–8, 5 locked RACER KPIs, sourced CASDIS ROI, international benchmarks, 6-Agent World Model architecture, and a timed verbatim oral defense script with live Talk-to-Data demo cues and jury Q&A prep.

## Code Layout

```
/home/antigravity/ken-william/Fire-prediction-wall/
├── PROJECT.md                                  # Living project index (Orchestrator)
├── TEST_INFRA.md                               # E2E test architecture & feature matrix (E2E Track)
├── TEST_READY.md                               # E2E suite completion signal (E2E Track)
├── scripts/
│   └── build_data.py                           # M1: Deterministic raw-data ETL & GeoJSON generator
├── prototype/
│   ├── index.html                              # M2: Full-bleed monochrome 2D/3D Command Map shell
│   ├── css/
│   │   └── style.css                           # M2: Strict B&W editorial design system & minimal HUD
│   ├── js/
│   │   ├── app.js                              # M2: Bootstrap, state store & lifecycle coordinator
│   │   ├── map-engine.js                       # M2: MapLibre GL JS 2D/3D, B&W style, terrain, fallbacks
│   │   ├── units-3d.js                         # M2: Three.js CustomLayerInterface procedural 3D units & animations
│   │   ├── talk-to-data.js                     # M2: Web Speech API + deterministic FR/EN NLP intent router & AI proposals
│   │   └── ui-controller.js                    # M2: Minimal HUD, context cards, 5-KPI strip & collapsible ROI drawer
│   └── data/                                   # M1 output (verified JSON/GeoJSON consumed by M2)
│       ├── bdiff_fires.geojson                 # 221 verified BDIFF 77 fires (2019–2025) with WGS84 coords
│       ├── mdf_2024_2026.json                  # Verified MDF 2024–2026 daily levels & 2024–2025 cross-tab
│       ├── sites_77.json                       # Real Seine-et-Marne massifs, towns, CIS, Pyronear, 2026 megafire
│       ├── communes_77_offline.geojson         # Simplified 77 department/massif/commune contours (offline fallback)
│       └── kpi_roi_summary.json                # 5 locked RACER KPIs, Option A/B/C ROI, hourly/monthly/yearly aggregates
├── docs/
│   └── dossier_soutenance_etapes_1_a_8.md      # M3: Complete « Étapes 1 à 8 » narrative dossier & oral script
└── tests/
    ├── unit/
    │   └── test_data_pipeline.py               # M1: Unit tests verifying ETL output against raw CSV/JSON
    └── e2e/                                    # E2E Track: 4-tier opaque-box Playwright WebGL + data + dossier suite
```

## Feature Inventory

Every Survey feature (`F1`–`F21`) is assigned a Milestone (zero unassigned):

| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| F1 | Real Geospatial Map of Seine-et-Marne (77) | Full-viewport WGS84 real map (OpenFreeMap dark vector + CartoDB + local GeoJSON offline fallback) | M1, M2 | survey |
| F2 | Seamless 2D ↔ 3D View Toggle | Single minimal pill toggle (`pitch 0°` ↔ `60°`) with 3D terrain DEM, extruded buildings & 3D units | M2 | survey |
| F3 | Strict Black & White Editorial Aesthetic | Monochrome `#050507`/`#FFFFFF`/gray palette, hairline `1px` borders, zero rainbow clutter | M2 | survey |
| F4 | Progressive Disclosure & Uncluttered HUD | ≥ 85% unobstructed map; only minimal top bar, compact 5-KPI strip, and bottom Talk-to-Data bar | M2 | survey |
| F5 | Real Named Locations & Instant Fly-To | Verified WGS84 coords & smooth `flyTo` for Fontainebleau, Trois-Pignons, Faisanderie, Nemours, Barbizon, Melun, Meaux, Provins, Crécy, Villefermoy, Brie | M1, M2 | survey |
| F6 | Real BDIFF 2019–2025 Historical Fire Layer | All 221 verified BDIFF fires (52.9133 ha) plotted at real commune coords with period/hour filters | M1, M2 | survey |
| F7 | July 2026 Megafire Footprint & Replay | Volumetric 2D/3D layer for 12–13 July 2026 Trois-Pignons / Faisanderie (1 960 ha, 11 Orange days 5–15 July, 48-day peat fire) | M1, M2 | survey |
| F8 | Météo des Forêts (2024–2026) & IDOT-77 Overlay | Visualizes MDF 2024–2026 volatility vs territorialized White-Box IDOT-77 risk by massif | M1, M2 | survey |
| F9 | Talk-to-Data Natural Language Text Bar (FR/EN) | Floating Spotlight command bar with deterministic FR/EN intent parser + clickable starter chips | M2 | survey |
| F10 | Talk-to-Data Voice Input (Web Speech API) | Mic button (`fr-FR`/`en-US`) with live transcript & graceful fallback when unavailable | M2 | survey |
| F11 | Recognizable 2D/3D Deployable & Animated Units | 6 Three.js 3D unit types (Pompiers, Camions CCF/GIFF, Police/Gendarmerie, Hélicoptère Dragon 77, Agriculteurs citerne, Tours Pyronear) animating from real bases | M2 | survey |
| F12 | White-Box Action Proposals & Option A/B/C HITL | Agentic proposals citing 3 White-Box factors + SPV cost (8,77–13,21 €/h) + 1-click HITL deploy | M2 | survey |
| F13 | Expandable 5-KPI RACER Strip & Mini-Dossier Drawer | Compact top-right 5-KPI strip opening collapsible monochrome drawer (charts, ROI Option A/B/C) | M2 | survey |
| F14 | Étape 1 — Comprendre les données | Source audit table, 507 INSEE match, 5 documented blind spots | M3 | survey |
| F15 | Étape 2 — EDA 1 Brute | Verified BDIFF 2019–2025 & MDF 2024–2026 raw tables | M3 | survey |
| F16 | Étape 3 — Problématique SMART | SMART dual-territory framing (Fontainebleau + Reste 77, March–October) & GQM arbitrage | M3 | survey |
| F17 | Étape 4 — EDA 2 Ciblée | Hourly 13h–19h59 (62.9%) & 12h–20h (67.0% fires / 90.25% surface), 34.4% off-season (38 April), real 2024–2025 MDF matrix, Fontainebleau vs Reste 77 (+64.8% mean) | M3 | survey |
| F18 | Étape 5 — Étude Ouverte, Rupture 2026 & Benchmark | July 12–13 2026 megafire (1 960 ha, 11 Orange days 5–15 Jul), Pyronear April 2026 proof, 5-country benchmark | M3 | survey |
| F19 | Étape 6 — 5 KPIs RACER Verrouillés | K03, K06, K07, K09 (proxy TCI_10), Concentration + RACER audit & ethical guardrails | M3 | survey |
| F20 | Étape 7 — ROI Sourcé CASDIS | Arrêté SPV 29 sept. 2026 (8,77–13,21 €/h), farmers (70 000 € / 50 € HT/h), Option C (150–250 k€) vs Option B (800 k€–1,07 M€) vs 1 megafire | M3 | survey |
| F21 | Étape 8 — Solution, Architecture, Roadmap & Discours Oral | 2D/3D Talk-to-Data platform, 6-Agent World Model, S1–S10, 2027–2030 roadmap, timed verbatim oral defense script (11 déc. 2026) + jury Q&A | M3 | survey |

## Milestones

| # | Name | Scope | Dependencies | Status | Sub-Orch Conv ID |
|---|------|-------|-------------|--------|------------------|
| M1 | Geospatial & Verified Data Pipeline | `scripts/build_data.py`, `prototype/data/*.json(geojson)`, `tests/unit/test_data_pipeline.py` | none | IN_PROGRESS | 8993aba9689f63b881dbf37e46d30f9b |
| M2 | Monochrome 2D/3D Map & Talk-to-Data Prototype | `prototype/index.html`, `prototype/css/`, `prototype/js/` (MapLibre 2D/3D + Three.js 3D units + Voice/Text Talk-to-Data + minimal HUD) | M1 | PLANNED | TBD |
| M3 | Complete Soutenance Dossier « Étapes 1 à 8 » | `docs/dossier_soutenance_etapes_1_a_8.md` (all 8 steps, verified tables, 5 RACER KPIs, sourced ROI, architecture, oral script) | none | IN_PROGRESS | 27465bcb0646561aa6b12cfb7b25af70 |
| E2E | E2E Testing Track (Parallel) | `TEST_INFRA.md`, `tests/e2e/` (Tiers 1–4 Playwright WebGL + data + dossier tests), `TEST_READY.md` | none | IN_PROGRESS | f5ee894a38463a7b18fabafde92e91b9 |
| M4 | Final Milestone (E2E Tiers 1–4 + Tier 5 Hardening) | Phase 1: pass 100% E2E Tiers 1–4 + visual screenshot audit; Phase 2: Tier 5 adversarial hardening + whole-project audit | M1, M2, M3, E2E | PLANNED | TBD |

## Interface Contracts

### M1 (`prototype/data/`) ↔ M2 (`prototype/js/`)
- `prototype/data/bdiff_fires.geojson`: Standard GeoJSON `FeatureCollection` with **exactly 221** Point features. Each `properties` object has: `id`, `year` (int 2019–2025), `date` (ISO string), `month` (1–12), `hour` (0–23), `weekday` (0=Mon..6=Sun), `insee` (str), `commune` (str), `surface_m2` (int), `surface_ha` (float), `nature` (str or `""`), `zone` (`"fontainebleau"` | `"reste_77"`), `in_season` (bool, June–Sept), `in_window_12_20` (bool, 12 <= hour <= 19).
- `prototype/data/mdf_2024_2026.json`: `{ "years": { "2024": { "total": 120, "vert": 120, "jaune": 0, "orange": 0, "rouge": 0 }, "2025": { "total": 120, "vert": 98, "jaune": 21, "orange": 1, "rouge": 0 }, "2026": { "total": 131, "vert": 42, "jaune": 62, "orange": 27, "rouge": 0 } }, "orange_2026_july_streak": ["2026-07-05", ..., "2026-07-15"], "matrix_2024_2025": { "fire_days": { "total": 56, "in_campaign": 30, "out_campaign": 26, "vert": 24, "jaune": 6, "orange": 0 }, "fires": { "total": 65, "in_campaign": 36, "out_campaign": 29, "vert": 26, "jaune": 10, "orange": 0 } } }`.
- `prototype/data/sites_77.json`: `{ "locations": [...], "cis_bases": [...], "pyronear_towers": [...], "megafire_2026": { "name": "Trois-Pignons / Faisanderie", "date": "2026-07-12", "surface_ha": 1960, "center": [2.58, 48.385], "polygon": [...] } }`. Each location has `id`, `name`, `aliases` (array of lowercase FR/EN search strings), `coords` (`[lon, lat]`), `zoom`, `pitch3d`, `bearing`, `zone`, `summary`, `bdiff_fires`, `bdiff_ha`, `recommended_units`.
- `prototype/data/communes_77_offline.geojson`: Simplified GeoJSON `FeatureCollection` of Seine-et-Marne outline + major forest massifs (Fontainebleau, Trois-Pignons, Crécy, Villefermoy, Armainvilliers) for guaranteed zero-network fallback.
- `prototype/data/kpi_roi_summary.json`: Verified aggregates (`total_fires: 221`, `total_ha: 52.9133`, `pct_under_1ha: 93.21`, `monthly: [...]`, `hourly: [...]`, `yearly: [...]`, `kpis: [...]`, `roi_options: [...]`).

### M2 (`prototype/`) ↔ E2E Testing Track (`tests/e2e/`)
- Prototype served via `python3 -m http.server <port> --directory prototype` at `http://127.0.0.1:<port>/index.html`.
- Stable DOM hooks (`data-testid` attributes) exposed by M2 for opaque-box Playwright verification:
  - `data-testid="map-container"` — full-bleed map canvas container (must occupy ≥ 85% viewport width & height).
  - `data-testid="toggle-2d-3d"` — 2D ↔ 3D view toggle button (reflects active mode via `data-mode="2d"` or `"3d"`).
  - `data-testid="talk-input"` — Talk-to-Data text input.
  - `data-testid="talk-submit"` — Talk-to-Data submit button.
  - `data-testid="talk-mic"` — Voice input button (Web Speech API).
  - `data-testid="talk-response"` — AI tactical response / White-Box proposal card.
  - `data-testid="hitl-deploy-btn"` — 1-click HITL "Déployer sur la carte" button inside AI proposal.
  - `data-testid="kpi-strip"` — Compact top-right 5-KPI RACER strip.
  - `data-testid="drawer-toggle"` / `data-testid="analytics-drawer"` — Collapsible "Données & ROI" drawer (closed by default).
  - `data-testid="unit-counter"` — Live count of deployed 3D units on map (`data-count="N"`).
  - `window.__FIREWALL_APP__` — Read-only diagnostic handle exposing `{ getMode(), getCamera(), getDeployedUnits(), getActiveFilter(), submitQuery(text) }` for deterministic E2E assertions without touching internals.

### Verified Data Ground-Truth Contract (Applies to M1, M2, M3, E2E)
- Raw data directory: `data/raw/`
- BDIFF 2019–2025: **221 fires**, **52.9133 ha** (`52,91 ha`), **93.21% < 1 ha** (206/221), **34.39% out-of-season** (76/221, incl. **38 in April**), **62.90% in 13h–19h59** (139/221) and **66.97% fires / 90.25% surface in 12h–19h59**, Tue–Wed peak (**35.29%**, 78/221), **52.49% missing causes** (116/221), **0% populated stand type**.
- Massif de Fontainebleau (12-commune Massif élargi: Fontainebleau, Nemours, Noisy-sur-École, Le Vaudoué, Larchant, Arbonne-la-Forêt, Montigny-sur-Loing, Villiers-sous-Grez, Recloses, Avon, Achères-la-Forêt, Samoreau): **159 fires (71.95%)**, **32.2105 ha (60.87%)** vs Reste 77: **62 fires (28.05%)**, **20.7028 ha (39.13%)**, **+64.83% mean surface** (note 11-commune variant excl. Samoreau = 71.49% / 60.87% / +61.20%; document both transparently).
- MDF 2024–2026: 2024 (`120V/0J/0O`), 2025 (`98V/21J/1O`), 2026 (`42V/62J/27O`, with **11 consecutive Orange days 5–15 July 2026**). Cross-tab 2024–2025 on unique fire-days (n=56): **Orange = 0%**, **Jaune = 20.0% in-season (6/30) / 10.71% full-year (6/56)**.
- **FORBIDDEN STALE NUMBERS**: Do NOT cite older preliminary Atelier 1 estimates (`315 ha`, `161 feux`, `35,7%` Option A, `82,1%` Option B) as verified findings.
