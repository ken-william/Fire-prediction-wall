#!/usr/bin/env python3
"""Deterministic ETL pipeline for SDIS 77 Fire-prediction-wall (Milestone M1).

Pure Python 3 standard library (zero third-party dependencies).
Reads verified raw official datasets:
  - BDIFF 2019-2025 (`bdiff/Incendies.csv`)
  - Météo des forêts 2024-2026 (`mdf_2024.csv.gz`, `mdf_2025.csv.gz`, `mdf_2026.csv.gz`)
  - INSEE COG Seine-et-Marne (`communes_77.json`)
Enriches with official IGN/INSEE WGS84 centroids (`geo.api.gouv.fr`) and simplified
Seine-et-Marne contours (`france-geojson`), with 100% offline-safe fallbacks.

Emits 5 deterministic JSON/GeoJSON artifacts under `prototype/data/`:
  1. `bdiff_fires.geojson`
  2. `mdf_2024_2026.json`
  3. `sites_77.json`
  4. `communes_77_offline.geojson`
  5. `kpi_roi_summary.json`
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import statistics
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

DEFAULT_RAW_DIR = Path(
    os.environ.get(
        "FIREWALL_RAW_DATA_DIR",
        str(Path(__file__).resolve().parent.parent / "data" / "raw"),
    )
)
DEFAULT_OUT_DIR = Path(__file__).resolve().parent.parent / "prototype" / "data"

GEO_API_CENTROIDS_URL = (
    "https://geo.api.gouv.fr/departements/77/communes?fields=nom,code,centre"
)
GEO_API_CONTOURS_URL = (
    "https://geo.api.gouv.fr/departements/77/communes"
    "?fields=nom,code,centre,contour&format=geojson&geometry=contour"
)
FRANCE_GEOJSON_DEPT77_URL = (
    "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/"
    "departements/77-seine-et-marne/departement-77-seine-et-marne.geojson"
)

# 12-commune canonical Massif de Fontainebleau élargi
MASSIF_12_INSEE = frozenset({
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
})
MASSIF_11_INSEE = MASSIF_12_INSEE - {"77442"}

# 10 key operational hub communes included alongside the 64 BDIFF communes in offline GeoJSON
HUB_COMMUNES_INSEE = frozenset({
    "77022",  # Barbizon
    "77088",  # La Chapelle-la-Reine
    "77131",  # Coulommiers
    "77142",  # Crécy-la-Chapelle
    "77188",  # Fontaine-le-Port
    "77215",  # Gretz-Armainvilliers
    "77284",  # Meaux
    "77288",  # Melun
    "77316",  # Moret-Loing-et-Orvanne
    "77470",  # Tournan-en-Brie
})

# Exact 64 BDIFF commune WGS84 centroids from IGN/INSEE geo.api.gouv.fr (offline fallback)
EMBEDDED_CENTROIDS_64: dict[str, tuple[float, float]] = {
    "77001": (2.5653, 48.3476),  # Achères-la-Forêt
    "77006": (2.5561, 48.4064),  # Arbonne-la-Forêt
    "77014": (2.7337, 48.4124),  # Avon
    "77050": (2.8318, 48.1481),  # Bransles
    "77053": (2.6131, 48.6904),  # Brie-Comte-Robert
    "77055": (2.6394, 48.8891),  # Brou-sur-Chantereine
    "77058": (2.7091, 48.8297),  # Bussy-Saint-Georges
    "77060": (2.4603, 48.2902),  # Buthiers
    "77065": (2.5237, 48.4601),  # Cély
    "77066": (3.3433, 48.711),   # Cerneux
    "77067": (2.5898, 48.5693),  # Cesson
    "77073": (3.3068, 48.5288),  # Chalautre-la-Petite
    "77093": (3.3822, 48.7752),  # La Chapelle-Moutils
    "77094": (2.7775, 48.9513),  # Charmentray
    "77100": (2.8016, 48.5014),  # Le Châtelet-en-Brie
    "77107": (2.8472, 48.6635),  # Chaumes-en-Brie
    "77152": (2.6199, 48.5147),  # Dammarie-les-Lys
    "77156": (2.722, 48.2757),   # Darvault
    "77159": (3.1206, 48.4816),  # Donnemarie-Dontilly
    "77175": (2.641, 48.6531),   # Évry-Grégy-sur-Yerre
    "77178": (2.6646, 48.2265),  # Faÿ-lès-Nemours
    "77185": (2.5401, 48.4473),  # Fleury-en-Bière
    "77186": (2.6817, 48.4236),  # Fontainebleau
    "77194": (2.9483, 48.4223),  # Forges
    "77198": (2.5056, 48.255),   # Fromont
    "77201": (3.0219, 48.6269),  # Gastins
    "77217": (2.6801, 48.68),    # Grisy-Suisnes
    "77224": (2.9638, 48.7663),  # Hautefeuille
    "77244": (2.6, 48.2857),     # Larchant
    "77258": (2.6366, 48.8325),  # Lognes
    "77259": (2.6566, 49.0506),  # Longperrier
    "77260": (3.2414, 48.5148),  # Longueville
    "77264": (2.9572, 48.7244),  # Lumigny-Nesles-Ormeaux
    "77276": (2.8769, 48.9252),  # Mareuil-lès-Meaux
    "77300": (2.9924, 48.9445),  # Montceaux-lès-Meaux
    "77305": (2.962, 48.3887),   # Montereau-Fault-Yonne
    "77310": (3.2495, 48.3838),  # Montigny-le-Guesdier
    "77312": (2.7572, 48.3381),  # Montigny-sur-Loing
    "77328": (2.4262, 48.3184),  # Nanteau-sur-Essonne
    "77329": (2.8099, 48.2529),  # Nanteau-sur-Lunain
    "77330": (2.9019, 48.9317),  # Nanteuil-lès-Meaux
    "77333": (2.7187, 48.2633),  # Nemours
    "77339": (2.5114, 48.3733),  # Noisy-sur-École
    "77349": (2.6572, 49.086),   # Othis
    "77350": (2.6753, 48.7631),  # Ozoir-la-Ferrière
    "77360": (2.9896, 48.7462),  # Pézarches
    "77361": (3.0346, 48.8952),  # Pierre-Levée
    "77370": (2.759, 48.2373),   # Poligny
    "77373": (2.6173, 48.7885),  # Pontault-Combault
    "77377": (2.7407, 48.7106),  # Presles-en-Brie
    "77379": (3.2845, 48.5629),  # Provins
    "77386": (2.6441, 48.3388),  # Recloses
    "77421": (3.3224, 48.739),   # Saint-Mars-Vieux-Maisons
    "77433": (3.0728, 48.7617),  # Beautheil-Saints
    "77439": (3.0201, 48.4342),  # Salins
    "77442": (2.7749, 48.4205),  # Samoreau
    "77458": (2.7426, 48.1864),  # Souppes-sur-Loing
    "77485": (2.5194, 48.3468),  # Le Vaudoué
    "77489": (2.9559, 48.2143),  # Vaux-sur-Lunain
    "77490": (3.1092, 49.0432),  # Vendrest
    "77493": (2.8295, 48.6367),  # Verneuil-l'Étang
    "77495": (2.6266, 48.5654),  # Vert-Saint-Denis
    "77520": (2.6396, 48.3144),  # Villiers-sous-Grez
    "77528": (2.6637, 48.5695),  # Voisenon
}

# Simplified 92-vertex CCW Seine-et-Marne department boundary (offline fallback)
EMBEDDED_DEPT_77_RING: list[list[float]] = [
    [2.5717, 48.692], [2.5754, 48.692], [2.5858, 48.679], [2.5448, 48.6712],
    [2.5422, 48.6333], [2.5157, 48.6289], [2.5438, 48.6039], [2.4974, 48.5254],
    [2.5154, 48.5061], [2.5002, 48.4405], [2.5469, 48.4016], [2.4835, 48.3973],
    [2.4298, 48.362], [2.4338, 48.3345], [2.3932, 48.3363], [2.4235, 48.2604],
    [2.5183, 48.2276], [2.5165, 48.1662], [2.4832, 48.1645], [2.4443, 48.1242],
    [2.5583, 48.1416], [2.7053, 48.123], [2.7552, 48.1457], [2.7364, 48.1663],
    [2.7953, 48.1691], [2.8114, 48.1638], [2.8012, 48.1315], [2.8209, 48.1297],
    [2.9363, 48.1634], [2.9369, 48.183], [3.0476, 48.2497], [3.0148, 48.3062],
    [3.0495, 48.3601], [3.1034, 48.3495], [3.1718, 48.3777], [3.2544, 48.365],
    [3.4148, 48.3903], [3.4221, 48.4162], [3.3917, 48.4233], [3.4065, 48.4524],
    [3.3834, 48.4794], [3.4351, 48.496], [3.4054, 48.528], [3.4817, 48.5414],
    [3.4655, 48.5705], [3.5585, 48.617], [3.5191, 48.6335], [3.5332, 48.6465],
    [3.4511, 48.6347], [3.4604, 48.653], [3.4406, 48.6636], [3.4778, 48.6979],
    [3.4697, 48.7379], [3.3958, 48.7593], [3.444, 48.7914], [3.4042, 48.8093],
    [3.4872, 48.8152], [3.4852, 48.8519], [3.4607, 48.8394], [3.3814, 48.8716],
    [3.3683, 48.9277], [3.3303, 48.9087], [3.3047, 48.9488], [3.2649, 48.9391],
    [3.2494, 48.9744], [3.1674, 49.0124], [3.1909, 49.0476], [3.1536, 49.0833],
    [3.1652, 49.0996], [3.0719, 49.1176], [3.065, 49.0851], [3.0085, 49.0915],
    [2.9869, 49.0711], [2.9687, 49.0915], [2.8546, 49.0702], [2.8093, 49.0975],
    [2.735, 49.0605], [2.6333, 49.1084], [2.5905, 49.0797], [2.571, 49.0606],
    [2.5945, 49.0471], [2.5345, 49.0186], [2.5688, 49.0111], [2.5814, 48.9859],
    [2.5625, 48.9789], [2.6032, 48.9375], [2.587, 48.8939], [2.5594, 48.8865],
    [2.5879, 48.8636], [2.5868, 48.7736], [2.6156, 48.7624], [2.5717, 48.692],
]

# 5 verified RFC 7946 CCW Forest Massif Polygons
FOREST_MASSIFS: list[dict[str, Any]] = [
    {
        "id": "fontainebleau",
        "name": "Forêt de Fontainebleau",
        "zone": "fontainebleau",
        "ring": [
            [2.605, 48.465], [2.592, 48.402], [2.618, 48.355], [2.662, 48.332],
            [2.720, 48.338], [2.760, 48.362], [2.772, 48.405], [2.758, 48.452],
            [2.715, 48.485], [2.655, 48.492], [2.605, 48.465],
        ],
    },
    {
        "id": "trois_pignons",
        "name": "Massif des Trois-Pignons",
        "zone": "fontainebleau",
        "ring": [
            [2.495, 48.395], [2.492, 48.374], [2.510, 48.350], [2.548, 48.340],
            [2.582, 48.352], [2.590, 48.388], [2.568, 48.414], [2.525, 48.418],
            [2.495, 48.395],
        ],
    },
    {
        "id": "crecy",
        "name": "Forêt domaniale de Crécy",
        "zone": "reste_77",
        "ring": [
            [2.868, 48.818], [2.862, 48.792], [2.888, 48.765], [2.930, 48.758],
            [2.958, 48.782], [2.948, 48.816], [2.905, 48.832], [2.868, 48.818],
        ],
    },
    {
        "id": "villefermoy",
        "name": "Forêt domaniale de Villefermoy",
        "zone": "reste_77",
        "ring": [
            [2.805, 48.515], [2.800, 48.488], [2.845, 48.468], [2.905, 48.472],
            [2.935, 48.498], [2.912, 48.526], [2.852, 48.532], [2.805, 48.515],
        ],
    },
    {
        "id": "armainvilliers",
        "name": "Forêt domaniale d'Armainvilliers",
        "zone": "reste_77",
        "ring": [
            [2.690, 48.778], [2.688, 48.750], [2.725, 48.732], [2.762, 48.742],
            [2.768, 48.772], [2.732, 48.788], [2.690, 48.778],
        ],
    },
]

# 5 key transport & hydrographic corridors
KEY_CORRIDORS: list[dict[str, Any]] = [
    {
        "id": "corridor_a6",
        "name": "Autoroute A6 — Paris / Fontainebleau / Nemours",
        "kind": "highway",
        "coords": [
            [2.535, 48.540], [2.565, 48.460], [2.585, 48.405], [2.605, 48.350],
            [2.660, 48.295], [2.705, 48.255], [2.745, 48.180],
        ],
    },
    {
        "id": "corridor_seine",
        "name": "La Seine — Melun / Fontainebleau / Montereau",
        "kind": "river",
        "coords": [
            [2.610, 48.560], [2.655, 48.538], [2.715, 48.500], [2.765, 48.465],
            [2.785, 48.420], [2.825, 48.385], [2.960, 48.388], [3.120, 48.425],
        ],
    },
    {
        "id": "corridor_loing",
        "name": "Le Loing — Nemours / Montigny / Moret",
        "kind": "river",
        "coords": [
            [2.700, 48.180], [2.715, 48.263], [2.740, 48.310], [2.760, 48.338],
            [2.815, 48.374], [2.830, 48.388],
        ],
    },
    {
        "id": "corridor_a4_marne",
        "name": "A4 / Vallée de la Marne — Torcy / Meaux / Crécy",
        "kind": "highway",
        "coords": [
            [2.650, 48.835], [2.760, 48.855], [2.880, 48.895], [2.905, 48.957],
            [3.080, 48.965],
        ],
    },
    {
        "id": "corridor_rn4_brie",
        "name": "RN4 — Armainvilliers / Brie / Provins",
        "kind": "highway",
        "coords": [
            [2.675, 48.760], [2.775, 48.740], [2.950, 48.705], [3.140, 48.640],
            [3.285, 48.563],
        ],
    },
]

# Verified ~1,960 ha July 12-13 2026 Trois-Pignons / Faisanderie megafire CCW ring
MEGAFIRE_2026_RING: list[list[float]] = [
    [2.53171, 48.39367],
    [2.52644, 48.38652],
    [2.52945, 48.37823],
    [2.54301, 48.37146],
    [2.56485, 48.36957],
    [2.58820, 48.37259],
    [2.60928, 48.37748],
    [2.62435, 48.38464],
    [2.62811, 48.39330],
    [2.61305, 48.39744],
    [2.58744, 48.39932],
    [2.56485, 48.40121],
    [2.54527, 48.40008],
    [2.53171, 48.39367],
]

MONTH_LABELS_FR = [
    "Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
    "Juil", "Août", "Sep", "Oct", "Nov", "Déc",
]
WEEKDAY_LABELS_FR = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]


def write_json(path: Path, payload: Any, compact: bool = False) -> None:
    """Serialize payload deterministically to UTF-8 JSON with trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if compact:
        text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    else:
        text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8")


def fetch_json(url: str, timeout: int = 8) -> Any | None:
    """Fetch JSON over HTTPS; return None on any network/HTTP error."""
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Fire-prediction-wall-SDIS77-ETL/1.0"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return None


def deterministic_jitter(
    fire_id: str,
    lon: float,
    lat: float,
    commune_fire_count: int,
) -> tuple[float, float]:
    """Deterministic SHA-256 polar jitter (0.0004 deg <= r <= 0.0040 deg) for co-located fires."""
    if commune_fire_count <= 1:
        return round(lon, 6), round(lat, 6)
    digest = hashlib.sha256(fire_id.encode("utf-8")).digest()
    u1 = int.from_bytes(digest[0:4], "big") / (2**32)
    u2 = int.from_bytes(digest[4:8], "big") / (2**32)
    angle = u1 * 2.0 * math.pi
    radius = 0.0004 + u2 * 0.0036
    return round(lon + radius * math.cos(angle), 6), round(lat + radius * math.sin(angle), 6)


def _perp_dist(p: list[float], a: list[float], b: list[float]) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx == 0.0 and dy == 0.0:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def douglas_peucker(pts: list[list[float]], eps: float) -> list[list[float]]:
    """Pure-Python Douglas-Peucker polyline simplifier."""
    if len(pts) <= 2:
        return pts
    dmax = 0.0
    idx = 0
    for i in range(1, len(pts) - 1):
        d = _perp_dist(pts[i], pts[0], pts[-1])
        if d > dmax:
            dmax = d
            idx = i
    if dmax > eps:
        left = douglas_peucker(pts[: idx + 1], eps)
        right = douglas_peucker(pts[idx:], eps)
        return left[:-1] + right
    return [pts[0], pts[-1]]


def ring_signed_area(ring: list[list[float]]) -> float:
    """Shoelace signed area (> 0 means CCW in lon/lat)."""
    area2 = 0.0
    for i in range(len(ring) - 1):
        area2 += ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
    return area2 / 2.0


def simplify_ring(
    ring: list[list[float]],
    eps: float = 0.002,
    decimals: int = 4,
    ccw: bool = True,
) -> list[list[float]]:
    """Simplify a polygon ring, close it, round coords, and enforce RFC 7946 winding."""
    pts = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else list(ring)
    if len(pts) <= 3:
        out = [[round(p[0], decimals), round(p[1], decimals)] for p in pts]
    else:
        simp = douglas_peucker(pts, eps)
        if len(simp) < 3:
            simp = [pts[0], pts[len(pts) // 2], pts[-1]]
        out = [[round(p[0], decimals), round(p[1], decimals)] for p in simp]
    if out[0] != out[-1]:
        out.append(out[0])
    area = ring_signed_area(out)
    if ccw and area < 0:
        out.reverse()
    elif (not ccw) and area > 0:
        out.reverse()
    return out


def geodesic_ring_area_ha(ring: list[list[float]]) -> float:
    """Compute geodesic polygon area in hectares via WGS84 local ellipsoidal projection."""
    a = 6378137.0
    f = 1.0 / 298.257223563
    e2 = 2.0 * f - f * f
    pts = ring[:-1] if ring[0] == ring[-1] else ring
    lat0 = math.radians(sum(p[1] for p in pts) / len(pts))
    sin_lat = math.sin(lat0)
    cos_lat = math.cos(lat0)
    n_rad = a / math.sqrt(1.0 - e2 * sin_lat * sin_lat)
    m_rad = a * (1.0 - e2) / ((1.0 - e2 * sin_lat * sin_lat) ** 1.5)
    xy = [
        (math.radians(p[0]) * n_rad * cos_lat, math.radians(p[1]) * m_rad)
        for p in ring
    ]
    area2 = 0.0
    for i in range(len(xy) - 1):
        area2 += xy[i][0] * xy[i + 1][1] - xy[i + 1][0] * xy[i][1]
    return abs(area2) / 2.0 / 10000.0


def load_communes_77(raw_dir: Path) -> dict[str, dict[str, Any]]:
    """Load official INSEE COG Seine-et-Marne communes (507 entries)."""
    data = json.loads((raw_dir / "communes_77.json").read_text(encoding="utf-8"))
    return {c["code"]: c for c in data}


def load_centroids(offline: bool = False) -> dict[str, tuple[float, float]]:
    """Load WGS84 centroids from geo.api.gouv.fr with embedded 64-commune offline fallback."""
    centroids = dict(EMBEDDED_CENTROIDS_64)
    if not offline:
        payload = fetch_json(GEO_API_CENTROIDS_URL, timeout=8)
        if isinstance(payload, list):
            for c in payload:
                code = c.get("code")
                centre = c.get("centre", {})
                coords = centre.get("coordinates")
                if code and isinstance(coords, list) and len(coords) == 2:
                    centroids[code] = (round(float(coords[0]), 6), round(float(coords[1]), 6))
    return centroids


def parse_bdiff(raw_dir: Path, communes_77: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Parse BDIFF 2019-2025 Incendies.csv (skip 3 lines, `;` delimiter)."""
    csv_path = raw_dir / "bdiff" / "Incendies.csv"
    records: list[dict[str, Any]] = []
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        for _ in range(3):
            next(f)
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            year = int(row["Année"].strip())
            numero = row["Numéro"].strip()
            insee = row["Code INSEE"].strip()
            if insee not in communes_77:
                raise ValueError(f"Unknown INSEE code in BDIFF: {insee}")
            commune = row["Nom de la commune"].strip()
            raw_dt = row["Date de première alerte"].strip()
            dt = datetime.strptime(raw_dt, "%Y-%m-%d %H:%M:%S")
            surface_m2 = int(row["Surface parcourue (m2)"].strip())
            surface_ha = round(surface_m2 / 10000.0, 4)
            nature = row.get("Nature", "").strip()
            precision = row.get("Précision des données", "").strip()
            stand_type = row.get("Type de peuplement", "").strip()
            records.append({
                "id": f"{year}-{numero}",
                "year": year,
                "date": dt.strftime("%Y-%m-%dT%H:%M:%S"),
                "date_day": dt.strftime("%Y-%m-%d"),
                "month": dt.month,
                "hour": dt.hour,
                "weekday": dt.weekday(),
                "insee": insee,
                "commune": commune,
                "surface_m2": surface_m2,
                "surface_ha": surface_ha,
                "nature": nature,
                "precision_surface": precision,
                "stand_type": stand_type,
                "zone": "fontainebleau" if insee in MASSIF_12_INSEE else "reste_77",
                "in_season": 6 <= dt.month <= 9,
                "in_window_12_20": 12 <= dt.hour <= 19,
            })
    records.sort(key=lambda r: (r["date"], r["id"]))
    return records


def build_bdiff_geojson(
    bdiff_records: list[dict[str, Any]],
    centroids: dict[str, tuple[float, float]],
) -> dict[str, Any]:
    """Build prototype/data/bdiff_fires.geojson."""
    counts_by_insee = Counter(r["insee"] for r in bdiff_records)
    features: list[dict[str, Any]] = []
    for r in bdiff_records:
        if r["insee"] not in centroids:
            raise ValueError(f"Missing centroid for INSEE {r['insee']}")
        clon, clat = centroids[r["insee"]]
        jlon, jlat = deterministic_jitter(r["id"], clon, clat, counts_by_insee[r["insee"]])
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [jlon, jlat],
            },
            "properties": {
                "id": r["id"],
                "year": r["year"],
                "date": r["date"],
                "month": r["month"],
                "hour": r["hour"],
                "weekday": r["weekday"],
                "insee": r["insee"],
                "commune": r["commune"],
                "surface_m2": r["surface_m2"],
                "surface_ha": r["surface_ha"],
                "nature": r["nature"],
                "precision_surface": r["precision_surface"],
                "zone": r["zone"],
                "in_season": r["in_season"],
                "in_window_12_20": r["in_window_12_20"],
                "centroid_lon": clon,
                "centroid_lat": clat,
            },
        })
    return {
        "type": "FeatureCollection",
        "metadata": {
            "source": "BDIFF (Base de Données sur les Incendies de Forêts en France) — Seine-et-Marne (77)",
            "period": "2019-2025",
            "total_fires": len(features),
            "total_surface_m2": sum(r["surface_m2"] for r in bdiff_records),
            "total_surface_ha": round(sum(r["surface_m2"] for r in bdiff_records) / 10000.0, 4),
            "unique_communes": len(counts_by_insee),
            "centroid_source": "IGN / INSEE geo.api.gouv.fr (WGS84)",
        },
        "features": features,
    }


def parse_mdf_year(raw_dir: Path, year: int) -> list[dict[str, Any]]:
    """Parse a single Météo des forêts .csv.gz archive handling schema drift & sorting."""
    gz_path = raw_dir / f"mdf_{year}.csv.gz"
    daily: list[dict[str, Any]] = []
    with gzip.open(gz_path, mode="rt", encoding="utf-8-sig", newline="") as f:
        header_line = f.readline()
        delim = ";" if ";" in header_line else ","
        f.seek(0)
        reader = csv.DictReader(f, delimiter=delim)
        for row in reader:
            num_dep = row["num_dep"].strip().lstrip("0")
            if num_dep != "77":
                continue
            pub_date = date.fromisoformat(row["date"].strip()[:10])
            valid_date = pub_date + timedelta(days=1)
            niv_j1 = int(row["niveau_j1"].strip())
            niv_j2 = int(row["niveau_j2"].strip())
            daily.append({
                "pub_date": pub_date.isoformat(),
                "valid_date": valid_date.isoformat(),
                "niveau_j1": niv_j1,
                "niveau_j2": niv_j2,
            })
    daily.sort(key=lambda d: d["valid_date"])
    return daily


def _longest_orange_streak_in_month(daily: list[dict[str, Any]], year_month: str) -> list[str]:
    best: list[str] = []
    current: list[str] = []
    prev_d: date | None = None
    for row in daily:
        vdate_str = row["valid_date"]
        if not vdate_str.startswith(year_month):
            continue
        if row["niveau_j1"] == 3:
            cur_d = date.fromisoformat(vdate_str)
            if prev_d is not None and (cur_d - prev_d).days == 1:
                current.append(vdate_str)
            else:
                current = [vdate_str]
            prev_d = cur_d
            if len(current) > len(best):
                best = list(current)
        else:
            current = []
            prev_d = None
    return best


def build_mdf_json(
    raw_dir: Path,
    bdiff_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build prototype/data/mdf_2024_2026.json with genuine 2024-2025 BDIFFxMDF cross-tab."""
    daily_by_year: dict[str, list[dict[str, Any]]] = {}
    years_summary: dict[str, dict[str, Any]] = {}
    level_lookup_24_25: dict[str, int] = {}

    for yr in (2024, 2025, 2026):
        yr_str = str(yr)
        rows = parse_mdf_year(raw_dir, yr)
        daily_by_year[yr_str] = rows
        counts = Counter(r["niveau_j1"] for r in rows)
        years_summary[yr_str] = {
            "total": len(rows),
            "vert": counts.get(1, 0),
            "jaune": counts.get(2, 0),
            "orange": counts.get(3, 0),
            "rouge": counts.get(4, 0),
            "valid_start": rows[0]["valid_date"],
            "valid_end": rows[-1]["valid_date"],
        }
        if yr in (2024, 2025):
            for r in rows:
                level_lookup_24_25[r["valid_date"]] = r["niveau_j1"]

    orange_2026_all = [
        r["valid_date"] for r in daily_by_year["2026"] if r["niveau_j1"] == 3
    ]
    orange_2026_july_streak = _longest_orange_streak_in_month(
        daily_by_year["2026"], "2026-07"
    )

    # Genuine 2024-2025 BDIFF x MDF cross-tab
    fires_24_25 = [r for r in bdiff_records if r["year"] in (2024, 2025)]
    fire_days_set = sorted({r["date_day"] for r in fires_24_25})

    fd_counts = Counter()
    for day_str in fire_days_set:
        if day_str in level_lookup_24_25:
            fd_counts["in_campaign"] += 1
            fd_counts[level_lookup_24_25[day_str]] += 1
        else:
            fd_counts["out_campaign"] += 1

    f_counts = Counter()
    f_m2 = Counter()
    for r in fires_24_25:
        day_str = r["date_day"]
        if day_str in level_lookup_24_25:
            niv = level_lookup_24_25[day_str]
            f_counts["in_campaign"] += 1
            f_counts[niv] += 1
            f_m2[niv] += r["surface_m2"]
        else:
            f_counts["out_campaign"] += 1
            f_m2["out_campaign"] += r["surface_m2"]

    fd_total = len(fire_days_set)
    fd_in = fd_counts["in_campaign"]
    f_total = len(fires_24_25)
    f_in = f_counts["in_campaign"]

    return {
        "department": "77",
        "department_name": "Seine-et-Marne",
        "scale": {
            "1": "Vert (Faible)",
            "2": "Jaune (Modéré)",
            "3": "Orange (Élevé)",
            "4": "Rouge (Très élevé)",
        },
        "years": years_summary,
        "orange_2026_july_streak": orange_2026_july_streak,
        "orange_2026_all_dates": orange_2026_all,
        "matrix_2024_2025": {
            "fire_days": {
                "total": fd_total,
                "in_campaign": fd_in,
                "out_campaign": fd_counts["out_campaign"],
                "vert": fd_counts[1],
                "jaune": fd_counts[2],
                "orange": fd_counts[3],
                "rouge": fd_counts[4],
                "pct_jaune_in_campaign": round(100.0 * fd_counts[2] / fd_in, 2) if fd_in else 0.0,
                "pct_jaune_full_year": round(100.0 * fd_counts[2] / fd_total, 2) if fd_total else 0.0,
                "pct_orange_in_campaign": round(100.0 * fd_counts[3] / fd_in, 2) if fd_in else 0.0,
                "pct_orange_full_year": round(100.0 * fd_counts[3] / fd_total, 2) if fd_total else 0.0,
            },
            "fires": {
                "total": f_total,
                "in_campaign": f_in,
                "out_campaign": f_counts["out_campaign"],
                "vert": f_counts[1],
                "jaune": f_counts[2],
                "orange": f_counts[3],
                "rouge": f_counts[4],
                "pct_jaune_in_campaign": round(100.0 * f_counts[2] / f_in, 2) if f_in else 0.0,
                "pct_jaune_full_year": round(100.0 * f_counts[2] / f_total, 2) if f_total else 0.0,
                "pct_orange_in_campaign": round(100.0 * f_counts[3] / f_in, 2) if f_in else 0.0,
                "pct_orange_full_year": round(100.0 * f_counts[3] / f_total, 2) if f_total else 0.0,
                "surface_ha_out_campaign": round(f_m2["out_campaign"] / 10000.0, 4),
                "surface_ha_vert": round(f_m2[1] / 10000.0, 4),
                "surface_ha_jaune": round(f_m2[2] / 10000.0, 4),
                "surface_ha_orange": round(f_m2[3] / 10000.0, 4),
            },
        },
        "daily": daily_by_year,
    }


def build_sites_77_json(
    bdiff_records: list[dict[str, Any]],
    mdf_data: dict[str, Any],
) -> dict[str, Any]:
    """Build prototype/data/sites_77.json with dynamic BDIFF counts/surfaces per site."""
    fires_by_insee: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in bdiff_records:
        fires_by_insee[r["insee"]].append(r)

    def site_bdiff_stats(insee_codes: list[str]) -> tuple[int, float]:
        matched = [r for code in insee_codes for r in fires_by_insee.get(code, [])]
        return len(matched), round(sum(r["surface_m2"] for r in matched) / 10000.0, 4)

    location_specs: list[dict[str, Any]] = [
        {
            "id": "fontainebleau",
            "name": "Massif de Fontainebleau",
            "aliases": [
                "fontainebleau", "massif de fontainebleau", "foret de fontainebleau",
                "forêt de fontainebleau", "fontainebleau forest", "77186",
            ],
            "coords": [2.6817, 48.4236],
            "zoom": 12.2,
            "pitch3d": 60,
            "bearing": -18,
            "zone": "fontainebleau",
            "bdiff_insee_codes": ["77186"],
            "recommended_units": ["ccf", "pompiers", "police", "dragon77", "pyronear"],
            "summary": (
                "Cœur du massif forestier (107 feux BDIFF sur la commune, 159 feux / 72,0 % "
                "sur le massif élargi 12 communes). Forte fréquentation, surveillance optique Pyronear active."
            ),
        },
        {
            "id": "trois_pignons",
            "name": "Massif des Trois-Pignons",
            "aliases": [
                "trois-pignons", "trois pignons", "3 pignons", "noisy-sur-ecole",
                "noisy-sur-école", "arbonne", "vaudoue", "megafeu", "mégafeu", "megafire",
            ],
            "coords": [2.5480, 48.3820],
            "zoom": 13.0,
            "pitch3d": 62,
            "bearing": -12,
            "zone": "fontainebleau",
            "bdiff_insee_codes": ["77339", "77485", "77006", "77001"],
            "recommended_units": ["ccf", "pompiers", "agriculteurs", "dragon77", "police", "pyronear"],
            "summary": (
                "Secteur sableux à pins sylvestres et tourbe, épicentre du mégafeu historique "
                "des 12–13 juillet 2026 (1 960 ha, 48 jours de lutte, 1 000 pompiers, 104 agriculteurs)."
            ),
        },
        {
            "id": "la_faisanderie",
            "name": "La Faisanderie (ONF)",
            "aliases": [
                "la faisanderie", "faisanderie", "onf", "office national des forets", "franchard",
            ],
            "coords": [2.6793, 48.4066],
            "zoom": 13.8,
            "pitch3d": 60,
            "bearing": -25,
            "zone": "fontainebleau",
            "bdiff_insee_codes": ["77186"],
            "recommended_units": ["ccf", "pompiers", "police", "pyronear"],
            "summary": (
                "Pôle forestier ONF à l'ouest de Fontainebleau, flanc est touché lors du mégafeu "
                "de juillet 2026 et corridor clé d'interface forêt-route (RN7 / A6)."
            ),
        },
        {
            "id": "nemours",
            "name": "Nemours",
            "aliases": ["nemours", "vallee du loing", "vallée du loing", "sud massif", "77333"],
            "coords": [2.7187, 48.2633],
            "zoom": 12.8,
            "pitch3d": 58,
            "bearing": 10,
            "zone": "fontainebleau",
            "bdiff_insee_codes": ["77333"],
            "recommended_units": ["ccf", "pompiers", "police", "pyronear"],
            "summary": (
                "2e commune la plus touchée de Seine-et-Marne (12 feux, 2,25 ha BDIFF 2019–2025). "
                "Verrou sud du massif de Fontainebleau et point d'appui CIS Sud."
            ),
        },
        {
            "id": "barbizon",
            "name": "Barbizon",
            "aliases": ["barbizon", "gorges d'apremont", "apremont", "interface nord-ouest", "77022"],
            "coords": [2.6034, 48.4472],
            "zoom": 13.5,
            "pitch3d": 60,
            "bearing": 15,
            "zone": "fontainebleau",
            "bdiff_insee_codes": ["77022"],
            "recommended_units": ["ccf", "police", "pompiers"],
            "summary": (
                "Interface forêt-urbain (WUI) majeure en lisière nord-ouest du massif "
                "(Gorges d'Apremont). Forte vulnérabilité patrimoniale et touristique."
            ),
        },
        {
            "id": "melun_sdis77",
            "name": "Melun — État-Major SDIS 77",
            "aliases": [
                "melun", "sdis", "sdis 77", "sdis77", "etat-major", "état-major",
                "codis", "hq", "commandement", "77288",
            ],
            "coords": [2.6317, 48.5537],
            "zoom": 12.5,
            "pitch3d": 55,
            "bearing": 0,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77288"],
            "recommended_units": ["ccf", "pompiers", "dragon77", "police"],
            "summary": (
                "Siège de l'État-Major et du CODIS 77 (56 avenue de Corbeil, Melun). "
                "Centre névralgique de coordination départementale et d'engagement des renforts."
            ),
        },
        {
            "id": "meaux",
            "name": "Meaux",
            "aliases": ["meaux", "nord 77", "pays de meaux", "vallee de la marne", "77284"],
            "coords": [2.9035, 48.9573],
            "zoom": 12.2,
            "pitch3d": 55,
            "bearing": 0,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77284"],
            "recommended_units": ["ccf", "pompiers", "police"],
            "summary": (
                "Pôle opérationnel Nord Seine-et-Marne (CSP Meaux). Couverture des boisements "
                "de la vallée de la Marne et des interfaces périurbaines nord."
            ),
        },
        {
            "id": "provins",
            "name": "Provins",
            "aliases": ["provins", "est 77", "brie provinoise", "77379"],
            "coords": [3.2845, 48.5629],
            "zoom": 12.5,
            "pitch3d": 55,
            "bearing": -10,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77379"],
            "recommended_units": ["ccf", "agriculteurs", "pompiers"],
            "summary": (
                "Pôle Est du département au cœur des grandes cultures briardes. Point d'appui clé "
                "pour les feux d'espaces naturels/travaux agricoles du Reste 77."
            ),
        },
        {
            "id": "coulommiers",
            "name": "Coulommiers",
            "aliases": ["coulommiers", "centre-est", "grand morin", "77131"],
            "coords": [3.0918, 48.8096],
            "zoom": 12.5,
            "pitch3d": 55,
            "bearing": 0,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77131"],
            "recommended_units": ["ccf", "agriculteurs", "pompiers"],
            "summary": (
                "Pôle Centre-Est (vallée du Grand Morin). Appui rapide vers la Forêt de Crécy "
                "et le plateau de la Brie agricole."
            ),
        },
        {
            "id": "crecy",
            "name": "Forêt de Crécy",
            "aliases": [
                "crecy", "crécy", "foret de crecy", "forêt de crecy",
                "crecy-la-chapelle", "crécy-la-chapelle", "lumigny", "pezarches",
            ],
            "coords": [2.9084, 48.7850],
            "zoom": 12.6,
            "pitch3d": 58,
            "bearing": 5,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77224", "77360", "77264"],
            "recommended_units": ["ccf", "pompiers", "agriculteurs"],
            "summary": (
                "Massif domanial de ~2 200 ha en Brie boisée. 6 feux BDIFF sur les communes "
                "forestières riveraines (Hautefeuille, Pézarches, Lumigny-Nesles-Ormeaux)."
            ),
        },
        {
            "id": "villefermoy",
            "name": "Forêt de Villefermoy",
            "aliases": [
                "villefermoy", "foret de villefermoy", "forêt de villefermoy",
                "chatelet-en-brie", "fontaine-le-port", "echouboulains",
            ],
            "coords": [2.8650, 48.5000],
            "zoom": 12.6,
            "pitch3d": 58,
            "bearing": -8,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77100"],
            "recommended_units": ["ccf", "pompiers", "agriculteurs"],
            "summary": (
                "Grand massif domanial (~2 600 ha) entre Melun et Provins. Corridor forestier "
                "stratégique du Reste 77 à faible densité de capteurs fixes."
            ),
        },
        {
            "id": "armainvilliers",
            "name": "Forêt d'Armainvilliers",
            "aliases": [
                "armainvilliers", "foret d'armainvilliers", "forêt d'armainvilliers",
                "gretz-armainvilliers", "ozoir", "tournan",
            ],
            "coords": [2.7256, 48.7550],
            "zoom": 12.8,
            "pitch3d": 58,
            "bearing": 12,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77350", "77377"],
            "recommended_units": ["ccf", "police", "pompiers"],
            "summary": (
                "Massif périurbain (~1 450 ha) à forte pression urbaine (Ozoir-la-Ferrière, "
                "Gretz-Armainvilliers, Tournan-en-Brie) et axes ferroviaires/RN4."
            ),
        },
        {
            "id": "brie_cerneux",
            "name": "Brie / Cerneux",
            "aliases": ["brie", "cerneux", "brie cerneux", "brie/cerneux", "plateau de brie", "77066"],
            "coords": [3.3433, 48.7110],
            "zoom": 12.8,
            "pitch3d": 56,
            "bearing": 0,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77066"],
            "recommended_units": ["ccf", "agriculteurs", "pompiers"],
            "summary": (
                "Site du 2e plus grand incendie BDIFF 2019–2025 (4,02 ha le 19 juillet 2022). "
                "Illustre la sévérité supérieure (+64,8 % de surface moyenne) du Reste 77."
            ),
        },
        {
            "id": "donnemarie_dontilly",
            "name": "Donnemarie-Dontilly",
            "aliases": [
                "donnemarie", "donnemarie-dontilly", "dontilly", "montois",
                "travaux agricoles", "77159",
            ],
            "coords": [3.1206, 48.4816],
            "zoom": 13.0,
            "pitch3d": 58,
            "bearing": -5,
            "zone": "reste_77",
            "bdiff_insee_codes": ["77159"],
            "recommended_units": ["ccf", "agriculteurs", "pompiers"],
            "summary": (
                "Point chaud critique du Reste 77 : 3 feux pour 4,71 ha (dont 2,50 ha en août 2020 "
                "et 2,20 ha en juillet 2022, tous deux liés à des travaux agricoles)."
            ),
        },
    ]

    locations: list[dict[str, Any]] = []
    for spec in location_specs:
        fires_cnt, ha_sum = site_bdiff_stats(spec["bdiff_insee_codes"])
        locations.append({
            "id": spec["id"],
            "name": spec["name"],
            "aliases": spec["aliases"],
            "coords": spec["coords"],
            "zoom": spec["zoom"],
            "pitch3d": spec["pitch3d"],
            "bearing": spec["bearing"],
            "zone": spec["zone"],
            "summary": spec["summary"],
            "bdiff_insee_codes": spec["bdiff_insee_codes"],
            "bdiff_fires": fires_cnt,
            "bdiff_ha": ha_sum,
            "recommended_units": spec["recommended_units"],
        })

    cis_bases = [
        {
            "id": "csp_fontainebleau",
            "name": "CSP Fontainebleau",
            "type": "CSP",
            "coords": [2.7123, 48.4135],
            "address": "2 Place Orloff, Fontainebleau",
            "sector": "Massif de Fontainebleau / Avon",
        },
        {
            "id": "csp_melun",
            "name": "CSP Melun — Dammarie-les-Lys",
            "type": "CSP",
            "coords": [2.6348, 48.5210],
            "address": "94 Rue Galilée, Dammarie-les-Lys",
            "sector": "Melun / État-Major / Villefermoy Ouest",
        },
        {
            "id": "cis_nemours",
            "name": "CIS Nemours",
            "type": "CIS",
            "coords": [2.7162, 48.2613],
            "address": "Rue d'Égreville, Nemours",
            "sector": "Sud Massif / Vallée du Loing",
        },
        {
            "id": "cis_chapelle_reine",
            "name": "CIS La Chapelle-la-Reine",
            "type": "CIS",
            "coords": [2.5697, 48.3209],
            "address": "9 Rue de Villionneau, La Chapelle-la-Reine",
            "sector": "Trois-Pignons Sud / Achères / Le Vaudoué",
        },
        {
            "id": "cis_moret",
            "name": "CIS Moret-Loing-et-Orvanne",
            "type": "CIS",
            "coords": [2.8174, 48.3740],
            "address": "Place du Champ de Mars, Moret-sur-Loing",
            "sector": "Est Massif / Confluence Seine-Loing",
        },
        {
            "id": "csp_meaux",
            "name": "CSP Meaux",
            "type": "CSP",
            "coords": [2.8977, 48.9596],
            "address": "12 Chemin du Canal, Meaux",
            "sector": "Nord 77 / Vallée de la Marne",
        },
        {
            "id": "cis_provins",
            "name": "CIS Provins",
            "type": "CIS",
            "coords": [3.2942, 48.5546],
            "address": "9 Avenue André Malraux, Provins",
            "sector": "Est 77 / Brie / Cerneux",
        },
        {
            "id": "cis_coulommiers",
            "name": "CIS Coulommiers",
            "type": "CIS",
            "coords": [3.1082, 48.8143],
            "address": "Avenue de Rebais, Coulommiers",
            "sector": "Centre-Est / Forêt de Crécy",
        },
        {
            "id": "cis_donnemarie",
            "name": "CIS Donnemarie-Dontilly",
            "type": "CIS",
            "coords": [3.1431, 48.4795],
            "address": "Route de Provins, Donnemarie-Dontilly",
            "sector": "Montois / Reste 77 Sud-Est",
        },
    ]

    pyronear_towers = [
        {
            "id": "pyronear_denecourt",
            "name": "Tour Denecourt / Croix d'Augas",
            "coords": [2.7262, 48.4338],
            "elevation_m": 136,
            "range_km": 12,
            "status": "active",
            "sector": "Cœur & Est Massif de Fontainebleau, Avon, Samoreau",
        },
        {
            "id": "pyronear_rocher_canon",
            "name": "Rocher Canon / Barbizon",
            "coords": [2.6628, 48.4631],
            "elevation_m": 128,
            "range_km": 12,
            "status": "active",
            "sector": "Nord-Ouest Massif, Gorges d'Apremont, Barbizon, A6 Nord",
        },
        {
            "id": "pyronear_trois_pignons",
            "name": "Trois-Pignons / Noisy-sur-École",
            "coords": [2.5360, 48.3890],
            "elevation_m": 132,
            "range_km": 12,
            "status": "planned_2027",
            "sector": "Massif des Trois-Pignons, Noisy-sur-École, Le Vaudoué, zone mégafeu 2026",
        },
        {
            "id": "pyronear_nemours",
            "name": "Belvédère Sud / Nemours–Larchant",
            "coords": [2.6480, 48.2950],
            "elevation_m": 125,
            "range_km": 12,
            "status": "planned_2027",
            "sector": "Sud Massif, Larchant, Nemours, Recloses, Villiers-sous-Grez",
        },
    ]

    streak = mdf_data["orange_2026_july_streak"]
    megafire_2026 = {
        "name": "Trois-Pignons / Faisanderie",
        "date": "2026-07-12",
        "end_date": "2026-08-29",
        "peat_days": 48,
        "surface_ha": 1960,
        "geodesic_area_ha": round(geodesic_ring_area_ha(MEGAFIRE_2026_RING), 2),
        "mdf_orange_streak": [streak[0], streak[-1]],
        "mdf_orange_streak_days": len(streak),
        "firefighters_mobilized": 1000,
        "farmers_mobilized": 104,
        "farmers_77": 45,
        "farmers_indemnity_eur": 70000,
        "farmers_hourly_eur_ht": 50.0,
        "center": [2.57354, 48.38658],
        "polygon": MEGAFIRE_2026_RING,
    }

    return {
        "department": "77",
        "department_name": "Seine-et-Marne",
        "locations": locations,
        "cis_bases": cis_bases,
        "pyronear_towers": pyronear_towers,
        "megafire_2026": megafire_2026,
    }


def build_offline_geojson(
    bdiff_insee_set: set[str],
    offline: bool = False,
) -> dict[str, Any]:
    """Build lightweight (< 400 KB) prototype/data/communes_77_offline.geojson."""
    features: list[dict[str, Any]] = []

    # 1. Seine-et-Marne department outer boundary
    dept_ring = EMBEDDED_DEPT_77_RING
    dept_source = "embedded_simplified_ign"
    if not offline:
        dept_feat = fetch_json(FRANCE_GEOJSON_DEPT77_URL, timeout=10)
        if (
            isinstance(dept_feat, dict)
            and dept_feat.get("geometry", {}).get("type") == "Polygon"
        ):
            raw_ring = dept_feat["geometry"]["coordinates"][0]
            dept_ring = simplify_ring(raw_ring, eps=0.002, decimals=4, ccw=True)
            dept_source = "france-geojson_ign_simplified_eps0.002"

    features.append({
        "type": "Feature",
        "geometry": {"type": "Polygon", "coordinates": [dept_ring]},
        "properties": {
            "layer": "department",
            "id": "dept_77",
            "code": "77",
            "name": "Seine-et-Marne",
            "source": dept_source,
        },
    })

    # 2. Five verified CCW forest massifs
    for massif in sorted(FOREST_MASSIFS, key=lambda m: m["id"]):
        features.append({
            "type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [massif["ring"]]},
            "properties": {
                "layer": "massif",
                "id": massif["id"],
                "name": massif["name"],
                "zone": massif["zone"],
            },
        })

    # 3. Five key corridors
    for corr in sorted(KEY_CORRIDORS, key=lambda c: c["id"]):
        features.append({
            "type": "Feature",
            "geometry": {"type": "LineString", "coordinates": corr["coords"]},
            "properties": {
                "layer": "corridor",
                "id": corr["id"],
                "name": corr["name"],
                "kind": corr["kind"],
            },
        })

    # 4. Simplified commune outlines for 64 BDIFF + 10 hub communes (when online)
    target_communes = bdiff_insee_set | set(HUB_COMMUNES_INSEE)
    if not offline:
        contours_fc = fetch_json(GEO_API_CONTOURS_URL, timeout=15)
        if isinstance(contours_fc, dict) and isinstance(contours_fc.get("features"), list):
            commune_feats: list[dict[str, Any]] = []
            for feat in contours_fc["features"]:
                props = feat.get("properties", {})
                code = props.get("code", "")
                if code not in target_communes:
                    continue
                geom = feat.get("geometry", {})
                gtype = geom.get("type")
                if gtype == "Polygon":
                    ext = simplify_ring(geom["coordinates"][0], eps=0.002, decimals=4, ccw=True)
                    new_geom = {"type": "Polygon", "coordinates": [ext]}
                elif gtype == "MultiPolygon":
                    polys = [
                        [simplify_ring(poly[0], eps=0.002, decimals=4, ccw=True)]
                        for poly in geom["coordinates"]
                    ]
                    new_geom = {"type": "MultiPolygon", "coordinates": polys}
                else:
                    continue
                commune_feats.append({
                    "type": "Feature",
                    "geometry": new_geom,
                    "properties": {
                        "layer": "commune",
                        "code": code,
                        "name": props.get("nom", ""),
                        "is_bdiff": code in bdiff_insee_set,
                        "is_hub": code in HUB_COMMUNES_INSEE,
                        "zone": "fontainebleau" if code in MASSIF_12_INSEE else "reste_77",
                    },
                })
            commune_feats.sort(key=lambda f: f["properties"]["code"])
            features.extend(commune_feats)

    return {
        "type": "FeatureCollection",
        "features": features,
    }


def _zone_stats(records: list[dict[str, Any]], massif_set: frozenset[str]) -> dict[str, Any]:
    total_n = len(records)
    total_m2 = sum(r["surface_m2"] for r in records)
    fb = [r for r in records if r["insee"] in massif_set]
    r77 = [r for r in records if r["insee"] not in massif_set]

    fb_m2 = sum(r["surface_m2"] for r in fb)
    r77_m2 = sum(r["surface_m2"] for r in r77)
    fb_mean = (fb_m2 / 10000.0) / len(fb)
    r77_mean = (r77_m2 / 10000.0) / len(r77)
    delta_pct = round(100.0 * (r77_mean - fb_mean) / fb_mean, 2)

    return {
        "fontainebleau": {
            "fires": len(fb),
            "pct_fires": round(100.0 * len(fb) / total_n, 2),
            "surface_ha": round(fb_m2 / 10000.0, 4),
            "pct_surface": round(100.0 * fb_m2 / total_m2, 2),
            "mean_ha": round(fb_mean, 4),
            "median_ha": round(statistics.median(r["surface_m2"] for r in fb) / 10000.0, 4),
        },
        "reste_77": {
            "fires": len(r77),
            "pct_fires": round(100.0 * len(r77) / total_n, 2),
            "surface_ha": round(r77_m2 / 10000.0, 4),
            "pct_surface": round(100.0 * r77_m2 / total_m2, 2),
            "mean_ha": round(r77_mean, 4),
            "median_ha": round(statistics.median(r["surface_m2"] for r in r77) / 10000.0, 4),
        },
        "reste_vs_fb_mean_delta_pct": delta_pct,
    }


def build_kpi_roi_summary(
    bdiff_records: list[dict[str, Any]],
    mdf_data: dict[str, Any],
    total_communes_77: int,
) -> dict[str, Any]:
    """Build prototype/data/kpi_roi_summary.json with exact computed aggregates, 5 KPIs, and ROI."""
    total_fires = len(bdiff_records)
    total_m2 = sum(r["surface_m2"] for r in bdiff_records)
    total_ha = round(total_m2 / 10000.0, 4)

    # Yearly breakdown
    yearly: list[dict[str, Any]] = []
    annual_ha_list: list[float] = []
    for yr in range(2019, 2026):
        yr_rows = [r for r in bdiff_records if r["year"] == yr]
        yr_m2 = sum(r["surface_m2"] for r in yr_rows)
        yr_ha = round(yr_m2 / 10000.0, 4)
        annual_ha_list.append(yr_ha)
        yearly.append({
            "year": yr,
            "fires": len(yr_rows),
            "pct_fires": round(100.0 * len(yr_rows) / total_fires, 2),
            "surface_ha": yr_ha,
            "pct_surface": round(100.0 * yr_m2 / total_m2, 2),
            "mean_ha": round(yr_ha / len(yr_rows), 4) if yr_rows else 0.0,
        })

    # Monthly breakdown
    monthly: list[dict[str, Any]] = []
    for m in range(1, 13):
        m_rows = [r for r in bdiff_records if r["month"] == m]
        m_m2 = sum(r["surface_m2"] for r in m_rows)
        monthly.append({
            "month": m,
            "label": MONTH_LABELS_FR[m - 1],
            "fires": len(m_rows),
            "pct_fires": round(100.0 * len(m_rows) / total_fires, 2),
            "surface_ha": round(m_m2 / 10000.0, 4),
            "pct_surface": round(100.0 * m_m2 / total_m2, 2),
            "in_season": 6 <= m <= 9,
        })

    # Hourly breakdown
    hourly: list[dict[str, Any]] = []
    for h in range(24):
        h_rows = [r for r in bdiff_records if r["hour"] == h]
        h_m2 = sum(r["surface_m2"] for r in h_rows)
        hourly.append({
            "hour": h,
            "fires": len(h_rows),
            "pct_fires": round(100.0 * len(h_rows) / total_fires, 2),
            "surface_ha": round(h_m2 / 10000.0, 4),
            "pct_surface": round(100.0 * h_m2 / total_m2, 2),
            "in_window_12_20": 12 <= h <= 19,
        })

    # Weekday breakdown
    weekday: list[dict[str, Any]] = []
    for wd in range(7):
        w_rows = [r for r in bdiff_records if r["weekday"] == wd]
        w_m2 = sum(r["surface_m2"] for r in w_rows)
        weekday.append({
            "weekday": wd,
            "label": WEEKDAY_LABELS_FR[wd],
            "fires": len(w_rows),
            "pct_fires": round(100.0 * len(w_rows) / total_fires, 2),
            "surface_ha": round(w_m2 / 10000.0, 4),
            "pct_surface": round(100.0 * w_m2 / total_m2, 2),
        })

    # Causes breakdown
    causes_counter = Counter(r["nature"] for r in bdiff_records)
    causes_m2: dict[str, int] = defaultdict(int)
    for r in bdiff_records:
        causes_m2[r["nature"]] += r["surface_m2"]
    causes = [
        {
            "key": k,
            "label": k if k else "Non renseignée",
            "fires": cnt,
            "pct_fires": round(100.0 * cnt / total_fires, 2),
            "surface_ha": round(causes_m2[k] / 10000.0, 4),
            "pct_surface": round(100.0 * causes_m2[k] / total_m2, 2),
        }
        for k, cnt in sorted(causes_counter.items(), key=lambda kv: (-kv[1], kv[0]))
    ]

    # Precision breakdown
    prec_counter = Counter(r["precision_surface"] for r in bdiff_records)
    precision_surface = [
        {
            "label": k if k else "Non renseignée",
            "fires": cnt,
            "pct_fires": round(100.0 * cnt / total_fires, 2),
        }
        for k, cnt in sorted(prec_counter.items(), key=lambda kv: (-kv[1], kv[0]))
    ]

    # Top 10 fires by surface
    top_fires = [
        {
            "id": r["id"],
            "date": r["date"],
            "commune": r["commune"],
            "insee": r["insee"],
            "zone": r["zone"],
            "surface_ha": r["surface_ha"],
            "nature": r["nature"] if r["nature"] else "Non renseignée",
        }
        for r in sorted(bdiff_records, key=lambda x: (-x["surface_m2"], x["date"], x["id"]))[:10]
    ]

    fires_under_1ha = sum(1 for r in bdiff_records if r["surface_m2"] < 10000)
    out_of_season_fires = sum(1 for r in bdiff_records if not r["in_season"])
    april_fires = sum(1 for r in bdiff_records if r["month"] == 4)
    mar_oct_rows = [r for r in bdiff_records if 3 <= r["month"] <= 10]
    mar_oct_m2 = sum(r["surface_m2"] for r in mar_oct_rows)
    w13_20_rows = [r for r in bdiff_records if 13 <= r["hour"] <= 19]
    w13_20_m2 = sum(r["surface_m2"] for r in w13_20_rows)
    w12_20_rows = [r for r in bdiff_records if r["in_window_12_20"]]
    w12_20_m2 = sum(r["surface_m2"] for r in w12_20_rows)
    tue_wed_fires = sum(1 for r in bdiff_records if r["weekday"] in (1, 2))
    missing_causes_fires = sum(1 for r in bdiff_records if not r["nature"])
    populated_stand = sum(1 for r in bdiff_records if r["stand_type"])

    zone_12 = _zone_stats(bdiff_records, MASSIF_12_INSEE)
    zone_11 = _zone_stats(bdiff_records, MASSIF_11_INSEE)

    fd_mat = mdf_data["matrix_2024_2025"]["fire_days"]
    y25 = mdf_data["years"]["2025"]
    y26 = mdf_data["years"]["2026"]

    kpis = [
        {
            "id": "K03",
            "short_label": "Surface brûlée",
            "title": "Surface brûlée annuelle (Médiane vs Rupture 2026)",
            "value_primary": f"{round(statistics.median(annual_ha_list), 2)} ha/an",
            "value_secondary": "1 960 ha (2026, 37× cumul 7 ans)",
            "target": "Maintenir médiane < 5 ha/an et éviter tout franchissement > 100 ha",
            "racer_note": "Médiane 2019–2025 robuste aux extrêmes + suivi rupture 2026 (1 960 ha).",
        },
        {
            "id": "K06",
            "short_label": "Couverture",
            "title": "Couverture opérationnelle (incluant hors-saison)",
            "value_primary": f"{fd_mat['pct_jaune_full_year']}% → {round(100.0 * len(mar_oct_rows) / total_fires, 1)}%",
            "value_secondary": f"MDF Orange {fd_mat['pct_orange_full_year']} % | Hors juin–sept {round(100.0 * out_of_season_fires / total_fires, 1)} %",
            "target": "Extension Mars–Octobre couvrant 96,8 % des feux (dont 38 en avril)",
            "racer_note": "Corrige l'angle mort hors juin–septembre et la couverture 0 % de l'Orange seul.",
        },
        {
            "id": "K07",
            "short_label": "Fenêtre 12h–20h",
            "title": "Efficience fenêtre horaire & maîtrise mobilisation",
            "value_primary": f"{round(100.0 * w12_20_m2 / total_m2, 2)}% surf.",
            "value_secondary": f"{round(100.0 * len(w12_20_rows) / total_fires, 1)} % feux en 8h/j | MDF {y25['jaune'] + y25['orange']} j → {y26['jaune'] + y26['orange']} j",
            "target": "Ciblage 12h–20h (Option C) : 150–250 k€/saison vs 800 k€–1,07 M€",
            "racer_note": "Divise par 3 le temps de garde vs 24h/24 tout en captant 90,25 % des surfaces.",
        },
        {
            "id": "K09",
            "short_label": "Attaque < 1 ha",
            "title": "Attaque initiale < 1 ha (proxy TCI_10)",
            "value_primary": f"{round(100.0 * fires_under_1ha / total_fires, 1)}%",
            "value_secondary": f"{fires_under_1ha}/{total_fires} feux < 1 ha | Pyronear -20 min (avril 2026)",
            "target": "Maintenir > 95 % des feux contenus < 1 ha (détection < 10 min)",
            "racer_note": "Proxy robuste faute de timestamps TCI_10 complets dans BDIFF.",
        },
        {
            "id": "Concentration",
            "short_label": "Dualité 77",
            "title": "Concentration Massif Fontainebleau vs Reste 77",
            "value_primary": f"{zone_12['fontainebleau']['pct_fires']}% / +{zone_12['reste_vs_fb_mean_delta_pct']}%",
            "value_secondary": "72,0 % feux Massif (12 comm.) | Reste 77 +64,8 % surf. moy.",
            "target": "Double couverture : détection fine Massif + pré-positionnement agile Reste 77",
            "racer_note": "Évite de sacrifier le Reste 77 (6 des 10 plus gros feux BDIFF).",
        },
    ]

    roi_references = {
        "arrete_spv_date": "2026-09-29",
        "arrete_spv_label": "Arrêté du 29 septembre 2026 (indemnités horaires SPV)",
        "spv_hourly_eur_min": 8.77,
        "spv_hourly_eur_max": 13.21,
        "spv_hourly_eur_avg": 10.50,
        "farmer_hourly_eur_ht": 50.0,
        "farmer_megafire_2026_indemnity_eur": 70000,
        "farmer_megafire_2026_count_77": 45,
        "farmer_megafire_2026_count_total": 104,
        "megafire_2026_surface_ha": 1960,
        "megafire_2026_firefighters": 1000,
        "megafire_2026_peat_days": 48,
    }

    roi_options = [
        {
            "id": "option_a",
            "name": "Option A — MDF Orange seul (24h/24)",
            "recommended": False,
            "trigger": "Météo des forêts niveau Orange uniquement (juin–septembre)",
            "window": "24h/24",
            "days_2025": y25["orange"],
            "days_2026": y26["orange"],
            "cost_2025_eur_range": [8400, 12700],
            "cost_2026_eur_range": [227000, 342000],
            "coverage_2024_2025_fire_days_pct": fd_mat["pct_orange_full_year"],
            "verdict": (
                "Rejetée : 0 % de couverture sur 2024–2025, aveugle hors saison (34,4 % des feux) "
                "et sur les départs de feux courants."
            ),
        },
        {
            "id": "option_b",
            "name": "Option B — MDF Jaune + Orange (24h/24, 40 SPV)",
            "recommended": False,
            "trigger": "Météo des forêts Jaune ou Orange (juin–septembre)",
            "window": "24h/24",
            "days_2025": y25["jaune"] + y25["orange"],
            "days_2026": y26["jaune"] + y26["orange"],
            "cost_2025_eur_range": [185000, 279000],
            "cost_2026_eur_range": [800000, 1070000],
            "coverage_2024_2025_fire_days_pct": fd_mat["pct_jaune_full_year"],
            "verdict": (
                "Rejetée : explosion budgétaire en été sec 2026 (89 jours = 800 k€–1,07 M€/saison, "
                "non soutenable CASDIS) tout en restant aveugle d'octobre à mai."
            ),
        },
        {
            "id": "option_c",
            "name": "Option C — Dispositif gradué N1/N2/N3 (12h–20h, Mars–Octobre)",
            "recommended": True,
            "trigger": "IDOT-77 White-Box territorialisé (Massif + Reste 77) + MDF + Pyronear",
            "window": "12h–20h (8h/j)",
            "days_2025": 45,
            "days_2026": 75,
            "cost_season_eur_range": [150000, 250000],
            "savings_vs_option_b_pct_range": [65, 75],
            "surface_coverage_window_pct": round(100.0 * w12_20_m2 / total_m2, 2),
            "fire_coverage_mar_oct_pct": round(100.0 * len(mar_oct_rows) / total_fires, 2),
            "verdict": (
                "Recommandée : 150–250 k€/saison (-65 % à -75 % vs Option B), capte 90,25 % des surfaces "
                "(12h–20h) et 96,8 % des feux (Mars–Octobre), amortie par l'évitement d'un seul mégafeu (> plusieurs M€)."
            ),
        },
    ]

    return {
        "total_fires": total_fires,
        "total_m2": total_m2,
        "total_ha": total_ha,
        "mean_ha": round(total_ha / total_fires, 4),
        "median_ha": round(statistics.median(r["surface_m2"] for r in bdiff_records) / 10000.0, 4),
        "median_annual_ha": round(statistics.median(annual_ha_list), 4),
        "mean_annual_ha": round(sum(annual_ha_list) / len(annual_ha_list), 4),
        "fires_under_1ha": fires_under_1ha,
        "pct_under_1ha": round(100.0 * fires_under_1ha / total_fires, 2),
        "unique_communes_affected": len({r["insee"] for r in bdiff_records}),
        "total_communes_77": total_communes_77,
        "out_of_season_fires": out_of_season_fires,
        "pct_out_of_season": round(100.0 * out_of_season_fires / total_fires, 2),
        "april_fires": april_fires,
        "march_october_fires": len(mar_oct_rows),
        "pct_march_october_fires": round(100.0 * len(mar_oct_rows) / total_fires, 2),
        "pct_march_october_surface": round(100.0 * mar_oct_m2 / total_m2, 2),
        "window_13_20_fires": len(w13_20_rows),
        "pct_window_13_20_fires": round(100.0 * len(w13_20_rows) / total_fires, 2),
        "pct_window_13_20_surface": round(100.0 * w13_20_m2 / total_m2, 2),
        "window_12_20_fires": len(w12_20_rows),
        "pct_window_12_20_fires": round(100.0 * len(w12_20_rows) / total_fires, 2),
        "window_12_20_ha": round(w12_20_m2 / 10000.0, 4),
        "pct_window_12_20_surface": round(100.0 * w12_20_m2 / total_m2, 2),
        "tue_wed_fires": tue_wed_fires,
        "pct_tue_wed": round(100.0 * tue_wed_fires / total_fires, 2),
        "missing_causes_fires": missing_causes_fires,
        "pct_missing_causes": round(100.0 * missing_causes_fires / total_fires, 2),
        "populated_stand_type_pct": round(100.0 * populated_stand / total_fires, 2),
        "yearly": yearly,
        "monthly": monthly,
        "hourly": hourly,
        "weekday": weekday,
        "causes": causes,
        "precision_surface": precision_surface,
        "top_fires": top_fires,
        "zone_split": {
            "massif_12_communes": zone_12,
            "massif_11_communes_excl_samoreau": zone_11,
        },
        "mdf_summary": {
            "years": mdf_data["years"],
            "orange_2026_july_streak_days": len(mdf_data["orange_2026_july_streak"]),
            "matrix_2024_2025": mdf_data["matrix_2024_2025"],
        },
        "kpis": kpis,
        "roi_references": roi_references,
        "roi_options": roi_options,
    }


def build_all(raw_dir: Path, out_dir: Path, offline: bool = False) -> dict[str, Path]:
    """Run the full deterministic M1 ETL pipeline and emit all 5 JSON/GeoJSON artifacts."""
    communes_77 = load_communes_77(raw_dir)
    bdiff_records = parse_bdiff(raw_dir, communes_77)
    centroids = load_centroids(offline=offline)

    bdiff_geojson = build_bdiff_geojson(bdiff_records, centroids)
    mdf_json = build_mdf_json(raw_dir, bdiff_records)
    sites_json = build_sites_77_json(bdiff_records, mdf_json)
    offline_geojson = build_offline_geojson(
        bdiff_insee_set={r["insee"] for r in bdiff_records},
        offline=offline,
    )
    kpi_roi_json = build_kpi_roi_summary(
        bdiff_records=bdiff_records,
        mdf_data=mdf_json,
        total_communes_77=len(communes_77),
    )

    outputs = {
        "bdiff_fires": out_dir / "bdiff_fires.geojson",
        "mdf_2024_2026": out_dir / "mdf_2024_2026.json",
        "sites_77": out_dir / "sites_77.json",
        "communes_77_offline": out_dir / "communes_77_offline.geojson",
        "kpi_roi_summary": out_dir / "kpi_roi_summary.json",
    }

    write_json(outputs["bdiff_fires"], bdiff_geojson, compact=False)
    write_json(outputs["mdf_2024_2026"], mdf_json, compact=False)
    write_json(outputs["sites_77"], sites_json, compact=False)
    write_json(outputs["communes_77_offline"], offline_geojson, compact=True)
    write_json(outputs["kpi_roi_summary"], kpi_roi_json, compact=False)
    return outputs


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build verified SDIS 77 JSON/GeoJSON datasets from raw official archives."
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=DEFAULT_RAW_DIR,
        help="Directory containing raw BDIFF, MDF, and INSEE files.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output directory for generated prototype/data/ artifacts.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip live HTTPS fetches and use embedded IGN/INSEE fallbacks.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    outputs = build_all(args.raw_dir, args.out_dir, offline=args.offline)
    for name, path in outputs.items():
        size_kb = path.stat().st_size / 1024.0
        print(f"Wrote {name:20s} -> {path} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
