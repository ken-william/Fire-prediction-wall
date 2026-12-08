"""Shared E2E fixtures, local HTTP server, Chromium WebGL setup, raw-data oracle,
and pure-Pillow visual verification helpers for Fire-prediction-wall (SDIS 77).

Opaque-box contract only: interacts solely via HTTP, DOM `data-testid` hooks,
computed styles, rendered pixels, `window.__FIREWALL_APP__`, and public data/doc files.
"""

from __future__ import annotations

import csv
import functools
import gzip
import http.server
import json
import math
import os
import re
import statistics
import sys
import threading
import urllib.parse
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Callable

# Defensive sys.path bridge so isolated pipx pytest cleanly imports playwright & PIL.
_PYENV_SITE = Path("/opt/pyenv/versions/3.12.16/lib/python3.12/site-packages")
if _PYENV_SITE.is_dir() and str(_PYENV_SITE) not in sys.path:
    sys.path.append(str(_PYENV_SITE))

import pytest
from PIL import Image, ImageChops
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

# ---------------------------------------------------------------------------
# Paths & Constants (collection-safe: never read project artifacts at import)
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[2]
PROTOTYPE_DIR = REPO_ROOT / "prototype"
DATA_DIR = PROTOTYPE_DIR / "data"
DOCS_PATH = REPO_ROOT / "docs" / "dossier_soutenance_etapes_1_a_8.md"
RAW_DATA_DIR = Path(
    os.environ.get(
        "FIREWALL_RAW_DATA_DIR",
        str(REPO_ROOT / "data" / "raw"),
    )
)
DEFAULT_SCREENSHOT_DIR = REPO_ROOT / "tests" / "e2e" / "screenshots"

CHROMIUM_WEBGL_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--disable-dev-shm-usage",
    "--no-sandbox",
]

MASSIF_FB_12 = frozenset(
    {
        "77186",  # Fontainebleau
        "77333",  # Nemours
        "77339",  # Noisy-sur-École
        "77485",  # Le Vaudoué
        "77244",  # Larchant
        "77006",  # Arbonne-la-Forêt
        "77312",  # Montigny-sur-Loing
        "77520",  # Villiers-sous-Grez
        "77386",  # Recloses
        "77014",  # Avon
        "77001",  # Achères-la-Forêt
        "77442",  # Samoreau
    }
)
MASSIF_FB_11 = MASSIF_FB_12 - {"77442"}

EXTERNAL_TILE_HOST_PATTERNS = (
    "openfreemap.org",
    "cartocdn.com",
    "amazonaws.com",
    "geopf.fr",
    "basemaps",
    "tiles.",
    "tile.",
    "openstreetmap.org",
    "maptiler",
    "protomaps",
    "stadiamaps",
    "mapbox",
    "versatiles",
    "demotiles.maplibre.org",
)

ALLOWED_EXTERNAL_CDN_HOSTS = (
    "unpkg.com",
    "cdn.jsdelivr.net",
    "cdnjs.cloudflare.com",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
)

FORBIDDEN_STALE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "315 ha (stale Atelier 1 surface)",
        re.compile(r"(?<!\d)315(?:[,.]0+)?[*`]*[\s\u00a0\u202f]*(?:ha|hectares?)\b", re.IGNORECASE),
    ),
    (
        "161 feux (stale Atelier 1 count)",
        re.compile(r"(?<!\d)161[*`]*[\s\u00a0\u202f]*(?:feux|incendies?)\b", re.IGNORECASE),
    ),
    (
        "35,7% (stale Option A coverage)",
        re.compile(r"(?<!\d)35[,.]7[*`]*[\s\u00a0\u202f]*%", re.IGNORECASE),
    ),
    (
        "82,1% (stale Option B coverage)",
        re.compile(r"(?<!\d)82[,.]1[*`]*[\s\u00a0\u202f]*%", re.IGNORECASE),
    ),
]


# ---------------------------------------------------------------------------
# Pytest CLI Options & Markers
# ---------------------------------------------------------------------------


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--screenshot-dir",
        action="store",
        default=os.environ.get("E2E_SCREENSHOT_DIR", str(DEFAULT_SCREENSHOT_DIR)),
        help="Directory where Tier 4 E2E screenshots are written.",
    )
    parser.addoption(
        "--e2e-timeout",
        action="store",
        type=int,
        default=15000,
        help="Default Playwright action/navigation timeout in milliseconds.",
    )
    parser.addoption(
        "--base-url",
        action="store",
        default="",
        help="Optional externally served prototype base URL (skips local HTTP server).",
    )


def pytest_configure(config: pytest.Config) -> None:
    for marker_desc in (
        "tier1: Tier 1 feature coverage (F1-F21)",
        "tier2: Tier 2 boundary, edge-case & data-integrity tests (E1-E8)",
        "tier3: Tier 3 cross-feature pairwise interaction workflows",
        "tier4: Tier 4 full soutenance scenario & visual screenshot audits",
        "browser: Playwright Chromium WebGL browser tests against prototype/",
        "data: M1 data pipeline ground-truth verification against raw official files",
        "dossier: M3 soutenance dossier content and integrity tests",
    ):
        config.addinivalue_line("markers", marker_desc)


# ---------------------------------------------------------------------------
# Local Ephemeral-Port HTTP Server for prototype/
# ---------------------------------------------------------------------------


class _PrototypeHTTPHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".geojson": "application/geo+json",
        ".json": "application/json",
        ".js": "application/javascript",
        ".mjs": "application/javascript",
        ".css": "text/css",
        ".svg": "image/svg+xml",
    }

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


@pytest.fixture(scope="session")
def live_server_url(request: pytest.FixtureRequest) -> str:
    """Serve `prototype/` on an ephemeral localhost port (or use `--base-url`)."""
    base_url = str(request.config.getoption("--base-url") or "").strip()
    if base_url:
        return base_url.rstrip("/")

    index_file = PROTOTYPE_DIR / "index.html"
    if not index_file.is_file():
        pytest.fail(
            f"Prototype entrypoint missing: {index_file}. "
            "Build M2 prototype before running browser E2E tests."
        )

    handler_cls = functools.partial(_PrototypeHTTPHandler, directory=str(PROTOTYPE_DIR))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
    port = server.server_address[1]
    thread = threading.Thread(
        target=server.serve_forever,
        kwargs={"poll_interval": 0.1},
        daemon=True,
        name="e2e-prototype-http",
    )
    thread.start()

    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3.0)


# ---------------------------------------------------------------------------
# Playwright Session & Page Diagnostics
# ---------------------------------------------------------------------------


@dataclass
class PageDiagnostics:
    console_errors: list[str] = field(default_factory=list)
    console_error_details: list[tuple[str, str]] = field(default_factory=list)
    console_warnings: list[str] = field(default_factory=list)
    page_errors: list[str] = field(default_factory=list)
    failed_requests: list[str] = field(default_factory=list)

    @staticmethod
    def _is_js_runtime_error(text: str) -> bool:
        t = text.lower()
        return any(
            tok in t
            for tok in (
                "typeerror",
                "referenceerror",
                "syntaxerror",
                "rangeerror",
                "evalerror",
                "urierror",
                "uncaught",
                "unhandled",
            )
        )

    @staticmethod
    def _is_network_error_text(text: str) -> bool:
        t = text.lower()
        return any(
            tok in t
            for tok in (
                "net::err_",
                "failed to load resource",
                "failed to fetch",
                "networkerror",
                "load failed",
                "abort",
                "cors",
                "status of 4",
                "status of 5",
            )
        )

    @classmethod
    def _is_external_tile_network_error(cls, text: str, url: str) -> bool:
        if cls._is_js_runtime_error(text):
            return False
        if not cls._is_network_error_text(text):
            return False
        url_l = (url or "").strip().lower()
        text_l = text.lower()
        is_local_url = url_l.startswith(("http://127.0.0.1", "http://localhost"))
        mentions_local = "127.0.0.1" in text_l or "localhost" in text_l
        mentions_external_host = any(
            host in url_l or host in text_l for host in EXTERNAL_TILE_HOST_PATTERNS
        )
        if is_local_url or mentions_local:
            # Local asset errors are fatal unless explicitly reporting an external tile host failure.
            return mentions_external_host and not mentions_local
        if url_l.startswith(("http://", "https://")):
            return True
        # Empty location URL: only ignore Chromium's generic resource fetch error or named external tile hosts.
        return mentions_external_host or "failed to load resource" in text_l

    def assert_clean(
        self,
        allow_network_errors: bool = False,
        allow_external_tile_errors: bool = True,
    ) -> None:
        """Assert zero uncaught JS exceptions and zero unexpected console errors.

        All `page_errors`, all local `127.0.0.1`/`localhost` errors, and all JS runtime
        errors remain strictly fatal. Transient external tile/DEM network console errors
        are ignored when `allow_external_tile_errors=True` (default) or `allow_network_errors=True`.
        """
        assert not self.page_errors, f"Uncaught page errors: {self.page_errors}"

        entries: list[tuple[str, str]] = (
            list(self.console_error_details)
            if self.console_error_details
            else [(err, "") for err in self.console_errors]
        )

        if allow_network_errors:
            fatal_errors = [
                f"{text} ({url})" if url else text
                for text, url in entries
                if self._is_js_runtime_error(text)
                or not self._is_network_error_text(text)
                or (
                    (url or "").lower().startswith(("http://127.0.0.1", "http://localhost"))
                    and not any(h in text.lower() for h in EXTERNAL_TILE_HOST_PATTERNS)
                )
            ]
            assert not fatal_errors, (
                f"Non-network or local console errors during offline test: {fatal_errors}"
            )
        elif allow_external_tile_errors:
            fatal_errors = [
                f"{text} ({url})" if url else text
                for text, url in entries
                if not self._is_external_tile_network_error(text, url)
            ]
            assert not fatal_errors, f"Console errors detected: {fatal_errors}"
        else:
            assert not self.console_errors, f"Console errors detected: {self.console_errors}"


@pytest.fixture(scope="session")
def playwright_instance():
    pw = sync_playwright().start()
    try:
        yield pw
    finally:
        pw.stop()


@pytest.fixture(scope="session")
def browser(playwright_instance) -> Browser:
    br = playwright_instance.chromium.launch(
        headless=True,
        args=CHROMIUM_WEBGL_ARGS,
    )
    try:
        yield br
    finally:
        br.close()


@pytest.fixture(scope="session")
def screenshot_dir(request: pytest.FixtureRequest) -> Path:
    path = Path(str(request.config.getoption("--screenshot-dir"))).resolve()
    path.mkdir(parents=True, exist_ok=True)
    return path


def wait_for_app_ready(page: Page, timeout_ms: int = 15000) -> None:
    """Wait for the map container, non-zero WebGL canvas, diagnostic handle, and initial paint."""
    page.locator('[data-testid="map-container"]').wait_for(
        state="visible", timeout=timeout_ms
    )
    page.wait_for_function(
        """() => {
            const app = window.__FIREWALL_APP__;
            if (!app || typeof app.getMode !== 'function' || typeof app.getCamera !== 'function') {
                return false;
            }
            const canvas = document.querySelector('[data-testid="map-container"] canvas');
            return Boolean(canvas && canvas.width > 0 && canvas.height > 0);
        }""",
        timeout=timeout_ms,
    )
    page.evaluate(
        "() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))"
    )


@pytest.fixture(scope="function")
def page_factory(
    browser: Browser,
    live_server_url: str,
    request: pytest.FixtureRequest,
) -> Callable[..., tuple[Page, PageDiagnostics]]:
    """Create isolated browser pages with diagnostics and optional offline/speech hooks."""
    timeout_ms = int(request.config.getoption("--e2e-timeout"))
    contexts: list[BrowserContext] = []

    def _make_page(
        viewport: tuple[int, int] = (1280, 720),
        block_external_tiles: bool = False,
        disable_speech: bool = False,
        wait_ready: bool = True,
    ) -> tuple[Page, PageDiagnostics]:
        width, height = viewport
        context = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
            locale="fr-FR",
        )
        contexts.append(context)

        if disable_speech:
            context.add_init_script(
                "try { delete window.SpeechRecognition; } catch (e) {}"
                "try { delete window.webkitSpeechRecognition; } catch (e) {}"
                "Object.defineProperty(window, 'SpeechRecognition', { value: undefined, configurable: true });"
                "Object.defineProperty(window, 'webkitSpeechRecognition', { value: undefined, configurable: true });"
            )

        page = context.new_page()
        page.set_default_timeout(timeout_ms)
        diagnostics = PageDiagnostics()

        def _on_console(msg) -> None:
            if msg.type == "error":
                loc = getattr(msg, "location", None) or {}
                url = str(loc.get("url") or "") if isinstance(loc, dict) else ""
                diagnostics.console_errors.append(msg.text)
                diagnostics.console_error_details.append((msg.text, url))
            elif msg.type == "warning":
                diagnostics.console_warnings.append(msg.text)

        def _on_pageerror(err) -> None:
            diagnostics.page_errors.append(str(err))

        def _on_requestfailed(req) -> None:
            failure = req.failure
            diagnostics.failed_requests.append(f"{req.url} ({failure})")

        page.on("console", _on_console)
        page.on("pageerror", _on_pageerror)
        page.on("requestfailed", _on_requestfailed)

        if block_external_tiles:
            def _route_handler(route) -> None:
                url_lower = route.request.url.lower()
                if url_lower.startswith(("http://127.0.0.1", "http://localhost", "data:", "blob:")):
                    route.continue_()
                    return
                host = (urllib.parse.urlparse(url_lower).hostname or "").lower()
                if any(
                    host == allowed or host.endswith(f".{allowed}")
                    for allowed in ALLOWED_EXTERNAL_CDN_HOSTS
                ):
                    route.continue_()
                    return
                route.abort("failed")

            page.route("**/*", _route_handler)

        page.goto(f"{live_server_url}/index.html", wait_until="domcontentloaded")
        if wait_ready:
            wait_for_app_ready(page, timeout_ms=timeout_ms)

        return page, diagnostics

    try:
        yield _make_page
    finally:
        for ctx in contexts:
            try:
                ctx.close()
            except Exception:
                pass


@pytest.fixture(scope="function")
def app_page(page_factory) -> tuple[Page, PageDiagnostics]:
    """Standard 1280x720 soutenance laptop page with diagnostics."""
    return page_factory(viewport=(1280, 720))


@pytest.fixture(scope="function")
def app_page_hd(page_factory) -> tuple[Page, PageDiagnostics]:
    """1920x1080 defense projector page with diagnostics."""
    return page_factory(viewport=(1920, 1080))


# ---------------------------------------------------------------------------
# Independent Raw-Data Ground-Truth Oracle (Zero Hardcoded Tautologies)
# ---------------------------------------------------------------------------


def _parse_raw_bdiff(csv_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        # BDIFF official exports begin with 3 metadata preamble lines.
        for _ in range(3):
            fh.readline()
        reader = csv.DictReader(fh, delimiter=";")
        for r in reader:
            date_raw = (r.get("Date de première alerte") or "").strip()
            if not date_raw:
                continue
            dt = datetime.strptime(date_raw, "%Y-%m-%d %H:%M:%S")
            surface_m2 = int(float((r.get("Surface parcourue (m2)") or "0").strip()))
            insee = (r.get("Code INSEE") or "").strip().zfill(5)
            rows.append(
                {
                    "year": int((r.get("Année") or dt.year)),
                    "numero": (r.get("Numéro") or "").strip(),
                    "insee": insee,
                    "commune": (r.get("Nom de la commune") or "").strip(),
                    "dt": dt,
                    "date_str": dt.strftime("%Y-%m-%d"),
                    "month": dt.month,
                    "hour": dt.hour,
                    "weekday": dt.weekday(),
                    "surface_m2": surface_m2,
                    "surface_ha": surface_m2 / 10_000.0,
                    "nature": (r.get("Nature") or "").strip(),
                    "stand": (r.get("Type de peuplement") or "").strip(),
                }
            )
    return rows


def _parse_raw_mdf_year(gz_path: Path) -> list[dict[str, Any]]:
    """Parse a single MDF .csv.gz handling ',' vs ';', nom_dep/dep_nom, and zero-padded num_dep."""
    with gzip.open(gz_path, "rt", encoding="utf-8-sig", newline="") as fh:
        header_line = fh.readline()
        delimiter = ";" if header_line.count(";") >= header_line.count(",") else ","
        fh.seek(0)
        reader = csv.DictReader(fh, delimiter=delimiter)
        out: list[dict[str, Any]] = []
        for r in reader:
            num_dep = (r.get("num_dep") or "").strip().lstrip("0")
            if num_dep != "77":
                continue
            pub_raw = (r.get("date") or "").strip()[:10]
            pub_date = date.fromisoformat(pub_raw)
            valid_date = pub_date + timedelta(days=1)
            niv_j1 = int((r.get("niveau_j1") or "0").strip())
            dep_name = (r.get("nom_dep") or r.get("dep_nom") or "").strip()
            out.append(
                {
                    "pub_date": pub_date,
                    "valid_date": valid_date,
                    "valid_date_str": valid_date.isoformat(),
                    "niveau_j1": niv_j1,
                    "dep_name": dep_name,
                }
            )
    return out


def compute_raw_ground_truth(raw_data_dir: Path = RAW_DATA_DIR) -> dict[str, Any]:
    """Dynamically compute all verified BDIFF 2019-2025, MDF 2024-2026 & INSEE 77 metrics."""
    bdiff_path = raw_data_dir / "bdiff" / "Incendies.csv"
    communes_path = raw_data_dir / "communes_77.json"
    if not bdiff_path.is_file():
        raise FileNotFoundError(f"Raw BDIFF CSV missing: {bdiff_path}")
    if not communes_path.is_file():
        raise FileNotFoundError(f"Raw INSEE communes JSON missing: {communes_path}")

    bdiff_rows = _parse_raw_bdiff(bdiff_path)
    communes_raw = json.loads(communes_path.read_text(encoding="utf-8"))
    communes_77_codes = {str(c["code"]).strip().zfill(5) for c in communes_raw}

    bdiff_count = len(bdiff_rows)
    bdiff_total_m2 = sum(r["surface_m2"] for r in bdiff_rows)
    bdiff_total_ha = round(bdiff_total_m2 / 10_000.0, 4)
    under_1ha_count = sum(1 for r in bdiff_rows if r["surface_m2"] < 10_000)
    pct_under_1ha = round(100.0 * under_1ha_count / bdiff_count, 2)
    out_of_season_count = sum(1 for r in bdiff_rows if r["month"] not in {6, 7, 8, 9})
    april_count = sum(1 for r in bdiff_rows if r["month"] == 4)
    window_13_19_count = sum(1 for r in bdiff_rows if 13 <= r["hour"] <= 19)
    window_12_19_count = sum(1 for r in bdiff_rows if 12 <= r["hour"] <= 19)
    window_12_19_m2 = sum(r["surface_m2"] for r in bdiff_rows if 12 <= r["hour"] <= 19)
    window_12_19_ha = round(window_12_19_m2 / 10_000.0, 4)
    tue_wed_count = sum(1 for r in bdiff_rows if r["weekday"] in {1, 2})
    missing_causes_count = sum(1 for r in bdiff_rows if not r["nature"])
    missing_stand_count = sum(1 for r in bdiff_rows if not r["stand"])

    def _split_zone(massif_codes: frozenset[str]) -> tuple[int, float, int, float, float]:
        fb = [r for r in bdiff_rows if r["insee"] in massif_codes]
        reste = [r for r in bdiff_rows if r["insee"] not in massif_codes]
        fb_ha = round(sum(r["surface_m2"] for r in fb) / 10_000.0, 4)
        reste_ha = round(sum(r["surface_m2"] for r in reste) / 10_000.0, 4)
        fb_mean = fb_ha / len(fb) if fb else 0.0
        reste_mean = reste_ha / len(reste) if reste else 0.0
        delta_pct = round(100.0 * (reste_mean - fb_mean) / fb_mean, 2) if fb_mean else 0.0
        return len(fb), fb_ha, len(reste), reste_ha, delta_pct

    fb12_count, fb12_ha, reste12_count, reste12_ha, reste12_mean_delta_pct = _split_zone(MASSIF_FB_12)
    fb11_count, fb11_ha, reste11_count, reste11_ha, reste11_mean_delta_pct = _split_zone(MASSIF_FB_11)

    by_year = {y: sum(1 for r in bdiff_rows if r["year"] == y) for y in range(2019, 2026)}
    by_month = {m: sum(1 for r in bdiff_rows if r["month"] == m) for m in range(1, 13)}
    by_hour = {h: sum(1 for r in bdiff_rows if r["hour"] == h) for h in range(24)}
    unique_insee = {r["insee"] for r in bdiff_rows}

    # Parse MDF 2024, 2025, 2026
    mdf_years: dict[str, dict[str, int]] = {}
    mdf_valid_lookup_24_25: dict[str, int] = {}
    july_2026_orange_dates: list[date] = []

    level_names = {1: "vert", 2: "jaune", 3: "orange", 4: "rouge"}
    for year_str in ("2024", "2025", "2026"):
        gz_path = raw_data_dir / f"mdf_{year_str}.csv.gz"
        if not gz_path.is_file():
            raise FileNotFoundError(f"Raw MDF archive missing: {gz_path}")
        entries = _parse_raw_mdf_year(gz_path)
        counts = {"total": len(entries), "vert": 0, "jaune": 0, "orange": 0, "rouge": 0}
        for e in entries:
            lvl = level_names.get(e["niveau_j1"])
            if lvl:
                counts[lvl] += 1
            if year_str in ("2024", "2025"):
                mdf_valid_lookup_24_25[e["valid_date_str"]] = e["niveau_j1"]
            if year_str == "2026" and e["valid_date"].month == 7 and e["niveau_j1"] == 3:
                july_2026_orange_dates.append(e["valid_date"])
        mdf_years[year_str] = counts

    # Longest contiguous Orange streak in July 2026
    sorted_orange = sorted(set(july_2026_orange_dates))
    best_streak: list[date] = []
    cur_streak: list[date] = []
    for d in sorted_orange:
        if cur_streak and d == cur_streak[-1] + timedelta(days=1):
            cur_streak.append(d)
        else:
            cur_streak = [d]
        if len(cur_streak) > len(best_streak):
            best_streak = list(cur_streak)
    orange_2026_july_streak = [d.isoformat() for d in best_streak]

    # 2024-2025 BDIFF x MDF cross-tab
    bdiff_24_25 = [r for r in bdiff_rows if r["year"] in (2024, 2025)]
    unique_fire_days_24_25 = sorted({r["date_str"] for r in bdiff_24_25})

    def _tally_matrix(date_list: list[str]) -> dict[str, int]:
        res = {"total": len(date_list), "in_campaign": 0, "out_campaign": 0, "vert": 0, "jaune": 0, "orange": 0}
        for ds in date_list:
            lvl = mdf_valid_lookup_24_25.get(ds)
            if lvl is None:
                res["out_campaign"] += 1
            else:
                res["in_campaign"] += 1
                if lvl == 1:
                    res["vert"] += 1
                elif lvl == 2:
                    res["jaune"] += 1
                elif lvl == 3:
                    res["orange"] += 1
        return res

    matrix_2024_2025 = {
        "fire_days": _tally_matrix(unique_fire_days_24_25),
        "fires": _tally_matrix([r["date_str"] for r in bdiff_24_25]),
    }

    return {
        "bdiff_count": bdiff_count,
        "bdiff_total_m2": bdiff_total_m2,
        "bdiff_total_ha": bdiff_total_ha,
        "under_1ha_count": under_1ha_count,
        "pct_under_1ha": pct_under_1ha,
        "out_of_season_count": out_of_season_count,
        "april_count": april_count,
        "window_13_19_count": window_13_19_count,
        "window_12_19_count": window_12_19_count,
        "window_12_19_ha": window_12_19_ha,
        "tue_wed_count": tue_wed_count,
        "missing_causes_count": missing_causes_count,
        "missing_stand_count": missing_stand_count,
        "fb12_count": fb12_count,
        "fb12_ha": fb12_ha,
        "reste12_count": reste12_count,
        "reste12_ha": reste12_ha,
        "reste12_mean_delta_pct": reste12_mean_delta_pct,
        "fb11_count": fb11_count,
        "fb11_ha": fb11_ha,
        "reste11_count": reste11_count,
        "reste11_ha": reste11_ha,
        "reste11_mean_delta_pct": reste11_mean_delta_pct,
        "by_year": by_year,
        "by_month": by_month,
        "by_hour": by_hour,
        "unique_insee": unique_insee,
        "communes_77_codes": communes_77_codes,
        "communes_count": len(communes_raw),
        "bdiff_insee_match_count": len(unique_insee & communes_77_codes),
        "mdf_years": mdf_years,
        "orange_2026_july_streak": orange_2026_july_streak,
        "matrix_2024_2025": matrix_2024_2025,
    }


@pytest.fixture(scope="session")
def raw_ground_truth() -> dict[str, Any]:
    """Session-scoped authoritative ground-truth oracle computed from official raw files."""
    return compute_raw_ground_truth(RAW_DATA_DIR)


# ---------------------------------------------------------------------------
# Reusable Opaque-Box UI & Geometry Helpers
# ---------------------------------------------------------------------------


def normalize_text(text: str) -> str:
    """Normalize French non-breaking/narrow spaces and collapse whitespace."""
    return re.sub(r"[\s\u00a0\u202f]+", " ", text or "").strip()


def submit_talk_query(page: Page, text: str, wait_ms: int = 700) -> str:
    """Submit a Talk-to-Data query via the visible input/submit controls and return response text."""
    talk_input = page.locator('[data-testid="talk-input"]')
    talk_submit = page.locator('[data-testid="talk-submit"]')
    talk_input.wait_for(state="visible")
    talk_input.fill(text)
    if talk_submit.is_visible():
        talk_submit.click()
    else:
        talk_input.press("Enter")
    page.wait_for_timeout(wait_ms)
    response_el = page.locator('[data-testid="talk-response"]')
    if response_el.is_visible():
        return normalize_text(response_el.inner_text())
    return ""


def normalize_camera(cam: dict[str, Any] | None) -> dict[str, float]:
    """Normalize heterogeneous getCamera() shapes into {lng, lat, zoom, pitch, bearing}.

    Supports `{lng, lat}`, `{lon, lat}`, `{center: [lng, lat]}`, and `{center: {lng|lon, lat}}`.
    """
    if not isinstance(cam, dict):
        raise ValueError(f"Expected camera dict, got {type(cam).__name__}: {cam!r}")

    center = cam.get("center")
    lng = cam.get("lng")
    if lng is None:
        lng = cam.get("lon")
    lat = cam.get("lat")

    if isinstance(center, (list, tuple)) and len(center) >= 2:
        if lng is None:
            lng = center[0]
        if lat is None:
            lat = center[1]
    elif isinstance(center, dict):
        if lng is None:
            lng = center.get("lng", center.get("lon"))
        if lat is None:
            lat = center.get("lat")

    if lng is None or lat is None:
        raise KeyError(f"Camera missing lng/lat coordinates: {cam!r}")
    zoom = cam.get("zoom")
    if zoom is None:
        raise KeyError(f"Camera missing zoom: {cam!r}")

    pitch = cam.get("pitch", 0.0)
    bearing = cam.get("bearing", 0.0)
    return {
        "lng": float(lng),
        "lat": float(lat),
        "zoom": float(zoom),
        "pitch": float(0.0 if pitch is None else pitch),
        "bearing": float(0.0 if bearing is None else bearing),
    }


def wait_for_camera(
    page: Page,
    predicate_js: str,
    timeout: int = 10000,
) -> dict[str, float]:
    """Poll `window.__FIREWALL_APP__.getCamera()` & `getMode()` until `predicate_js(cam, mode)` holds."""
    page.wait_for_function(
        f"""() => {{
            const app = window.__FIREWALL_APP__;
            if (!app || typeof app.getCamera !== 'function') return false;
            const raw = app.getCamera();
            if (!raw || typeof raw !== 'object') return false;
            const c = raw.center;
            let lng = raw.lng !== undefined ? raw.lng : raw.lon;
            let lat = raw.lat;
            if (Array.isArray(c) && c.length >= 2) {{
                if (lng === undefined) lng = c[0];
                if (lat === undefined) lat = c[1];
            }} else if (c && typeof c === 'object') {{
                if (lng === undefined) lng = c.lng !== undefined ? c.lng : c.lon;
                if (lat === undefined) lat = c.lat;
            }}
            if (!Number.isFinite(Number(lng)) || !Number.isFinite(Number(lat))) return false;
            const cam = {{
                lng: Number(lng),
                lat: Number(lat),
                zoom: Number(raw.zoom ?? 0),
                pitch: Number(raw.pitch ?? 0),
                bearing: Number(raw.bearing ?? 0),
            }};
            const mode = typeof app.getMode === 'function'
                ? String(app.getMode() || '').toLowerCase()
                : '';
            const pred = ({predicate_js});
            return Boolean(pred(cam, mode));
        }}""",
        timeout=timeout,
    )
    return normalize_camera(get_app_state(page)["camera"])


def get_app_state(page: Page) -> dict[str, Any]:
    """Read the public read-only diagnostic handle `window.__FIREWALL_APP__`."""
    state = page.evaluate(
        """() => {
            const app = window.__FIREWALL_APP__;
            if (!app) return null;
            return {
                mode: typeof app.getMode === 'function' ? app.getMode() : null,
                camera: typeof app.getCamera === 'function' ? app.getCamera() : null,
                units: typeof app.getDeployedUnits === 'function' ? app.getDeployedUnits() : [],
                filter: typeof app.getActiveFilter === 'function' ? app.getActiveFilter() : null,
            };
        }"""
    )
    if isinstance(state, dict) and isinstance(state.get("camera"), dict):
        state["camera"] = normalize_camera(state["camera"])
    return state


def bbox_overlaps(a: dict[str, float], b: dict[str, float], margin: float = 0.0) -> bool:
    """Return True if two Playwright bounding boxes overlap (with optional safety margin)."""
    ax1, ay1 = a["x"] - margin, a["y"] - margin
    ax2, ay2 = a["x"] + a["width"] + margin, a["y"] + a["height"] + margin
    bx1, by1 = b["x"], b["y"]
    bx2, by2 = b["x"] + b["width"], b["y"] + b["height"]
    return not (ax2 <= bx1 or bx2 <= ax1 or ay2 <= by1 or by2 <= ay1)


def in_seine_et_marne_bounds(lng: float, lat: float) -> bool:
    """Verify coordinates are finite and lie within Seine-et-Marne (77) WGS84 bounds."""
    if not (math.isfinite(lng) and math.isfinite(lat)):
        return False
    return 2.2 <= lng <= 3.6 and 48.0 <= lat <= 49.3


def is_drawer_closed(page: Page) -> bool:
    """Check whether `[data-testid='analytics-drawer']` is hidden, aria-hidden, or off-screen."""
    drawer = page.locator('[data-testid="analytics-drawer"]')
    if drawer.count() == 0:
        return True
    if not drawer.is_visible():
        return True
    aria_hidden = drawer.get_attribute("aria-hidden")
    if aria_hidden == "true":
        return True
    box = drawer.bounding_box()
    vp = page.viewport_size or {"width": 1280, "height": 720}
    if not box or box["width"] <= 1 or box["height"] <= 1:
        return True
    # Translated off-screen horizontally or vertically
    if box["x"] >= vp["width"] - 2 or (box["x"] + box["width"]) <= 2:
        return True
    if box["y"] >= vp["height"] - 2 or (box["y"] + box["height"]) <= 2:
        return True
    return False


# ---------------------------------------------------------------------------
# Pure-Pillow Visual Verification Helpers (Zero numpy Dependency)
# ---------------------------------------------------------------------------


def assert_canvas_non_blank(
    screenshot_path: Path | str,
    map_bbox: dict[str, float] | None = None,
) -> None:
    """Verify rendered map screenshot is neither all-black, all-white, nor flat solid."""
    img = Image.open(screenshot_path).convert("RGB")
    if map_bbox:
        left = max(0, int(map_bbox["x"]))
        top = max(0, int(map_bbox["y"]))
        right = min(img.width, int(map_bbox["x"] + map_bbox["width"]))
        bottom = min(img.height, int(map_bbox["y"] + map_bbox["height"]))
        if right > left and bottom > top:
            img = img.crop((left, top, right, bottom))

    img.thumbnail((320, 180))
    pixels = list(img.getdata())
    assert pixels, f"Empty pixel buffer for {screenshot_path}"

    luma = [0.299 * r + 0.587 * g + 0.114 * b for (r, g, b) in pixels]
    mean_l = statistics.mean(luma)
    std_l = statistics.pstdev(luma)
    unique_colors = len(set(pixels))

    assert 1.5 < mean_l < 245.0, (
        f"Map canvas looks blank/dead in {screenshot_path}: mean_luma={mean_l:.2f}"
    )
    assert std_l > 2.0, (
        f"Map canvas lacks visual structure in {screenshot_path}: pstdev_luma={std_l:.2f}"
    )
    assert unique_colors >= 16, (
        f"Map canvas is nearly solid color in {screenshot_path}: unique_colors={unique_colors}"
    )


def assert_visual_diff(
    path_a: Path | str,
    path_b: Path | str,
    min_mean_diff: float = 1.5,
) -> float:
    """Verify two rendered screenshots differ meaningfully (pure Pillow ImageChops)."""
    img_a = Image.open(path_a).convert("RGB")
    img_b = Image.open(path_b).convert("RGB")
    if img_a.size != img_b.size:
        img_b = img_b.resize(img_a.size)

    diff_l = ImageChops.difference(img_a, img_b).convert("L")
    diff_l.thumbnail((320, 180))
    vals = list(diff_l.getdata())
    mean_diff = statistics.mean(vals)
    assert mean_diff >= min_mean_diff, (
        f"Expected visual change between {Path(path_a).name} and {Path(path_b).name}, "
        f"got mean_diff={mean_diff:.3f} < {min_mean_diff}"
    )
    return mean_diff


def assert_monochrome_bw_aesthetic(
    screenshot_path: Path | str,
    max_chromatic_ratio: float = 0.03,
    max_median_luma: float = 90.0,
) -> tuple[float, float]:
    """Enforce strict B&W obsidian monochrome palette via HSV saturation + median luminance."""
    img = Image.open(screenshot_path).convert("RGB")
    img.thumbnail((320, 180))

    rgb_pixels = list(img.getdata())
    hsv_pixels = list(img.convert("HSV").getdata())
    total = len(hsv_pixels)
    assert total > 0, f"Empty image: {screenshot_path}"

    chromatic = sum(
        1
        for (r, g, b), (_h, s, v) in zip(rgb_pixels, hsv_pixels)
        if s > 45 and v > 35 and (max(r, g, b) - min(r, g, b)) > 28
    )
    chromatic_ratio = chromatic / total

    luma_vals = list(img.convert("L").getdata())
    median_luma = statistics.median(luma_vals)

    assert chromatic_ratio <= max_chromatic_ratio, (
        f"Monochrome B&W violation in {Path(screenshot_path).name}: "
        f"chromatic_ratio={chromatic_ratio:.4f} > {max_chromatic_ratio}"
    )
    assert median_luma <= max_median_luma, (
        f"Dark obsidian theme violation in {Path(screenshot_path).name}: "
        f"median_luma={median_luma:.2f} > {max_median_luma}"
    )
    return chromatic_ratio, median_luma


def assert_unobstructed_hud_layout(page: Page, min_map_ratio: float = 0.85) -> dict[str, float]:
    """Verify map covers >= 85% of viewport and peripheral HUD clusters do not overlap."""
    vp = page.viewport_size or {"width": 1280, "height": 720}
    vw, vh = float(vp["width"]), float(vp["height"])

    map_box = page.locator('[data-testid="map-container"]').bounding_box()
    assert map_box is not None, "[data-testid='map-container'] has no bounding box"
    area_ratio = (map_box["width"] * map_box["height"]) / (vw * vh)
    assert area_ratio >= min_map_ratio, (
        f"Map container covers only {area_ratio:.2%} of viewport (< {min_map_ratio:.0%})"
    )

    hud_selectors = {
        "toggle-2d-3d": '[data-testid="toggle-2d-3d"]',
        "kpi-strip": '[data-testid="kpi-strip"]',
        "talk-input": '[data-testid="talk-input"]',
    }
    boxes: dict[str, dict[str, float]] = {}
    for name, sel in hud_selectors.items():
        loc = page.locator(sel)
        assert loc.is_visible(), f"HUD control {sel} must be visible"
        box = loc.bounding_box()
        assert box is not None, f"HUD control {sel} has no bounding box"
        assert box["x"] >= -1 and box["y"] >= -1, f"HUD control {name} clipped off top/left: {box}"
        assert box["x"] + box["width"] <= vw + 1, f"HUD control {name} overflows right: {box}"
        assert box["y"] + box["height"] <= vh + 1, f"HUD control {name} overflows bottom: {box}"
        boxes[name] = box

    names = list(boxes.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a_name, b_name = names[i], names[j]
            assert not bbox_overlaps(boxes[a_name], boxes[b_name]), (
                f"HUD overlap detected between {a_name} ({boxes[a_name]}) "
                f"and {b_name} ({boxes[b_name]})"
            )

    return map_box
