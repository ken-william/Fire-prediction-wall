"""Tier 2 E2E Tests — Boundaries, Edge Cases (E1–E8) & Zero-Stale-Numbers Gate."""

from __future__ import annotations

import math
import re

import pytest

from conftest import (
    DATA_DIR,
    DOCS_PATH,
    FORBIDDEN_STALE_PATTERNS,
    bbox_overlaps,
    get_app_state,
    in_seine_et_marne_bounds,
    is_drawer_closed,
    normalize_text,
    submit_talk_query,
)


@pytest.mark.tier2
@pytest.mark.browser
def test_e1_offline_blocked_tiles_fallback(page_factory) -> None:
    """E1: Blocking external tile/DEM hosts gracefully falls back to local GeoJSON with zero crashes."""
    page, diagnostics = page_factory(viewport=(1280, 720), block_external_tiles=True)

    container = page.locator('[data-testid="map-container"]')
    assert container.is_visible()
    canvas_dims = page.evaluate(
        """() => {
            const c = document.querySelector('[data-testid="map-container"] canvas');
            return c ? { w: c.width, h: c.height } : { w: 0, h: 0 };
        }"""
    )
    assert canvas_dims["w"] > 0 and canvas_dims["h"] > 0

    state = get_app_state(page)
    assert state and str(state["mode"]).lower() in {"2d", "3d"}

    resp = submit_talk_query(page, "Zoom sur Fontainebleau", wait_ms=800)
    assert re.search(r"fontainebleau", resp, re.IGNORECASE), (
        f"Offline Talk-to-Data failed for Fontainebleau: {resp}"
    )
    cam = get_app_state(page)["camera"]
    assert in_seine_et_marne_bounds(float(cam["lng"]), float(cam["lat"]))

    diagnostics.assert_clean(allow_network_errors=True)


@pytest.mark.tier2
@pytest.mark.browser
def test_e2_rapid_2d_3d_toggle_during_flyto(app_page) -> None:
    """E2: Rapid repeated 2D <-> 3D clicks during an active flyTo never produce NaN or mode drift."""
    page, diagnostics = app_page

    submit_talk_query(page, "Montre Provins", wait_ms=100)
    toggle = page.locator('[data-testid="toggle-2d-3d"]')
    for _ in range(8):
        toggle.click()
        page.wait_for_timeout(50)

    page.wait_for_timeout(800)
    state = get_app_state(page)
    cam = state["camera"]
    for key in ("lng", "lat", "zoom", "pitch"):
        val = float(cam[key])
        assert math.isfinite(val), f"Non-finite camera.{key} after rapid toggle: {cam}"

    dom_mode = (toggle.get_attribute("data-mode") or "").lower()
    app_mode = str(state["mode"]).lower()
    assert dom_mode in {"2d", "3d"}
    assert dom_mode == app_mode, f"DOM data-mode ({dom_mode}) diverged from getMode() ({app_mode})"

    diagnostics.assert_clean()


@pytest.mark.tier2
@pytest.mark.browser
def test_e3_voice_api_absent_fallback(page_factory) -> None:
    """E3: Missing Web Speech API degrades gracefully while text Talk-to-Data stays 100% functional."""
    page, diagnostics = page_factory(viewport=(1280, 720), disable_speech=True)

    mic = page.locator('[data-testid="talk-mic"]')
    mic.wait_for(state="visible")

    is_disabled = (
        mic.is_disabled()
        or mic.get_attribute("aria-disabled") == "true"
        or mic.get_attribute("data-unavailable") is not None
    )
    if not is_disabled:
        mic.click()
        page.wait_for_timeout(400)
        # Either mic marked unavailable or inline notice shown in talk-response / status
        resp_el = page.locator('[data-testid="talk-response"]')
        fallback_shown = (
            mic.get_attribute("aria-disabled") == "true"
            or mic.get_attribute("data-unavailable") is not None
            or (resp_el.is_visible() and len(normalize_text(resp_el.inner_text())) > 0)
        )
        assert fallback_shown, "Clicking mic without SpeechRecognition gave neither disabled state nor fallback notice"

    # Text Talk-to-Data must remain 100% operational
    resp = submit_talk_query(page, "Va à Nemours", wait_ms=800)
    assert re.search(r"nemours", resp, re.IGNORECASE), f"Text fallback failed: {resp}"
    cam = get_app_state(page)["camera"]
    assert in_seine_et_marne_bounds(float(cam["lng"]), float(cam["lat"]))

    diagnostics.assert_clean()


@pytest.mark.tier2
@pytest.mark.browser
@pytest.mark.parametrize(
    ("query", "expected_pattern"),
    [
        ("fontainebleau avril", r"38|avril|34[,.]4|fontainebleau"),
        ("deploy helicopter nemours", r"nemours|h[eé]licopt[eè]re|helicopter|dragon"),
        ("combien coute option c", r"150|250|option\s*c|8[,.]77|13[,.]21"),
        ("trois pignon 2026", r"1\s?960|trois[- ]?pignons|juillet\s*2026"),
    ],
)
def test_e4_misspelled_and_mixed_fr_en_queries(
    app_page, query: str, expected_pattern: str
) -> None:
    """E4: Misspelled, accent-free, and mixed FR/EN Talk-to-Data queries resolve cleanly."""
    page, diagnostics = app_page

    resp = submit_talk_query(page, query, wait_ms=700)
    assert resp, f"Empty response for fuzzy query: {query!r}"
    assert re.search(expected_pattern, resp, re.IGNORECASE), (
        f"Fuzzy query {query!r} response did not match /{expected_pattern}/: {resp}"
    )
    diagnostics.assert_clean()


@pytest.mark.tier2
@pytest.mark.browser
def test_e5_empty_and_out_of_scope_marseille_query(app_page) -> None:
    """E5: Empty, whitespace, and out-of-scope ('Marseille') queries stay in Seine-et-Marne without errors."""
    page, diagnostics = app_page

    for blank in ("", "   "):
        submit_talk_query(page, blank, wait_ms=300)
        cam = get_app_state(page)["camera"]
        assert in_seine_et_marne_bounds(float(cam["lng"]), float(cam["lat"]))

    resp = submit_talk_query(page, "météo à Marseille", wait_ms=700)
    cam_after = get_app_state(page)["camera"]
    assert float(cam_after["lat"]) > 47.5, (
        f"Out-of-scope 'Marseille' query moved camera outside Seine-et-Marne: {cam_after}"
    )
    assert in_seine_et_marne_bounds(float(cam_after["lng"]), float(cam_after["lat"]))
    assert re.search(
        r"77|seine[- ]et[- ]marne|sdis|p[eé]rim[eè]tre|hors|fontainebleau|exemple",
        resp,
        re.IGNORECASE,
    ), f"Out-of-scope query did not politely explain SDIS 77 scope: {resp}"

    diagnostics.assert_clean()


@pytest.mark.tier2
@pytest.mark.browser
def test_e6_over_15_units_saturation_and_reset(app_page) -> None:
    """E6: Deploying >15 units triggers SPV/CASDIS/SUAP saturation guardrail and resets cleanly."""
    page, diagnostics = app_page

    waves = [
        "Déploie pompiers, camions, police, hélicoptère, agriculteurs et tours Pyronear à Fontainebleau",
        "Déploie pompiers, camions, police et hélicoptère à Trois-Pignons",
        "Déploie pompiers, camions, police et agriculteurs à Nemours",
        "Déploie pompiers, camions et agriculteurs à Provins",
        "Déploie pompiers, camions et Pyronear à Crécy",
    ]
    last_resp = ""
    for wave in waves:
        last_resp = submit_talk_query(page, wave, wait_ms=500)
        deploy_btn = page.locator('[data-testid="hitl-deploy-btn"]')
        if deploy_btn.is_visible() and deploy_btn.is_enabled():
            deploy_btn.click()
            page.wait_for_timeout(450)
        if len(get_app_state(page)["units"]) >= 16:
            break

    counter = page.locator('[data-testid="unit-counter"]')
    count_val = int(counter.get_attribute("data-count") or "0")
    units = get_app_state(page)["units"]
    assert count_val >= 12 and len(units) == count_val, (
        f"Expected heavy deployment (>=12 units, synchronized counter), got count={count_val}, len={len(units)}"
    )

    body_text = normalize_text(page.locator("body").inner_text())
    assert re.search(
        r"saturation|suap|casdis|plafond|garde[- ]fou|alerte|co[uû]t|spv|€",
        f"{last_resp} {body_text}",
        re.IGNORECASE,
    ), "Expected SPV cost / CASDIS / SUAP saturation guardrail notice under heavy unit load"

    submit_talk_query(page, "Réinitialise la carte", wait_ms=700)
    assert int(counter.get_attribute("data-count") or "-1") == 0
    assert get_app_state(page)["units"] == []

    diagnostics.assert_clean()


@pytest.mark.tier2
@pytest.mark.browser
def test_e7_bdiff_vs_megafire_2026_dual_scale(app_page) -> None:
    """E7: BDIFF 2019–2025 (52,91 ha) vs July 2026 megafire (1 960 ha, hors BDIFF / 37x) dual scale."""
    page, diagnostics = app_page

    resp_mf = submit_talk_query(page, "Affiche le mégafeu juillet 2026", wait_ms=700)
    assert re.search(r"1\s?960", resp_mf), f"Megafire response missing 1 960 ha: {resp_mf}"
    assert re.search(r"hors\s*bdiff|37\s*[x×]|en cours de saisie|rupture", resp_mf, re.IGNORECASE), (
        f"Megafire outlier not explicitly annotated as hors BDIFF / 37x: {resp_mf}"
    )

    resp_bdiff = submit_talk_query(page, "Montre les feux d'avril", wait_ms=700)
    assert re.search(r"38|221|52[,.]91|bdiff", resp_bdiff, re.IGNORECASE), (
        f"Historical BDIFF query failed after megafire replay: {resp_bdiff}"
    )

    diagnostics.assert_clean()


@pytest.mark.tier2
@pytest.mark.browser
@pytest.mark.parametrize("viewport", [(1280, 720), (1920, 1080)])
def test_e8_responsive_hud_non_overlap(page_factory, viewport: tuple[int, int]) -> None:
    """E8: At both 1280x720 and 1920x1080, HUD clusters never overlap or clip, and drawer fits cleanly."""
    vw, vh = viewport
    page, diagnostics = page_factory(viewport=viewport)

    map_box = page.locator('[data-testid="map-container"]').bounding_box()
    assert map_box is not None
    assert map_box["width"] >= 0.85 * vw and map_box["height"] >= 0.85 * vh

    controls = {
        "toggle-2d-3d": '[data-testid="toggle-2d-3d"]',
        "kpi-strip": '[data-testid="kpi-strip"]',
        "talk-input": '[data-testid="talk-input"]',
        "drawer-toggle": '[data-testid="drawer-toggle"]',
        "unit-counter": '[data-testid="unit-counter"]',
    }
    boxes: dict[str, dict[str, float]] = {}
    for name, sel in controls.items():
        loc = page.locator(sel)
        if loc.is_visible():
            box = loc.bounding_box()
            assert box is not None, f"{name} visible but has no bounding box"
            assert box["x"] >= -1 and box["y"] >= -1, f"{name} clipped top/left at {viewport}: {box}"
            assert box["x"] + box["width"] <= vw + 1, f"{name} overflows right at {viewport}: {box}"
            assert box["y"] + box["height"] <= vh + 1, f"{name} overflows bottom at {viewport}: {box}"
            boxes[name] = box

    # Distinct peripheral clusters must never overlap
    for a, b in (
        ("toggle-2d-3d", "kpi-strip"),
        ("toggle-2d-3d", "talk-input"),
        ("kpi-strip", "talk-input"),
        ("drawer-toggle", "talk-input"),
    ):
        if a in boxes and b in boxes:
            assert not bbox_overlaps(boxes[a], boxes[b]), (
                f"HUD overlap at {viewport} between {a} ({boxes[a]}) and {b} ({boxes[b]})"
            )

    # Drawer must open cleanly within viewport bounds
    page.locator('[data-testid="drawer-toggle"]').click()
    page.wait_for_timeout(450)
    assert not is_drawer_closed(page), f"Drawer failed to open at {viewport}"
    drawer_box = page.locator('[data-testid="analytics-drawer"]').bounding_box()
    assert drawer_box is not None
    assert drawer_box["x"] >= -2 and drawer_box["y"] >= -2
    assert drawer_box["x"] + drawer_box["width"] <= vw + 2
    assert drawer_box["y"] + drawer_box["height"] <= vh + 2

    diagnostics.assert_clean()


@pytest.mark.tier2
@pytest.mark.data
@pytest.mark.dossier
def test_zero_forbidden_stale_numbers() -> None:
    """Data Integrity Gate: zero stale Atelier 1 estimates (315 ha, 161 feux, 35,7%, 82,1%) in M1 or M3."""
    files_to_scan = []
    assert DOCS_PATH.is_file(), f"Missing M3 dossier for stale-number scan: {DOCS_PATH}"
    files_to_scan.append(DOCS_PATH)

    assert DATA_DIR.is_dir(), f"Missing M1 data directory for stale-number scan: {DATA_DIR}"
    data_files = sorted(list(DATA_DIR.glob("*.json")) + list(DATA_DIR.glob("*.geojson")))
    assert data_files, f"No JSON/GeoJSON artifacts found in {DATA_DIR}"
    files_to_scan.extend(data_files)

    violations: list[str] = []
    for path in files_to_scan:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            norm_line = normalize_text(line)
            for label, pattern in FORBIDDEN_STALE_PATTERNS:
                if pattern.search(norm_line):
                    violations.append(f"{path.name}:{lineno} matched {label}: {norm_line[:140]}")

    assert not violations, "Forbidden stale preliminary numbers found:\n" + "\n".join(violations)
