"""Tier 4 E2E Tests — Full 4-Stage Soutenance Journey & Visual Monochrome Pixel Audits.

Captures `01_arrival_2d.png` through `07_projector_1080p.png` in `--screenshot-dir`
and verifies non-blank WebGL rendering, inter-stage visual diffs, strict B&W obsidian
monochrome palette, and unobstructed HUD layout using pure Pillow (zero numpy).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from conftest import (
    assert_canvas_non_blank,
    assert_monochrome_bw_aesthetic,
    assert_unobstructed_hud_layout,
    assert_visual_diff,
    get_app_state,
    is_drawer_closed,
    submit_talk_query,
)


@pytest.mark.tier4
@pytest.mark.browser
def test_t4_soutenance_4_stage_journey_with_screenshots(
    app_page, screenshot_dir: Path
) -> None:
    """Full 1280x720 4-stage soutenance demo with 6 visual & monochrome pixel audits."""
    page, diagnostics = app_page

    # -----------------------------------------------------------------------
    # Stage 1 — Arrival (2D Overview)
    # -----------------------------------------------------------------------
    map_box = assert_unobstructed_hud_layout(page, min_map_ratio=0.85)
    assert is_drawer_closed(page), "Analytics drawer must be closed on initial arrival"

    shot_01 = screenshot_dir / "01_arrival_2d.png"
    page.screenshot(path=str(shot_01))
    assert_canvas_non_blank(shot_01, map_box)
    assert_monochrome_bw_aesthetic(shot_01)

    # -----------------------------------------------------------------------
    # Stage 2 — Fontainebleau / Trois-Pignons July 2026 Crisis in 3D
    # -----------------------------------------------------------------------
    toggle = page.locator('[data-testid="toggle-2d-3d"]')
    if (toggle.get_attribute("data-mode") or "").lower() != "3d":
        toggle.click()
        page.wait_for_timeout(700)

    resp_s2 = submit_talk_query(
        page,
        "Montre le mégafeu juillet 2026 à Trois-Pignons",
        wait_ms=1000,
    )
    assert re.search(r"1\s?960", resp_s2), f"Stage 2 missing 1 960 ha megafire figure: {resp_s2}"
    cam_s2 = get_app_state(page)["camera"]
    assert float(cam_s2["pitch"]) >= 40.0, f"Stage 2 expected 3D pitch >= 40°, got {cam_s2}"
    assert 2.45 <= float(cam_s2["lng"]) <= 2.75, f"Stage 2 camera not on Trois-Pignons: {cam_s2}"

    shot_02 = screenshot_dir / "02_fontainebleau_3d.png"
    page.screenshot(path=str(shot_02))
    assert_canvas_non_blank(shot_02, map_box)
    assert_monochrome_bw_aesthetic(shot_02)
    assert_visual_diff(shot_01, shot_02)

    # -----------------------------------------------------------------------
    # Stage 2 -> 3 — Talk-to-Data White-Box Operational Proposal
    # -----------------------------------------------------------------------
    resp_s3 = submit_talk_query(
        page,
        "Que proposes-tu pour protéger Fontainebleau ? Déploie pompiers, camions, police, hélico et Pyronear",
        wait_ms=800,
    )
    assert re.search(r"option\s*c|8[,.]77|13[,.]21|€|spv", resp_s3, re.IGNORECASE), (
        f"Stage 3 proposal missing Option C / SPV cost: {resp_s3}"
    )
    deploy_btn = page.locator('[data-testid="hitl-deploy-btn"]')
    deploy_btn.wait_for(state="visible")

    shot_03 = screenshot_dir / "03_talk_to_data_proposal.png"
    page.screenshot(path=str(shot_03))
    assert_monochrome_bw_aesthetic(shot_03)

    # -----------------------------------------------------------------------
    # Stage 3 — Multi-Unit 3D Deployment (HITL Execution)
    # -----------------------------------------------------------------------
    deploy_btn.click()
    page.wait_for_timeout(900)

    counter = page.locator('[data-testid="unit-counter"]')
    count_deployed = int(counter.get_attribute("data-count") or "0")
    units_deployed = get_app_state(page)["units"]
    assert count_deployed >= 4 and len(units_deployed) >= 4, (
        f"Stage 3 expected >= 4 deployed 3D units, got counter={count_deployed}, list={len(units_deployed)}"
    )

    shot_04 = screenshot_dir / "04_deployed_3d_units.png"
    page.screenshot(path=str(shot_04))
    assert_canvas_non_blank(shot_04, map_box)
    assert_monochrome_bw_aesthetic(shot_04)
    assert_visual_diff(shot_02, shot_04)

    # -----------------------------------------------------------------------
    # Stage 4 — Option C ROI Arbitrage Drawer
    # -----------------------------------------------------------------------
    page.locator('[data-testid="drawer-toggle"]').click()
    page.wait_for_timeout(600)
    assert not is_drawer_closed(page), "Stage 4 ROI drawer failed to open"

    shot_05 = screenshot_dir / "05_roi_drawer.png"
    page.screenshot(path=str(shot_05))
    assert_monochrome_bw_aesthetic(shot_05, max_chromatic_ratio=0.04)
    assert_visual_diff(shot_04, shot_05)

    # -----------------------------------------------------------------------
    # Stage 4 Finale — Clean Reset
    # -----------------------------------------------------------------------
    page.keyboard.press("Escape")
    page.wait_for_timeout(400)
    assert is_drawer_closed(page), "Stage 4 drawer did not close on Escape"

    submit_talk_query(page, "Réinitialise la carte", wait_ms=900)
    assert int(counter.get_attribute("data-count") or "-1") == 0
    assert get_app_state(page)["units"] == []
    assert is_drawer_closed(page)

    shot_06 = screenshot_dir / "06_clean_reset.png"
    page.screenshot(path=str(shot_06))
    assert_canvas_non_blank(shot_06, map_box)
    assert_monochrome_bw_aesthetic(shot_06)

    diagnostics.assert_clean()


@pytest.mark.tier4
@pytest.mark.browser
def test_t4_projector_1920x1080_layout_and_monochrome(
    app_page_hd, screenshot_dir: Path
) -> None:
    """1920x1080 defense projector viewport: unobstructed HUD, 3D + drawer, zero overflow, monochrome B&W."""
    page, diagnostics = app_page_hd
    vw, vh = 1920, 1080

    map_box = assert_unobstructed_hud_layout(page, min_map_ratio=0.85)

    toggle = page.locator('[data-testid="toggle-2d-3d"]')
    if (toggle.get_attribute("data-mode") or "").lower() != "3d":
        toggle.click()
        page.wait_for_timeout(700)

    page.locator('[data-testid="drawer-toggle"]').click()
    page.wait_for_timeout(500)
    assert not is_drawer_closed(page), "Drawer failed to open on 1920x1080 projector viewport"

    drawer_box = page.locator('[data-testid="analytics-drawer"]').bounding_box()
    assert drawer_box is not None
    assert drawer_box["x"] >= -2 and drawer_box["y"] >= -2
    assert drawer_box["x"] + drawer_box["width"] <= vw + 2
    assert drawer_box["y"] + drawer_box["height"] <= vh + 2

    shot_07 = screenshot_dir / "07_projector_1080p.png"
    page.screenshot(path=str(shot_07))
    assert_canvas_non_blank(shot_07, map_box)
    assert_monochrome_bw_aesthetic(shot_07, max_chromatic_ratio=0.04)

    diagnostics.assert_clean()
