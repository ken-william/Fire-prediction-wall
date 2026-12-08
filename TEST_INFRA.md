# E2E Test Infrastructure — Fire-prediction-wall (SDIS 77 — Saison Feux 2027)

## 1. Test Philosophy

This test suite is an **independent, opaque-box, requirement-driven 4-Tier E2E verification harness** built strictly against the public contracts in [`PROJECT.md`](PROJECT.md) and the original user requirements.

- **Opaque-Box Contract Testing**: Tests interact exclusively with external boundaries:
  1. Generated M1 data artifacts (`prototype/data/*.json`, `prototype/data/*.geojson`), cross-verified dynamically against the official raw datasets (`bdiff/Incendies.csv`, `mdf_2024..2026.csv.gz`, `communes_77.json`) via an independent session-scoped `raw_ground_truth` oracle.
  2. Rendered M2 web application served over HTTP (`prototype/index.html`) via stable `data-testid` DOM hooks, computed CSS styles, WebGL rendered pixels (Pillow), and the read-only `window.__FIREWALL_APP__` diagnostic handle.
  3. M3 Soutenance narrative dossier (`docs/dossier_soutenance_etapes_1_a_8.md`) verified for complete 8-step structure, exact BDIFF/MDF/KPI/ROI figures, and zero stale preliminary estimates.
- **Zero Hardcoded Tautologies**: Ground-truth metrics are computed on the fly from raw official CSV/JSON files rather than trusting generated JSON or skipping assertions.
- **Collection Safety**: No test module opens `prototype/`, `prototype/data/`, or `docs/` at import time, ensuring `pytest --collect-only tests/e2e` always succeeds cleanly even when milestones are developed in parallel.

---

## 2. Runtime & Environment Configuration

| Component | Configuration |
|---|---|
| **Test Runner** | `pytest` (`/opt/pipx/bin/pytest`, pytest 9.2.0) |
| **Browser Automation** | `playwright.sync_api.sync_playwright` directly managed in `tests/e2e/conftest.py` (no `pytest-playwright` plugin required) |
| **Chromium WebGL Flags** | `--use-gl=angle`, `--use-angle=swiftshader`, `--enable-unsafe-swiftshader`, `--disable-dev-shm-usage`, `--no-sandbox` |
| **Image / Pixel Assertions** | Pure `PIL.Image` + `PIL.ImageChops` + Python stdlib `statistics` (zero `numpy` dependency) |
| **Site-Packages Bridge** | `tests/e2e/conftest.py` appends `/opt/pyenv/versions/3.12.16/lib/python3.12/site-packages` to `sys.path` if present so pipx `pytest` cleanly imports `playwright` and `PIL` without manual `PYTHONPATH` |
| **Local HTTP Server** | Ephemeral-port `ThreadingHTTPServer` on `127.0.0.1:0` serving `prototype/` with proper `.geojson`/`.json`/`.js`/`.css` MIME types and `Cache-Control: no-store` |
| **Diagnostics Collector** | Every browser page attaches `console`, `pageerror`, and `requestfailed` listeners (`PageDiagnostics`) and asserts zero uncaught JS/runtime errors |
| **Raw Data Ground Truth** | Default `data/raw/` (overridable via `FIREWALL_RAW_DATA_DIR`) |
| **Screenshot Output** | Default `tests/e2e/screenshots/` (overridable via `--screenshot-dir` CLI option or `E2E_SCREENSHOT_DIR` env var) |

---

## 3. 4-Tier Test Architecture & File Map

```text
tests/e2e/
├── conftest.py                         # HTTP server, Chromium WebGL browser, PageDiagnostics, raw_ground_truth oracle, Pillow visual helpers
├── test_tier1_features.py              # Tier 1: Feature coverage F1–F21 (M1 data oracle, M2 core UI/3D/Talk-to-Data/HUD, M3 8-step dossier)
├── test_tier2_boundaries.py            # Tier 2: Edge cases E1–E8 (offline tiles, rapid 2D/3D, no Voice API, fuzzy FR/EN, out-of-scope, >15 units, dual scale, 1280x720/1920x1080 HUD, zero stale numbers)
├── test_tier3_interactions.py          # Tier 3: Cross-feature pairwise workflows (Trois-Pignons 3D + megafire + HITL, April + KPI drawer, Brie farmers, Pyronear + 2D/3D, saturation + reset)
└── test_tier4_soutenance_scenarios.py  # Tier 4: Full 4-stage soutenance demo journey + 1920x1080 projector check + visual screenshot & monochrome B&W pixel audit
```

### Custom Pytest Markers
- `tier1`, `tier2`, `tier3`, `tier4` — Filter by verification tier.
- `data` — M1 data pipeline ground-truth contract tests (no browser required).
- `dossier` — M3 soutenance dossier content & integrity tests (no browser required).
- `browser` — Playwright Chromium WebGL tests against `prototype/`.

---

## 4. Feature Coverage Matrix (`F1`–`F21`)

| Feature | Deliverable | Tier(s) | Test Function(s) |
|---|---|---|---|
| **F1** Real Geospatial Map of Seine-et-Marne (77) | M1, M2 | T1, T2, T4 | `test_m1_bdiff_geojson_matches_raw_oracle`, `test_m1_sites_and_offline_geojson_contracts`, `test_f1_real_geospatial_map_seine_et_marne`, `test_e1_offline_blocked_tiles_fallback`, `test_t4_soutenance_4_stage_journey_with_screenshots` |
| **F2** Seamless 2D ↔ 3D View Toggle | M2 | T1, T2, T3, T4 | `test_f2_seamless_2d_3d_toggle`, `test_e2_rapid_2d_3d_toggle_during_flyto`, `test_t3_trois_pignons_3d_megafire_full_deployment_hitl`, `test_t3_pyronear_and_2d_3d_toggle_persistence` |
| **F3** Strict Black & White Editorial Aesthetic | M2 | T1, T4 | `test_f3_strict_monochrome_bw_aesthetic`, `test_t4_soutenance_4_stage_journey_with_screenshots`, `test_t4_projector_1920x1080_layout_and_monochrome` |
| **F4** Progressive Disclosure & Uncluttered HUD | M2 | T1, T2, T3, T4 | `test_f4_progressive_disclosure_uncluttered_hud`, `test_e8_responsive_hud_non_overlap`, `test_t3_april_filter_kpi_drawer_roi_arbitrage`, `test_t4_projector_1920x1080_layout_and_monochrome` |
| **F5** Real Named Locations & Instant Fly-To | M1, M2 | T1, T3 | `test_m1_sites_and_offline_geojson_contracts`, `test_f5_named_locations_and_flyto`, `test_t3_trois_pignons_3d_megafire_full_deployment_hitl`, `test_t3_brie_farmers_deployment_and_cost_update` |
| **F6** Real BDIFF 2019–2025 Historical Fire Layer | M1, M2 | T1, T2, T3 | `test_m1_bdiff_geojson_matches_raw_oracle`, `test_f6_bdiff_historical_fire_layer_queries`, `test_e7_bdiff_vs_megafire_2026_dual_scale`, `test_t3_april_filter_kpi_drawer_roi_arbitrage` |
| **F7** July 2026 Megafire Footprint & Replay | M1, M2 | T1, T2, T3, T4 | `test_m1_sites_and_offline_geojson_contracts`, `test_f7_july_2026_megafire_footprint_replay`, `test_e7_bdiff_vs_megafire_2026_dual_scale`, `test_t3_trois_pignons_3d_megafire_full_deployment_hitl`, `test_t4_soutenance_4_stage_journey_with_screenshots` |
| **F8** Météo des Forêts (2024–2026) & IDOT-77 Overlay | M1, M2 | T1 | `test_m1_mdf_json_matches_raw_oracle`, `test_f8_mdf_2024_2026_and_idot77_overlay` |
| **F9** Talk-to-Data Natural Language Text Bar (FR/EN) | M2 | T1, T2, T3, T4 | `test_f9_talk_to_data_text_bar_fr_en`, `test_e4_misspelled_and_mixed_fr_en_queries`, `test_e5_empty_and_out_of_scope_marseille_query`, `test_t3_*`, `test_t4_soutenance_4_stage_journey_with_screenshots` |
| **F10** Talk-to-Data Voice Input (Web Speech API) | M2 | T1, T2 | `test_f10_talk_to_data_voice_input_control`, `test_e3_voice_api_absent_fallback` |
| **F11** Recognizable 2D/3D Deployable & Animated Units | M2 | T1, T2, T3, T4 | `test_f11_deployable_animated_3d_units`, `test_e6_over_15_units_saturation_and_reset`, `test_t3_trois_pignons_3d_megafire_full_deployment_hitl`, `test_t3_brie_farmers_deployment_and_cost_update`, `test_t3_pyronear_and_2d_3d_toggle_persistence`, `test_t3_saturation_guardrail_and_clean_reset` |
| **F12** White-Box Action Proposals & Option A/B/C HITL | M2 | T1, T3, T4 | `test_f12_whitebox_proposals_and_hitl_gate`, `test_t3_trois_pignons_3d_megafire_full_deployment_hitl`, `test_t3_brie_farmers_deployment_and_cost_update`, `test_t4_soutenance_4_stage_journey_with_screenshots` |
| **F13** Expandable 5-KPI RACER Strip & Mini-Dossier Drawer | M1, M2 | T1, T3, T4 | `test_m1_kpi_roi_summary_matches_raw_oracle`, `test_f13_kpi_strip_and_collapsible_roi_drawer`, `test_t3_april_filter_kpi_drawer_roi_arbitrage`, `test_t4_soutenance_4_stage_journey_with_screenshots` |
| **F14** Étape 1 — Comprendre les données | M3 | T1, T2 | `test_f14_dossier_etape1_comprendre_donnees`, `test_zero_forbidden_stale_numbers` |
| **F15** Étape 2 — EDA 1 Brute | M3 | T1, T2 | `test_f15_dossier_etape2_eda1_brute`, `test_zero_forbidden_stale_numbers` |
| **F16** Étape 3 — Problématique SMART | M3 | T1 | `test_f16_dossier_etape3_problematique_smart` |
| **F17** Étape 4 — EDA 2 Ciblée | M3 | T1, T2 | `test_f17_dossier_etape4_eda2_ciblee`, `test_zero_forbidden_stale_numbers` |
| **F18** Étape 5 — Étude Ouverte, Rupture 2026 & Benchmark | M3 | T1 | `test_f18_dossier_etape5_rupture_2026_benchmark` |
| **F19** Étape 6 — 5 KPIs RACER Verrouillés | M1, M3 | T1 | `test_m1_kpi_roi_summary_matches_raw_oracle`, `test_f19_dossier_etape6_5_kpis_racer` |
| **F20** Étape 7 — ROI Sourcé CASDIS | M1, M3 | T1, T2 | `test_m1_kpi_roi_summary_matches_raw_oracle`, `test_f20_dossier_etape7_roi_casdis`, `test_zero_forbidden_stale_numbers` |
| **F21** Étape 8 — Solution, Architecture, Roadmap & Discours Oral | M3 | T1 | `test_f21_dossier_etape8_solution_architecture_oral` |

---

## 5. Edge Case Coverage Matrix (`E1`–`E8` & Data Integrity)

| Edge Case | Feature | Tier(s) | Test Function(s) |
|---|---|---|---|
| **E1** Offline / blocked external tile & DEM hosts | F1 | T2 | `test_e1_offline_blocked_tiles_fallback` |
| **E2** Rapid repeated 2D ↔ 3D toggle during active `flyTo` | F2 | T2, T3 | `test_e2_rapid_2d_3d_toggle_during_flyto`, `test_t3_pyronear_and_2d_3d_toggle_persistence` |
| **E3** Browser without Web Speech API (`SpeechRecognition`) | F10 | T2 | `test_e3_voice_api_absent_fallback` |
| **E4** Misspelled & mixed FR/EN Talk-to-Data queries | F9 | T2 | `test_e4_misspelled_and_mixed_fr_en_queries` |
| **E5** Empty & out-of-scope (`Marseille`) Talk-to-Data queries | F9 | T2 | `test_e5_empty_and_out_of_scope_marseille_query` |
| **E6** Deploying > 15 units, CASDIS/SUAP saturation & reset | F11 | T2, T3 | `test_e6_over_15_units_saturation_and_reset`, `test_t3_saturation_guardrail_and_clean_reset` |
| **E7** BDIFF 2019–2025 (52.91 ha) vs July 2026 (1 960 ha) dual scale | F6, F7 | T2 | `test_e7_bdiff_vs_megafire_2026_dual_scale` |
| **E8** Responsive HUD non-overlap (`1280×720` & `1920×1080`) | F4 | T2, T4 | `test_e8_responsive_hud_non_overlap`, `test_t4_projector_1920x1080_layout_and_monochrome` |
| **Gate** Zero stale preliminary numbers (`315 ha`, `161 feux`, `35,7%`, `82,1%`) | F14–F20 | T2 | `test_zero_forbidden_stale_numbers` |

---

## 6. Runner Commands

```bash
# 1. Verify test discovery (safe even before M1/M2/M3 are built)
pytest --collect-only tests/e2e

# 2. Run full 4-tier E2E suite (writes screenshots to tests/e2e/screenshots/)
pytest -v tests/e2e/

# 3. Run individual tiers
pytest -v tests/e2e/test_tier1_features.py
pytest -v tests/e2e/test_tier2_boundaries.py
pytest -v tests/e2e/test_tier3_interactions.py
pytest -v tests/e2e/test_tier4_soutenance_scenarios.py

# 4. Run non-browser ground-truth data & dossier checks only
pytest -v -m "data or dossier" tests/e2e/

# 5. Run with custom screenshot output directory or custom timeout
pytest -v tests/e2e/ --screenshot-dir /tmp/e2e_shots --e2e-timeout 20000
```
