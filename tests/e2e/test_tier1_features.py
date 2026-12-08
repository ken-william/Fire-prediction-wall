"""Tier 1 E2E Tests — Complete Feature Coverage (F1–F21).

Group A (@pytest.mark.data):    M1 data pipeline contracts cross-verified against raw official files.
Group B (@pytest.mark.browser): M2 monochrome 2D/3D MapLibre + Three.js + Talk-to-Data UI (F1–F13).
Group C (@pytest.mark.dossier): M3 complete 8-step soutenance narrative dossier (F14–F21).
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import pytest

from conftest import (
    DATA_DIR,
    DOCS_PATH,
    FORBIDDEN_STALE_PATTERNS,
    get_app_state,
    in_seine_et_marne_bounds,
    is_drawer_closed,
    normalize_camera,
    normalize_text,
    submit_talk_query,
    wait_for_camera,
)


def _load_json(path: Path) -> Any:
    assert path.is_file(), f"Required M1 data artifact missing: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def _load_dossier_raw() -> str:
    assert DOCS_PATH.is_file(), f"Required M3 soutenance dossier missing: {DOCS_PATH}"
    text = DOCS_PATH.read_text(encoding="utf-8")
    assert len(text) >= 15_000, f"Dossier suspiciously short ({len(text)} chars < 15000)"
    return text


def _extract_etape_section(raw_text: str, step_num: int) -> tuple[str, str]:
    """Extract raw and whitespace-normalized text for a specific `Étape N` heading section."""
    start_pat = re.compile(
        rf"(?im)^#{{1,4}}\s*[^\n]*[EÉ]tape\s*{step_num}\b[^\n]*$"
    )
    m_start = start_pat.search(raw_text)
    assert m_start is not None, f"Missing Markdown heading for Étape {step_num} in {DOCS_PATH}"
    start_idx = m_start.start()

    if step_num < 8:
        next_pat = re.compile(
            rf"(?im)^#{{1,4}}\s*[^\n]*[EÉ]tape\s*{step_num + 1}\b[^\n]*$"
        )
        m_end = next_pat.search(raw_text, pos=m_start.end())
        if m_end is None:
            any_next_pat = re.compile(r"(?im)^#{1,4}\s*[^\n]*[EÉ]tape\s*[1-9]\b[^\n]*$")
            m_end = any_next_pat.search(raw_text, pos=m_start.end())
        end_idx = m_end.start() if m_end is not None else len(raw_text)
    else:
        end_idx = len(raw_text)

    section_raw = raw_text[start_idx:end_idx]
    return section_raw, normalize_text(section_raw)


def _extract_rgb_tuple(css_color: str) -> tuple[int, int, int, float] | None:
    """Parse computed CSS rgb(...) or rgba(...) string into (r, g, b, alpha)."""
    m = re.match(
        r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([0-9.]+))?\s*\)",
        (css_color or "").strip(),
    )
    if not m:
        return None
    r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
    alpha = float(m.group(4)) if m.group(4) is not None else 1.0
    return r, g, b, alpha


def _extract_unit_type_tokens(units: list[Any]) -> set[str]:
    """Extract normalized unit type/category tokens from `getDeployedUnits()` entries."""
    tokens: set[str] = set()
    for u in units:
        if isinstance(u, dict):
            for key in ("type", "kind", "category", "unitType", "role", "label", "name"):
                val = u.get(key)
                if isinstance(val, str) and val.strip():
                    tokens.add(val.strip().lower())
        elif isinstance(u, str):
            tokens.add(u.strip().lower())
    return tokens


# ===========================================================================
# GROUP A — M1 Data Artifacts vs Raw Official Ground Truth
# ===========================================================================


@pytest.mark.tier1
@pytest.mark.data
def test_m1_bdiff_geojson_matches_raw_oracle(raw_ground_truth: dict[str, Any]) -> None:
    """F1, F6: `bdiff_fires.geojson` must match all 221 raw BDIFF fires & aggregates."""
    gt = raw_ground_truth
    fc = _load_json(DATA_DIR / "bdiff_fires.geojson")

    assert fc.get("type") == "FeatureCollection"
    features = fc.get("features")
    assert isinstance(features, list)
    assert len(features) == gt["bdiff_count"] == 221

    required_props = {
        "id",
        "year",
        "date",
        "month",
        "hour",
        "weekday",
        "insee",
        "commune",
        "surface_m2",
        "surface_ha",
        "nature",
        "zone",
        "in_season",
        "in_window_12_20",
    }

    total_m2 = 0
    total_ha = 0.0
    under_1ha = 0
    out_of_season = 0
    april_count = 0
    w_13_19 = 0
    w_12_19 = 0
    w_12_19_ha = 0.0
    fb_count = 0
    missing_nature = 0

    for idx, feat in enumerate(features):
        assert feat.get("type") == "Feature", f"Feature {idx} missing type='Feature'"
        geom = feat.get("geometry") or {}
        assert geom.get("type") == "Point", f"Feature {idx} geometry must be Point"
        coords = geom.get("coordinates") or []
        assert len(coords) >= 2, f"Feature {idx} missing [lon, lat]"
        lon, lat = float(coords[0]), float(coords[1])
        assert 2.30 <= lon <= 3.60 and 48.10 <= lat <= 49.20, (
            f"Feature {idx} out of Seine-et-Marne WGS84 bounds: ({lon}, {lat})"
        )

        props = feat.get("properties") or {}
        missing_keys = required_props - set(props.keys())
        assert not missing_keys, f"Feature {idx} missing required properties: {missing_keys}"

        insee = str(props["insee"]).strip().zfill(5)
        assert insee in gt["communes_77_codes"], f"Unknown INSEE code in feature {idx}: {insee}"

        month = int(props["month"])
        hour = int(props["hour"])
        surface_m2 = int(props["surface_m2"])
        surface_ha = float(props["surface_ha"])
        assert props["zone"] in {"fontainebleau", "reste_77"}
        assert bool(props["in_season"]) == (month in {6, 7, 8, 9})
        assert bool(props["in_window_12_20"]) == (12 <= hour <= 19)

        total_m2 += surface_m2
        total_ha += surface_ha
        if surface_m2 < 10_000:
            under_1ha += 1
        if not props["in_season"]:
            out_of_season += 1
        if month == 4:
            april_count += 1
        if 13 <= hour <= 19:
            w_13_19 += 1
        if props["in_window_12_20"]:
            w_12_19 += 1
            w_12_19_ha += surface_ha
        if props["zone"] == "fontainebleau":
            fb_count += 1
        if not str(props["nature"] or "").strip():
            missing_nature += 1

    assert total_m2 == gt["bdiff_total_m2"]
    assert abs(round(total_ha, 4) - gt["bdiff_total_ha"]) < 0.005
    assert under_1ha == gt["under_1ha_count"]
    assert out_of_season == gt["out_of_season_count"]
    assert april_count == gt["april_count"]
    assert w_13_19 == gt["window_13_19_count"]
    assert w_12_19 == gt["window_12_19_count"]
    assert abs(w_12_19_ha - gt["window_12_19_ha"]) < 0.01
    assert fb_count in {gt["fb12_count"], gt["fb11_count"]}
    assert missing_nature == gt["missing_causes_count"]


@pytest.mark.tier1
@pytest.mark.data
def test_m1_mdf_json_matches_raw_oracle(raw_ground_truth: dict[str, Any]) -> None:
    """F8: `mdf_2024_2026.json` must match raw MDF 2024–2026 archives & 2024–2025 cross-tab."""
    gt = raw_ground_truth
    mdf = _load_json(DATA_DIR / "mdf_2024_2026.json")

    years = mdf.get("years") or {}
    for yr in ("2024", "2025", "2026"):
        assert yr in years, f"Missing year {yr} in mdf_2024_2026.json"
        for field in ("total", "vert", "jaune", "orange", "rouge"):
            assert years[yr].get(field) == gt["mdf_years"][yr][field], (
                f"MDF {yr}.{field} mismatch: {years[yr].get(field)} != {gt['mdf_years'][yr][field]}"
            )

    streak = mdf.get("orange_2026_july_streak")
    assert streak == gt["orange_2026_july_streak"], (
        f"July 2026 Orange streak mismatch: {streak} != {gt['orange_2026_july_streak']}"
    )
    assert len(streak) == 11
    assert streak[0] == "2026-07-05" and streak[-1] == "2026-07-15"

    matrix = mdf.get("matrix_2024_2025") or {}
    for bucket in ("fire_days", "fires"):
        assert bucket in matrix, f"Missing matrix_2024_2025.{bucket}"
        for field, expected in gt["matrix_2024_2025"][bucket].items():
            assert matrix[bucket].get(field) == expected, (
                f"matrix_2024_2025.{bucket}.{field}: {matrix[bucket].get(field)} != {expected}"
            )


@pytest.mark.tier1
@pytest.mark.data
def test_m1_sites_and_offline_geojson_contracts() -> None:
    """F1, F5, F7: `sites_77.json` & `communes_77_offline.geojson` structural & geospatial contracts."""
    sites = _load_json(DATA_DIR / "sites_77.json")

    for top_key in ("locations", "cis_bases", "pyronear_towers", "megafire_2026"):
        assert top_key in sites, f"Missing top-level key '{top_key}' in sites_77.json"

    locations = sites["locations"]
    assert isinstance(locations, list) and len(locations) >= 8

    searchable_tokens: set[str] = set()
    req_loc_keys = {"id", "name", "aliases", "coords", "zoom", "pitch3d", "bearing", "zone", "summary"}
    for loc in locations:
        missing = req_loc_keys - set(loc.keys())
        assert not missing, f"Location {loc.get('id')} missing keys: {missing}"
        assert isinstance(loc["aliases"], list) and len(loc["aliases"]) >= 1
        lon, lat = float(loc["coords"][0]), float(loc["coords"][1])
        assert in_seine_et_marne_bounds(lon, lat), f"Location {loc['name']} out of 77 bounds: {loc['coords']}"
        searchable_tokens.add(loc["id"].lower())
        searchable_tokens.add(loc["name"].lower())
        for al in loc["aliases"]:
            searchable_tokens.add(str(al).lower())

    joined_tokens = " | ".join(searchable_tokens)
    for expected_place in (
        "fontainebleau",
        "trois-pignons",
        "nemours",
        "melun",
        "provins",
        "crécy",
        "villefermoy",
        "brie",
    ):
        alt = expected_place.replace("é", "e")
        assert expected_place in joined_tokens or alt in joined_tokens, (
            f"Canonical named location '{expected_place}' missing from sites_77.json"
        )

    assert len(sites["cis_bases"]) >= 4, "Expected at least 4 CIS bases in sites_77.json"
    assert len(sites["pyronear_towers"]) >= 2, "Expected at least 2 Pyronear towers in sites_77.json"

    mf = sites["megafire_2026"]
    assert int(mf["surface_ha"]) == 1960
    assert str(mf["date"]).startswith("2026-07-12")
    mf_lon, mf_lat = float(mf["center"][0]), float(mf["center"][1])
    assert 2.48 <= mf_lon <= 2.72 and 48.32 <= mf_lat <= 48.45, (
        f"Megafire center outside Trois-Pignons/Faisanderie area: {mf['center']}"
    )
    polygon = mf.get("polygon") or []
    # Accept either ring [[lon, lat], ...] or GeoJSON Polygon coordinates [[[lon, lat], ...]]
    ring = polygon[0] if polygon and isinstance(polygon[0][0], list) else polygon
    assert len(ring) >= 4, "Megafire polygon must have >= 4 vertices"

    offline = _load_json(DATA_DIR / "communes_77_offline.geojson")
    assert offline.get("type") == "FeatureCollection"
    off_feats = offline.get("features") or []
    assert len(off_feats) >= 5, "Offline GeoJSON must include department 77 outline + major massifs"
    for feat in off_feats:
        geom = feat.get("geometry") or {}
        assert geom.get("type") in {"Polygon", "MultiPolygon", "LineString", "Point"}
        assert geom.get("coordinates"), "Offline feature has empty coordinates"


@pytest.mark.tier1
@pytest.mark.data
def test_m1_kpi_roi_summary_matches_raw_oracle(raw_ground_truth: dict[str, Any]) -> None:
    """F13, F19, F20: `kpi_roi_summary.json` matches raw BDIFF oracle, 5 KPIs, and Option A/B/C ROI."""
    gt = raw_ground_truth
    summary = _load_json(DATA_DIR / "kpi_roi_summary.json")

    assert int(summary["total_fires"]) == gt["bdiff_count"] == 221
    assert abs(float(summary["total_ha"]) - gt["bdiff_total_ha"]) < 0.01
    assert abs(float(summary["pct_under_1ha"]) - gt["pct_under_1ha"]) < 0.1

    def _sum_counts(items: Any) -> int:
        if isinstance(items, dict):
            return sum(
                int(v.get("fires", v.get("count", 0)) if isinstance(v, dict) else v)
                for v in items.values()
            )
        if isinstance(items, list):
            total = 0
            for it in items:
                if isinstance(it, dict):
                    total += int(it.get("fires", it.get("count", 0)))
                else:
                    total += int(it)
            return total
        raise AssertionError(f"Unsupported aggregate container: {type(items)}")

    assert _sum_counts(summary["monthly"]) == 221
    assert _sum_counts(summary["hourly"]) == 221
    assert _sum_counts(summary["yearly"]) == 221

    # Check April == 38 in monthly breakdown
    monthly = summary["monthly"]
    april_val = None
    if isinstance(monthly, list):
        for item in monthly:
            if isinstance(item, dict) and int(item.get("month", -1)) == 4:
                april_val = int(item.get("fires", item.get("count", -1)))
                break
        if april_val is None and len(monthly) == 12 and isinstance(monthly[3], (int, float)):
            april_val = int(monthly[3])
    elif isinstance(monthly, dict):
        raw_m = monthly.get("4", monthly.get(4))
        if isinstance(raw_m, dict):
            april_val = int(raw_m.get("fires", raw_m.get("count", -1)))
        elif raw_m is not None:
            april_val = int(raw_m)
    assert april_val == gt["april_count"] == 38, f"April fire count mismatch: {april_val}"

    kpis = summary.get("kpis") or []
    assert len(kpis) == 5, f"Expected exactly 5 locked RACER KPIs, got {len(kpis)}"
    kpis_blob = json.dumps(kpis, ensure_ascii=False).lower()
    for code in ("k03", "k06", "k07", "k09"):
        assert code in kpis_blob, f"Missing KPI code {code.upper()} in kpi_roi_summary.json"
    assert "concentration" in kpis_blob or "fontainebleau" in kpis_blob

    roi_options = summary.get("roi_options") or []
    assert len(roi_options) >= 3, f"Expected >= 3 ROI options (A/B/C), got {len(roi_options)}"
    serialized = json.dumps(summary, ensure_ascii=False)
    for label, pattern in FORBIDDEN_STALE_PATTERNS:
        assert not pattern.search(serialized), f"Forbidden stale number ({label}) in kpi_roi_summary.json"


# ===========================================================================
# GROUP B — M2 Monochrome 2D/3D Map & Talk-to-Data Prototype (F1–F13)
# ===========================================================================


@pytest.mark.tier1
@pytest.mark.browser
def test_f1_real_geospatial_map_seine_et_marne(app_page) -> None:
    """F1: Full-viewport WebGL2 real WGS84 map centered on Seine-et-Marne (77)."""
    page, diagnostics = app_page
    vp = page.viewport_size or {"width": 1280, "height": 720}

    map_box = page.locator('[data-testid="map-container"]').bounding_box()
    assert map_box is not None
    assert map_box["width"] >= 0.85 * vp["width"]
    assert map_box["height"] >= 0.85 * vp["height"]

    canvas_info = page.evaluate(
        """() => {
            const container = document.querySelector('[data-testid="map-container"]');
            const canvas = container ? container.querySelector('canvas') : null;
            const probe = document.createElement('canvas');
            return {
                hasCanvas: !!canvas,
                width: canvas ? canvas.width : 0,
                height: canvas ? canvas.height : 0,
                webgl2: !!probe.getContext('webgl2'),
            };
        }"""
    )
    assert canvas_info["hasCanvas"], "MapLibre <canvas> not mounted inside map-container"
    assert canvas_info["width"] > 0 and canvas_info["height"] > 0
    assert canvas_info["webgl2"], "WebGL2 context unavailable in headless Chromium"

    state = get_app_state(page)
    assert state and state["camera"], "window.__FIREWALL_APP__.getCamera() returned empty"
    cam = normalize_camera(state["camera"])
    assert in_seine_et_marne_bounds(cam["lng"], cam["lat"]), (
        f"Initial camera not in Seine-et-Marne bounds: {cam}"
    )
    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f2_seamless_2d_3d_toggle(app_page) -> None:
    """F2: Single minimal pill toggle switches smoothly between 2D (pitch <= 5) and 3D (pitch >= 35)."""
    page, diagnostics = app_page
    toggle = page.locator('[data-testid="toggle-2d-3d"]')
    toggle.wait_for(state="visible")

    initial_attr = (toggle.get_attribute("data-mode") or "").lower()
    initial_mode = str(get_app_state(page)["mode"]).lower()
    assert initial_attr in {"2d", "3d"}
    assert initial_attr == initial_mode

    # Toggle once
    target_mode = "3d" if initial_mode == "2d" else "2d"
    target_pred = "(cam, mode) => mode === '3d' && cam.pitch >= 35" if target_mode == "3d" else "(cam, mode) => mode === '2d' && cam.pitch <= 5"
    toggle.click()
    cam_flipped = wait_for_camera(page, target_pred, timeout=10000)

    flipped_attr = (toggle.get_attribute("data-mode") or "").lower()
    flipped_state = get_app_state(page)
    flipped_mode = str(flipped_state["mode"]).lower()
    assert flipped_attr != initial_attr, "2D/3D toggle did not change data-mode"
    assert flipped_attr == flipped_mode
    pitch = cam_flipped["pitch"]
    if flipped_mode == "3d":
        assert pitch >= 35.0, f"Expected 3D pitch >= 35°, got {pitch}"
    else:
        assert pitch <= 5.0, f"Expected 2D pitch <= 5°, got {pitch}"

    # Round-trip back to original mode
    back_pred = "(cam, mode) => mode === '2d' && cam.pitch <= 5" if initial_mode == "2d" else "(cam, mode) => mode === '3d' && cam.pitch >= 35"
    toggle.click()
    cam_back = wait_for_camera(page, back_pred, timeout=10000)

    back_attr = (toggle.get_attribute("data-mode") or "").lower()
    back_state = get_app_state(page)
    assert back_attr == initial_attr
    assert str(back_state["mode"]).lower() == initial_mode
    back_pitch = cam_back["pitch"]
    if initial_mode == "2d":
        assert back_pitch <= 5.0, f"Expected 2D pitch <= 5° after round-trip, got {back_pitch}"
    else:
        assert back_pitch >= 35.0, f"Expected 3D pitch >= 35° after round-trip, got {back_pitch}"

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f3_strict_monochrome_bw_aesthetic(app_page) -> None:
    """F3: Obsidian dark background & strict monochrome B&W HUD chrome (zero rainbow clutter)."""
    page, diagnostics = app_page

    styles = page.evaluate(
        """() => {
            const pick = (sel) => {
                const el = document.querySelector(sel);
                if (!el) return null;
                const cs = getComputedStyle(el);
                return {
                    bg: cs.backgroundColor,
                    color: cs.color,
                    border: cs.borderColor,
                };
            };
            return {
                body: pick('body'),
                kpi: pick('[data-testid="kpi-strip"]'),
                talk: pick('[data-testid="talk-input"]'),
                toggle: pick('[data-testid="toggle-2d-3d"]'),
            };
        }"""
    )

    body_bg = _extract_rgb_tuple(styles["body"]["bg"])
    assert body_bg is not None, f"Could not parse body backgroundColor: {styles['body']}"
    assert max(body_bg[:3]) <= 25, f"Body background must be dark obsidian (<=25), got {body_bg}"

    for panel_name in ("kpi", "talk", "toggle"):
        panel = styles[panel_name]
        assert panel is not None, f"Missing HUD element for {panel_name}"
        for prop in ("bg", "color", "border"):
            rgba = _extract_rgb_tuple(panel[prop])
            if rgba and rgba[3] > 0.05:
                spread = max(rgba[:3]) - min(rgba[:3])
                assert spread <= 30, (
                    f"Non-monochrome color detected on {panel_name}.{prop}: {panel[prop]} (spread={spread})"
                )

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f4_progressive_disclosure_uncluttered_hud(app_page) -> None:
    """F4: >= 85% unobstructed map, analytics drawer closed by default, closes on Escape."""
    page, diagnostics = app_page
    vp = page.viewport_size or {"width": 1280, "height": 720}

    map_box = page.locator('[data-testid="map-container"]').bounding_box()
    assert map_box is not None
    coverage = (map_box["width"] * map_box["height"]) / (vp["width"] * vp["height"])
    assert coverage >= 0.85, f"Map coverage {coverage:.2%} < 85%"

    assert is_drawer_closed(page), "Analytics drawer must be closed by default"

    page.locator('[data-testid="drawer-toggle"]').click()
    page.wait_for_timeout(400)
    assert not is_drawer_closed(page), "Analytics drawer did not open on drawer-toggle click"

    page.keyboard.press("Escape")
    page.wait_for_timeout(400)
    assert is_drawer_closed(page), "Analytics drawer did not close on Escape key"

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f5_named_locations_and_flyto(app_page) -> None:
    """F5: Real named Seine-et-Marne locations trigger smooth flyTo to verified WGS84 coords."""
    page, diagnostics = app_page

    resp_tp = submit_talk_query(page, "Zoom sur Trois-Pignons", wait_ms=300)
    cam_tp = wait_for_camera(
        page,
        "(cam) => cam.lng >= 2.40 && cam.lng <= 2.75 && cam.lat >= 48.28 && cam.lat <= 48.48",
        timeout=10000,
    )
    assert 2.40 <= cam_tp["lng"] <= 2.75 and 48.28 <= cam_tp["lat"] <= 48.48, (
        f"Camera did not fly near Trois-Pignons: {cam_tp}"
    )
    assert re.search(r"trois[- ]?pignons|fontainebleau", resp_tp, re.IGNORECASE), (
        f"Response did not reference Trois-Pignons/Fontainebleau: {resp_tp}"
    )

    resp_pr = submit_talk_query(page, "Montre Provins", wait_ms=300)
    cam_pr = wait_for_camera(page, "(cam) => cam.lng > 3.0", timeout=10000)
    assert cam_pr["lng"] > 3.0, f"Camera did not fly east toward Provins/Brie: {cam_pr}"
    assert re.search(r"provins|brie", resp_pr, re.IGNORECASE), (
        f"Response did not reference Provins/Brie: {resp_pr}"
    )

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f6_bdiff_historical_fire_layer_queries(app_page) -> None:
    """F6: BDIFF 2019–2025 historical queries report verified April (38) & hourly (62,9% / 67%) stats."""
    page, diagnostics = app_page

    resp_apr = submit_talk_query(page, "Montre les feux d'avril", wait_ms=700)
    assert re.search(r"\b38\b", resp_apr), f"April response missing verified count 38: {resp_apr}"
    assert re.search(r"34[,.](?:4|39)|17[,.][12]|hors[- ]?saison", resp_apr, re.IGNORECASE), (
        f"April response missing verified April/off-season context (34,4% / 17,2% / hors-saison): {resp_apr}"
    )
    active_filter = get_app_state(page)["filter"]
    assert active_filter is not None and re.search(
        r"avril|april|off|hors|4", json.dumps(active_filter, ensure_ascii=False), re.IGNORECASE
    ), f"Active filter does not reflect April / off-season: {active_filter}"

    resp_hr = submit_talk_query(page, "Quels feux entre 13h et 20h ?", wait_ms=700)
    assert re.search(r"62[,.]9|66[,.]97|67[,.]0|67\s*%|139|148", resp_hr), (
        f"Hourly response missing verified 13h-20h/12h-20h metrics: {resp_hr}"
    )

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f7_july_2026_megafire_footprint_replay(app_page) -> None:
    """F7: July 2026 Trois-Pignons / Faisanderie megafire (1 960 ha) replay & annotation."""
    page, diagnostics = app_page

    resp = submit_talk_query(page, "Affiche le mégafeu juillet 2026", wait_ms=300)
    cam = wait_for_camera(
        page,
        "(cam) => cam.lng >= 2.40 && cam.lng <= 2.80 && cam.lat >= 48.25 && cam.lat <= 48.55",
        timeout=10000,
    )
    assert 2.40 <= cam["lng"] <= 2.80 and 48.25 <= cam["lat"] <= 48.55, (
        f"Megafire query did not focus on Trois-Pignons / Faisanderie: {cam}"
    )
    assert re.search(r"1\s?960", resp), f"Megafire response missing 1 960 ha: {resp}"
    assert re.search(r"hors\s*bdiff|48\s*jours|1\s?000|tourbe|trois[- ]?pignons", resp, re.IGNORECASE), (
        f"Megafire response missing verified context: {resp}"
    )

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f8_mdf_2024_2026_and_idot77_overlay(app_page) -> None:
    """F8: Météo des forêts 2024–2026 volatility (27 Orange / 62 Jaune) & White-Box IDOT-77."""
    page, diagnostics = app_page

    resp = submit_talk_query(page, "Simule un été sec type 2026", wait_ms=700)
    assert re.search(r"\b27\b|\b62\b|\b89\b|\b120\b|\bidot[- ]?77\b|\borange\b", resp, re.IGNORECASE), (
        f"MDF 2026 / IDOT-77 response missing expected verified indicators: {resp}"
    )

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f9_talk_to_data_text_bar_fr_en(app_page) -> None:
    """F9: Talk-to-Data accepts both French and English queries via text bar."""
    page, diagnostics = app_page

    resp_fr = submit_talk_query(page, "Compare Option B et Option C", wait_ms=700)
    assert re.search(r"option\s*c", resp_fr, re.IGNORECASE)
    assert re.search(r"150|250|800|1[,.]07", resp_fr), (
        f"FR ROI comparison response missing Option B/C figures: {resp_fr}"
    )

    resp_en = submit_talk_query(page, "Fly to Nemours", wait_ms=300)
    cam = wait_for_camera(
        page,
        "(cam) => cam.lng >= 2.55 && cam.lng <= 2.85 && cam.lat >= 48.18 && cam.lat <= 48.36",
        timeout=10000,
    )
    assert re.search(r"nemours", resp_en, re.IGNORECASE), f"EN query response missing Nemours: {resp_en}"
    assert 2.55 <= cam["lng"] <= 2.85 and 48.18 <= cam["lat"] <= 48.36, (
        f"EN 'Fly to Nemours' did not move camera near Nemours: {cam}"
    )

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f10_talk_to_data_voice_input_control(app_page) -> None:
    """F10: Voice input microphone button is visible, accessible, and clickable without errors."""
    page, diagnostics = app_page

    mic = page.locator('[data-testid="talk-mic"]')
    mic.wait_for(state="visible")
    aria = (mic.get_attribute("aria-label") or "").strip()
    title = (mic.get_attribute("title") or "").strip()
    assert aria or title, "Voice mic button must expose an accessible aria-label or title"

    mic.click()
    page.wait_for_timeout(400)
    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f11_deployable_animated_3d_units(app_page) -> None:
    """F11: All 6 unit types (pompiers, camions CCF, police, hélicoptère, agriculteurs, Pyronear) deploy cleanly."""
    page, diagnostics = app_page

    required_categories = [
        ("pompiers", r"pompier|firefighter|squad", "Déploie des pompiers à Fontainebleau"),
        ("camions CCF", r"camion|ccf|giff|truck", "Déploie un camion CCF pompier à Fontainebleau"),
        ("police", r"police|gendarmerie|patrol", "Déploie la police à Fontainebleau"),
        ("hélicoptère", r"h[eé]lico|dragon|heli", "Déploie l'hélicoptère Dragon 77 à Fontainebleau"),
        ("agriculteurs", r"agricult|farmer|tractor|citerne", "Mobilise les agriculteurs citerne à Provins"),
        ("Pyronear", r"pyronear|tour|tower|camera", "Active les tours Pyronear à Fontainebleau"),
    ]

    def _click_hitl_if_visible() -> None:
        deploy_btn = page.locator('[data-testid="hitl-deploy-btn"]')
        if deploy_btn.is_visible() and deploy_btn.is_enabled():
            deploy_btn.click()
            page.wait_for_timeout(600)

    submit_talk_query(
        page,
        "Déploie pompiers, camions, police, hélicoptère, agriculteurs et tours Pyronear à Fontainebleau",
        wait_ms=700,
    )
    _click_hitl_if_visible()

    # Send targeted follow-up deployments for any missing unit category
    units = get_app_state(page)["units"]
    joined = " ".join(_extract_unit_type_tokens(units))
    for _cat_name, pat, followup_query in required_categories:
        if not re.search(pat, joined):
            submit_talk_query(page, followup_query, wait_ms=600)
            _click_hitl_if_visible()
            units = get_app_state(page)["units"]
            joined = " ".join(_extract_unit_type_tokens(units))

    counter = page.locator('[data-testid="unit-counter"]')
    count_attr = int(counter.get_attribute("data-count") or "0")
    units = get_app_state(page)["units"]
    assert count_attr >= 6, f"Expected >= 6 deployed units covering all 6 types, got data-count={count_attr}"
    assert len(units) >= 6, f"Expected >= 6 units in getDeployedUnits(), got {len(units)}"

    # Verify ALL 6 recognizable unit categories are present
    tokens = _extract_unit_type_tokens(units)
    joined = " ".join(tokens)
    matched_categories = [
        name for name, pat, _ in required_categories if re.search(pat, joined)
    ]
    missing_categories = [
        name for name, pat, _ in required_categories if not re.search(pat, joined)
    ]
    assert len(matched_categories) == 6, (
        f"Expected all 6 unit categories deployed, missing {missing_categories}; tokens={tokens}"
    )

    units_with_coords = 0
    for u in units:
        assert isinstance(u, dict), f"Deployed unit entry must be a dict with coordinates, got: {u!r}"
        coords = u.get("coords") or u.get("position") or u.get("center")
        lng = u.get("lng", u.get("lon"))
        lat = u.get("lat")
        if isinstance(coords, (list, tuple)) and len(coords) >= 2:
            if lng is None:
                lng = coords[0]
            if lat is None:
                lat = coords[1]
        elif isinstance(coords, dict):
            if lng is None:
                lng = coords.get("lng", coords.get("lon"))
            if lat is None:
                lat = coords.get("lat")
        assert lng is not None and lat is not None, (
            f"Deployed unit missing WGS84 coordinates (lng/lat): {u}"
        )
        assert in_seine_et_marne_bounds(float(lng), float(lat)), (
            f"Deployed unit outside Seine-et-Marne bounds: {u}"
        )
        units_with_coords += 1

    assert units_with_coords >= 6, f"Expected >= 6 units with valid coordinates, got {units_with_coords}"

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f12_whitebox_proposals_and_hitl_gate(app_page) -> None:
    """F12: White-Box proposal shows SPV cost & requires explicit HITL click before deploying."""
    page, diagnostics = app_page

    counter = page.locator('[data-testid="unit-counter"]')
    assert int(counter.get_attribute("data-count") or "0") == 0
    assert len(get_app_state(page)["units"]) == 0

    resp = submit_talk_query(page, "Que proposes-tu pour Fontainebleau ?", wait_ms=700)
    assert re.search(r"8[,.]77|13[,.]21|€|spv|option\s*c", resp, re.IGNORECASE), (
        f"Proposal missing SPV cost / Option C citation: {resp}"
    )
    deploy_btn = page.locator('[data-testid="hitl-deploy-btn"]')
    deploy_btn.wait_for(state="visible")

    # HITL invariant: zero units deployed prior to operator approval
    assert len(get_app_state(page)["units"]) == 0, "Units deployed without HITL confirmation!"
    assert int(counter.get_attribute("data-count") or "0") == 0

    deploy_btn.click()
    page.wait_for_timeout(700)
    assert len(get_app_state(page)["units"]) > 0, "HITL click did not deploy units"
    assert int(counter.get_attribute("data-count") or "0") > 0

    diagnostics.assert_clean()


@pytest.mark.tier1
@pytest.mark.browser
def test_f13_kpi_strip_and_collapsible_roi_drawer(app_page) -> None:
    """F13: Top-right 5-KPI RACER strip and collapsible ROI Option A/B/C drawer."""
    page, diagnostics = app_page

    kpi_strip = page.locator('[data-testid="kpi-strip"]')
    kpi_strip.wait_for(state="visible")
    kpi_text = normalize_text(kpi_strip.inner_text())
    for token in ("K03", "K06", "K07", "K09"):
        assert token in kpi_text, f"KPI strip missing {token}: {kpi_text}"
    assert re.search(r"71[,.][59]|72[,.]0|concentration|fontainebleau", kpi_text, re.IGNORECASE), (
        f"KPI strip missing 5th KPI (Concentration Fontainebleau): {kpi_text}"
    )

    toggle = page.locator('[data-testid="drawer-toggle"]')
    toggle.click()
    page.wait_for_timeout(450)
    assert not is_drawer_closed(page), "Analytics drawer failed to open"

    drawer_text = normalize_text(page.locator('[data-testid="analytics-drawer"]').inner_text())
    assert re.search(r"150", drawer_text) and re.search(r"250", drawer_text), (
        f"Drawer missing Option C ROI range (150–250 k€): {drawer_text[:400]}"
    )
    assert re.search(r"800|1[,.]07", drawer_text), (
        f"Drawer missing Option B comparison cost (800 k€ / 1,07 M€): {drawer_text[:400]}"
    )

    toggle.click()
    page.wait_for_timeout(400)
    assert is_drawer_closed(page), "Analytics drawer did not close on second toggle click"

    diagnostics.assert_clean()


# ===========================================================================
# GROUP C — M3 Soutenance Dossier « Étapes 1 à 8 » (F14–F21)
# ===========================================================================


@pytest.mark.tier1
@pytest.mark.dossier
def test_f14_dossier_etape1_comprendre_donnees(raw_ground_truth: dict[str, Any]) -> None:
    """F14: Étape 1 — Comprendre les données (sources, 507 INSEE match, 5 blind spots)."""
    raw_text = _load_dossier_raw()
    section_raw, text = _extract_etape_section(raw_text, 1)
    assert re.search(r"\|[\s:-]*-{3,}[\s:-]*\|", section_raw), (
        "Étape 1 must contain a Markdown GFM table (source audit)"
    )
    for pat in (
        r"BDIFF",
        r"M[eé]t[eé]o des for[eê]ts",
        rf"\b{raw_ground_truth['communes_count']}\b",
        r"100\s*%",
        r"IGN",
        r"52[,.](?:5|49)\s*%",
        r"\b0\s*%",
        r"peuplement",
        r"agricole",
        r"2026",
    ):
        assert re.search(pat, text, re.IGNORECASE), f"Étape 1 missing expected pattern: {pat}"


@pytest.mark.tier1
@pytest.mark.dossier
def test_f15_dossier_etape2_eda1_brute(raw_ground_truth: dict[str, Any]) -> None:
    """F15: Étape 2 — EDA 1 Brute (verified BDIFF 2019–2025 & MDF 2024–2026 raw tables)."""
    gt = raw_ground_truth
    raw_text = _load_dossier_raw()
    section_raw, text = _extract_etape_section(raw_text, 2)
    assert re.search(r"\|[\s:-]*-{3,}[\s:-]*\|", section_raw), (
        "Étape 2 must contain a Markdown GFM table (EDA 1 raw figures)"
    )
    for pat in (
        rf"\b{gt['bdiff_count']}\b",
        r"52[,.]91",
        r"93[,.]2",
        r"\b120\b",
        r"\b98\b",
        r"\b21\b",
        r"\b42\b",
        r"\b62\b",
        r"\b27\b",
    ):
        assert re.search(pat, text, re.IGNORECASE), f"Étape 2 missing verified EDA 1 figure: {pat}"


@pytest.mark.tier1
@pytest.mark.dossier
def test_f16_dossier_etape3_problematique_smart() -> None:
    """F16: Étape 3 — Problématique SMART (dual territory, March–October, 89 dry days, GQM)."""
    raw_text = _load_dossier_raw()
    _section_raw, text = _extract_etape_section(raw_text, 3)
    for pat in (
        r"\bSMART\b",
        r"Fontainebleau",
        r"Reste\s*(?:du\s*)?77",
        r"mars.{0,80}octobre",
        r"\b89\b",
        r"\bGQM\b",
        r"Option\s*A",
        r"Option\s*B",
        r"Option\s*C",
    ):
        assert re.search(pat, text, re.IGNORECASE), f"Étape 3 missing SMART/GQM element: {pat}"


@pytest.mark.tier1
@pytest.mark.dossier
def test_f17_dossier_etape4_eda2_ciblee(raw_ground_truth: dict[str, Any]) -> None:
    """F17: Étape 4 — EDA 2 Ciblée (hourly, off-season April, 2024–2025 MDF matrix, territorial split)."""
    raw_text = _load_dossier_raw()
    _section_raw, text = _extract_etape_section(raw_text, 4)
    for pat in (
        r"62[,.]9",
        r"66[,.]97|67[,.]0|67\s*%",
        r"90[,.](?:25|3)",
        r"34[,.](?:4|39)",
        r"\b38\b.{0,120}avril|avril.{0,120}\b38\b",
        r"\b0\s*%.{0,120}orange|orange.{0,120}\b0\s*%",
        r"20(?:[,.]0)?\s*%",
        r"10[,.]7",
        r"71[,.][59]|72[,.]0",
        r"60[,.][89]",
        r"\+6[145]",
    ):
        assert re.search(pat, text, re.IGNORECASE), f"Étape 4 missing verified EDA 2 figure: {pat}"


@pytest.mark.tier1
@pytest.mark.dossier
def test_f18_dossier_etape5_rupture_2026_benchmark() -> None:
    """F18: Étape 5 — Étude ouverte, rupture juillet 2026 (1 960 ha), Pyronear & 5-country benchmark."""
    raw_text = _load_dossier_raw()
    _section_raw, text = _extract_etape_section(raw_text, 5)
    for pat in (
        r"1[\s]?960\s*ha",
        r"Trois[- ]Pignons",
        r"Faisanderie",
        r"1[\s]?000\s*(?:sapeurs[- ]?)?pompiers",
        r"\b104\b.{0,80}agricult|agricult.{0,80}\b104\b",
        r"48\s*jours|29\s*ao[uû]t",
        r"11\s*jours|5.{0,30}15\s*juillet",
        r"Pyronear",
        r"20\s*min",
        r"Brandebourg|FireWatch",
        r"Australie|AFDRS",
        r"Portugal|AGIF|Aldeia",
        r"Californie|ALERTCalifornia",
        r"Canada|SOPFEU",
    ):
        assert re.search(pat, text, re.IGNORECASE), f"Étape 5 missing rupture/benchmark element: {pat}"


@pytest.mark.tier1
@pytest.mark.dossier
def test_f19_dossier_etape6_5_kpis_racer() -> None:
    """F19: Étape 6 — 5 KPIs RACER verrouillés + audit RACER + garde-fous éthiques."""
    raw_text = _load_dossier_raw()
    _section_raw, text = _extract_etape_section(raw_text, 6)
    for pat in (
        r"\bK03\b",
        r"\bK06\b",
        r"\bK07\b",
        r"\bK09\b",
        r"TCI[\\_\-\s]?10",
        r"Concentration",
        r"\bRACER\b",
        r"Goodhart|stigmatisation",
    ):
        assert re.search(pat, text, re.IGNORECASE), f"Étape 6 missing KPI/RACER/ethics item: {pat}"


@pytest.mark.tier1
@pytest.mark.dossier
def test_f20_dossier_etape7_roi_casdis() -> None:
    """F20: Étape 7 — ROI sourcé CASDIS (Arrêté SPV 29 sept. 2026, agriculteurs, Option A/B/C, co-financements)."""
    raw_text = _load_dossier_raw()
    _section_raw, text = _extract_etape_section(raw_text, 7)
    for pat in (
        r"29\s*sept",
        r"8[,.]77",
        r"13[,.]21",
        r"70[\s]?000",
        r"50\s*€",
        r"240.{0,40}320|Option\s*A",
        r"800|1[,.]07",
        r"-65|65\s*%|150.{0,40}250",
        r"FEADER|Cr[eé]dit\s*Agricole|Fonds\s*Vert",
    ):
        assert re.search(pat, text, re.IGNORECASE), f"Étape 7 missing sourced ROI item: {pat}"


@pytest.mark.tier1
@pytest.mark.dossier
def test_f21_dossier_etape8_solution_architecture_oral() -> None:
    """F21: Étape 8 — Solution 2D/3D Talk-to-Data, 6-Agent World Model, S1–S10, roadmap & discours oral."""
    raw_text = _load_dossier_raw()
    _section_raw, text = _extract_etape_section(raw_text, 8)

    has_6_agents = bool(re.search(r"6\s*agents?|agents?\s*1\s*[–à-]\s*6", text, re.IGNORECASE))
    has_world_model = bool(re.search(r"World\s*Model", text, re.IGNORECASE))
    agent_roles = (
        r"Sentinelle",
        r"Cartographe",
        r"Pr[eé]dicteur",
        r"Simulateur",
        r"Arbitre",
        r"Auditeur",
    )
    matched_roles = sum(1 for p in agent_roles if re.search(p, text, re.IGNORECASE))
    assert has_6_agents or (has_world_model and matched_roles >= 3), (
        f"Étape 8 missing 6-Agent World Model architecture (6 agents={has_6_agents}, "
        f"world_model={has_world_model}, matched_roles={matched_roles}/6)"
    )

    for pat in (
        r"Talk[- ]to[- ]Data",
        r"\bS1\b.{0,120}\bS10\b|\bS10\b",
        r"2027.{0,40}2030|2027",
        r"11\s*d[eé]cembre\s*2026",
        r"SDIS\s*77",
        r"HETIC",
        r"Groupe\s*8",
        r"jury|Q&A|questions",
    ):
        assert re.search(pat, text, re.IGNORECASE), f"Étape 8 missing architecture/oral item: {pat}"
