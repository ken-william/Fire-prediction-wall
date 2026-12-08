"""Tier 3 E2E Tests — Cross-Feature Pairwise Interaction Workflows."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import pytest

from conftest import (
    get_app_state,
    in_seine_et_marne_bounds,
    is_drawer_closed,
    normalize_text,
    submit_talk_query,
)


def _units_blob(units: list[Any]) -> str:
    return json.dumps(units, ensure_ascii=False).lower()


@pytest.mark.tier3
@pytest.mark.browser
def test_t3_trois_pignons_3d_megafire_full_deployment_hitl(app_page) -> None:
    """F2 + F5 + F7 + F9 + F11 + F12: Fly to Trois-Pignons, 3D megafire, multi-unit HITL deployment."""
    page, diagnostics = app_page

    resp_mf = submit_talk_query(
        page,
        "Zoom sur Trois-Pignons et affiche le mégafeu juillet 2026",
        wait_ms=900,
    )
    cam = get_app_state(page)["camera"]
    assert 2.45 <= float(cam["lng"]) <= 2.75 and 48.30 <= float(cam["lat"]) <= 48.46, (
        f"Camera not centered on Trois-Pignons: {cam}"
    )
    assert re.search(r"1\s?960", resp_mf), f"Missing 1 960 ha in megafire response: {resp_mf}"

    # Switch to 3D mode if currently in 2D
    toggle = page.locator('[data-testid="toggle-2d-3d"]')
    if (toggle.get_attribute("data-mode") or "").lower() != "3d":
        toggle.click()
        page.wait_for_timeout(800)

    state_3d = get_app_state(page)
    assert (toggle.get_attribute("data-mode") or "").lower() == "3d"
    assert float(state_3d["camera"]["pitch"]) >= 40.0, (
        f"Expected 3D pitch >= 40°, got {state_3d['camera']['pitch']}"
    )

    resp_dep = submit_talk_query(
        page,
        "Déploie pompiers, camions pompiers, police et hélicoptère à Trois-Pignons",
        wait_ms=700,
    )
    assert resp_dep, "Expected White-Box tactical proposal text"
    deploy_btn = page.locator('[data-testid="hitl-deploy-btn"]')
    deploy_btn.wait_for(state="visible")
    assert deploy_btn.is_enabled()

    deploy_btn.click()
    page.wait_for_timeout(800)

    counter_val = int(page.locator('[data-testid="unit-counter"]').get_attribute("data-count") or "0")
    state_after = get_app_state(page)
    units = state_after["units"]
    assert counter_val >= 4, f"Expected >= 4 deployed units, got data-count={counter_val}"
    assert len(units) >= 4, f"Expected >= 4 units in getDeployedUnits(), got {len(units)}"

    blob = _units_blob(units)
    for cat_pat in (
        r"pompier|firefighter|squad",
        r"camion|ccf|giff|truck",
        r"police|gendarmerie|patrol",
        r"h[eé]lico|dragon|heli",
    ):
        assert re.search(cat_pat, blob), f"Missing deployed unit category /{cat_pat}/ in {blob}"

    cam_after = state_after["camera"]
    assert in_seine_et_marne_bounds(float(cam_after["lng"]), float(cam_after["lat"]))
    assert 2.40 <= float(cam_after["lng"]) <= 2.80

    diagnostics.assert_clean()


@pytest.mark.tier3
@pytest.mark.browser
def test_t3_april_filter_kpi_drawer_roi_arbitrage(app_page) -> None:
    """F4 + F6 + F9 + F13 + F19 + F20: April filter persists across KPI/ROI drawer open & Escape close."""
    page, diagnostics = app_page

    resp = submit_talk_query(page, "Montre les feux d'avril", wait_ms=700)
    assert "38" in resp and re.search(r"34[,.](?:4|39)", resp), (
        f"April filter response missing 38 / 34,4%: {resp}"
    )
    filter_before = get_app_state(page)["filter"]
    assert filter_before is not None

    assert is_drawer_closed(page), "Analytics drawer must start closed"
    page.locator('[data-testid="drawer-toggle"]').click()
    page.wait_for_timeout(450)
    assert not is_drawer_closed(page), "Analytics drawer failed to open"

    drawer_text = normalize_text(page.locator('[data-testid="analytics-drawer"]').inner_text())
    for kpi_code in ("K03", "K06", "K07", "K09"):
        assert kpi_code in drawer_text, f"Drawer missing {kpi_code}"
    assert re.search(r"concentration|71[,.][59]|72[,.]0", drawer_text, re.IGNORECASE)
    assert re.search(r"150", drawer_text) and re.search(r"250", drawer_text)
    assert re.search(r"800|1[,.]07", drawer_text)

    page.keyboard.press("Escape")
    page.wait_for_timeout(400)
    assert is_drawer_closed(page), "Analytics drawer did not close on Escape"
    assert get_app_state(page)["filter"] == filter_before, (
        "Active April filter was lost after closing analytics drawer"
    )

    diagnostics.assert_clean()


@pytest.mark.tier3
@pytest.mark.browser
def test_t3_brie_farmers_deployment_and_cost_update(app_page) -> None:
    """F5 + F9 + F11 + F12 + F20: Fly east to Provins/Brie, mobilize farmers, verify sourced cost."""
    page, diagnostics = app_page

    counter = page.locator('[data-testid="unit-counter"]')
    assert int(counter.get_attribute("data-count") or "0") == 0

    resp = submit_talk_query(
        page,
        "Va à Provins et mobilise les agriculteurs en Brie",
        wait_ms=900,
    )
    cam = get_app_state(page)["camera"]
    assert float(cam["lng"]) >= 2.95, f"Camera did not fly east to Brie/Provins: {cam}"

    deploy_btn = page.locator('[data-testid="hitl-deploy-btn"]')
    if deploy_btn.is_visible():
        deploy_btn.click()
        page.wait_for_timeout(700)

    count_after = int(counter.get_attribute("data-count") or "0")
    units = get_app_state(page)["units"]
    assert count_after >= 1 and len(units) >= 1
    assert re.search(r"agricult|farmer|tractor|citerne", _units_blob(units)), (
        f"Expected farmer/agriculteur unit in deployed units: {units}"
    )
    assert re.search(r"50\s*€|70\s?000|8[,.]77|13[,.]21|€", resp), (
        f"Expected sourced cost citation (50 €/h or SPV €) in response: {resp}"
    )

    diagnostics.assert_clean()


@pytest.mark.tier3
@pytest.mark.browser
def test_t3_pyronear_and_2d_3d_toggle_persistence(app_page) -> None:
    """F2 + F9 + F11 + E2: Pyronear towers persist intact across 2D -> 3D -> 2D -> 3D toggles."""
    page, diagnostics = app_page

    submit_talk_query(page, "Active les tours Pyronear à Fontainebleau", wait_ms=700)
    deploy_btn = page.locator('[data-testid="hitl-deploy-btn"]')
    if deploy_btn.is_visible():
        deploy_btn.click()
        page.wait_for_timeout(600)

    units_before = get_app_state(page)["units"]
    count_before = len(units_before)
    assert count_before >= 1, "Expected at least 1 Pyronear unit deployed"
    assert re.search(r"pyronear|tour|tower|camera", _units_blob(units_before)), (
        f"Expected Pyronear unit in deployed list: {units_before}"
    )

    toggle = page.locator('[data-testid="toggle-2d-3d"]')
    # Start from 2D if not already, then toggle 3 times: 2d -> 3d -> 2d -> 3d
    if (toggle.get_attribute("data-mode") or "").lower() == "3d":
        toggle.click()
        page.wait_for_timeout(450)

    for _ in range(3):
        toggle.click()
        page.wait_for_timeout(450)

    state_after = get_app_state(page)
    assert str(state_after["mode"]).lower() == "3d"
    assert len(state_after["units"]) == count_before, (
        f"Pyronear units lost across 2D/3D toggles: before={count_before}, after={len(state_after['units'])}"
    )
    for k in ("lng", "lat", "zoom", "pitch"):
        assert math.isfinite(float(state_after["camera"][k]))

    diagnostics.assert_clean()


@pytest.mark.tier3
@pytest.mark.browser
def test_t3_saturation_guardrail_and_clean_reset(app_page) -> None:
    """F9 + F11 + F12 + E6: Heavy multi-wave deployment synchronizes counter and resets cleanly."""
    page, diagnostics = app_page

    submit_talk_query(
        page,
        "Déploie 6 camions, 6 équipes pompiers, 2 police, 2 hélico à Fontainebleau",
        wait_ms=700,
    )
    deploy_btn = page.locator('[data-testid="hitl-deploy-btn"]')
    if deploy_btn.is_visible():
        deploy_btn.click()
        page.wait_for_timeout(600)

    if len(get_app_state(page)["units"]) < 6:
        submit_talk_query(
            page,
            "Déploie pompiers, camions, police, hélicoptère, agriculteurs et Pyronear à Trois-Pignons",
            wait_ms=600,
        )
        if deploy_btn.is_visible():
            deploy_btn.click()
            page.wait_for_timeout(600)

    counter = page.locator('[data-testid="unit-counter"]')
    count_heavy = int(counter.get_attribute("data-count") or "0")
    units_heavy = get_app_state(page)["units"]
    assert count_heavy >= 6 and len(units_heavy) == count_heavy

    submit_talk_query(page, "Réinitialise la carte", wait_ms=800)
    state_reset = get_app_state(page)
    assert int(counter.get_attribute("data-count") or "-1") == 0
    assert state_reset["units"] == []
    assert float(state_reset["camera"]["zoom"]) <= 11.5, (
        f"Reset did not return to department-wide overview zoom <= 11.5: {state_reset['camera']}"
    )

    diagnostics.assert_clean()
