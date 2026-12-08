"""Independent unit & fidelity tests for the M1 SDIS 77 data pipeline.

Pure Python 3 standard library (`unittest`).
Run via:
    python3 -m unittest discover -s tests/unit -v
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
import os
from datetime import date, datetime, timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = REPO_ROOT / "prototype" / "data"
BUILD_SCRIPT = REPO_ROOT / "scripts" / "build_data.py"
RAW_DIR = Path(os.environ.get("FIREWALL_RAW_DATA_DIR", str(REPO_ROOT / "data" / "raw")))

MASSIF_12_INSEE = frozenset({
    "77186", "77333", "77339", "77485", "77244", "77006",
    "77312", "77520", "77386", "77014", "77001", "77442",
})

EXPECTED_FILES = [
    "bdiff_fires.geojson",
    "mdf_2024_2026.json",
    "sites_77.json",
    "communes_77_offline.geojson",
    "kpi_roi_summary.json",
]

FORBIDDEN_STALE_PATTERNS = [
    "315 ha",
    "315,0",
    "161 feux",
    "147 feux",
    "240 jours",
    "35.7%",
    "35,7%",
    "82.1%",
    "82,1%",
]


def _read_raw_bdiff() -> list[dict]:
    rows = []
    with open(RAW_DIR / "bdiff" / "Incendies.csv", encoding="utf-8-sig", newline="") as f:
        for _ in range(3):
            next(f)
        for row in csv.DictReader(f, delimiter=";"):
            dt = datetime.strptime(row["Date de première alerte"].strip(), "%Y-%m-%d %H:%M:%S")
            rows.append({
                "id": f"{int(row['Année'].strip())}-{row['Numéro'].strip()}",
                "year": int(row["Année"].strip()),
                "date": dt.strftime("%Y-%m-%dT%H:%M:%S"),
                "date_day": dt.strftime("%Y-%m-%d"),
                "month": dt.month,
                "hour": dt.hour,
                "weekday": dt.weekday(),
                "insee": row["Code INSEE"].strip(),
                "commune": row["Nom de la commune"].strip(),
                "surface_m2": int(row["Surface parcourue (m2)"].strip()),
                "nature": row.get("Nature", "").strip(),
                "stand_type": row.get("Type de peuplement", "").strip(),
            })
    return rows


def _read_raw_mdf(year: int) -> list[dict]:
    rows = []
    with gzip.open(RAW_DIR / f"mdf_{year}.csv.gz", mode="rt", encoding="utf-8-sig", newline="") as f:
        header = f.readline()
        delim = ";" if ";" in header else ","
        f.seek(0)
        for row in csv.DictReader(f, delimiter=delim):
            if row["num_dep"].strip().lstrip("0") != "77":
                continue
            pub = date.fromisoformat(row["date"].strip()[:10])
            rows.append({
                "pub_date": pub.isoformat(),
                "valid_date": (pub + timedelta(days=1)).isoformat(),
                "niveau_j1": int(row["niveau_j1"].strip()),
                "niveau_j2": int(row["niveau_j2"].strip()),
            })
    rows.sort(key=lambda r: r["valid_date"])
    return rows


def _signed_area(ring: list[list[float]]) -> float:
    s = 0.0
    for i in range(len(ring) - 1):
        s += ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
    return s / 2.0


def _geodesic_area_ha(ring: list[list[float]]) -> float:
    a = 6378137.0
    f = 1.0 / 298.257223563
    e2 = 2.0 * f - f * f
    pts = ring[:-1] if ring[0] == ring[-1] else ring
    lat0 = math.radians(sum(p[1] for p in pts) / len(pts))
    sin_lat, cos_lat = math.sin(lat0), math.cos(lat0)
    n_rad = a / math.sqrt(1.0 - e2 * sin_lat * sin_lat)
    m_rad = a * (1.0 - e2) / ((1.0 - e2 * sin_lat * sin_lat) ** 1.5)
    xy = [(math.radians(p[0]) * n_rad * cos_lat, math.radians(p[1]) * m_rad) for p in ring]
    s = 0.0
    for i in range(len(xy) - 1):
        s += xy[i][0] * xy[i + 1][1] - xy[i + 1][0] * xy[i][1]
    return abs(s) / 2.0 / 10000.0


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class TestDataPipelineM1(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_bdiff = _read_raw_bdiff()
        cls.raw_communes = json.loads((RAW_DIR / "communes_77.json").read_text(encoding="utf-8"))
        cls.raw_commune_codes = {c["code"] for c in cls.raw_communes}
        cls.raw_mdf = {yr: _read_raw_mdf(yr) for yr in (2024, 2025, 2026)}

    def test_01_all_five_artifacts_exist_and_valid_json(self) -> None:
        for filename in EXPECTED_FILES:
            path = DATA_DIR / filename
            self.assertTrue(path.is_file(), f"Missing artifact: {path}")
            self.assertGreater(path.stat().st_size, 0, f"Empty artifact: {path}")
            parsed = json.loads(path.read_text(encoding="utf-8"))
            self.assertIsInstance(parsed, dict)

    def test_02_bdiff_fires_geojson_count_schema_and_aggregates(self) -> None:
        data = json.loads((DATA_DIR / "bdiff_fires.geojson").read_text(encoding="utf-8"))
        self.assertEqual(data["type"], "FeatureCollection")
        features = data["features"]
        self.assertEqual(len(features), 221)
        self.assertEqual(len(features), len(self.raw_bdiff))

        required_props = {
            "id": str,
            "year": int,
            "date": str,
            "month": int,
            "hour": int,
            "weekday": int,
            "insee": str,
            "commune": str,
            "surface_m2": int,
            "surface_ha": float,
            "nature": str,
            "zone": str,
            "in_season": bool,
            "in_window_12_20": bool,
            "centroid_lon": float,
            "centroid_lat": float,
        }

        ids = []
        sort_keys = []
        for feat in features:
            self.assertEqual(feat["type"], "Feature")
            self.assertEqual(feat["geometry"]["type"], "Point")
            coords = feat["geometry"]["coordinates"]
            self.assertEqual(len(coords), 2)
            props = feat["properties"]
            for key, typ in required_props.items():
                self.assertIn(key, props)
                self.assertIsInstance(props[key], typ, f"Bad type for {key}: {type(props[key])}")
            self.assertIn(props["zone"], ("fontainebleau", "reste_77"))
            self.assertIn(props["insee"], self.raw_commune_codes)
            ids.append(props["id"])
            sort_keys.append((props["date"], props["id"]))

        self.assertEqual(len(set(ids)), 221)
        self.assertEqual(sort_keys, sorted(sort_keys), "BDIFF features must be sorted by (date, id)")

        # Cross-check exact aggregates against raw CSV
        self.assertEqual(sum(f["properties"]["surface_m2"] for f in features), 529133)
        self.assertEqual(sum(r["surface_m2"] for r in self.raw_bdiff), 529133)
        self.assertEqual(sum(1 for f in features if f["properties"]["surface_m2"] < 10000), 206)
        self.assertEqual(sum(1 for f in features if not f["properties"]["in_season"]), 76)
        self.assertEqual(sum(1 for f in features if f["properties"]["month"] == 4), 38)
        self.assertEqual(sum(1 for f in features if f["properties"]["in_window_12_20"]), 148)
        w12_m2 = sum(f["properties"]["surface_m2"] for f in features if f["properties"]["in_window_12_20"])
        self.assertAlmostEqual(w12_m2 / 10000.0, 47.7557, places=4)

        fb_feats = [f for f in features if f["properties"]["zone"] == "fontainebleau"]
        r77_feats = [f for f in features if f["properties"]["zone"] == "reste_77"]
        self.assertEqual(len(fb_feats), 159)
        self.assertEqual(len(r77_feats), 62)
        self.assertAlmostEqual(sum(f["properties"]["surface_m2"] for f in fb_feats) / 10000.0, 32.2105, places=4)
        self.assertAlmostEqual(sum(f["properties"]["surface_m2"] for f in r77_feats) / 10000.0, 20.7028, places=4)

    def test_03_bdiff_geospatial_bounds_and_jitter(self) -> None:
        data = json.loads((DATA_DIR / "bdiff_fires.geojson").read_text(encoding="utf-8"))
        features = data["features"]
        counts = Counter(f["properties"]["insee"] for f in features)
        self.assertEqual(len(counts), 64)

        for feat in features:
            lon, lat = feat["geometry"]["coordinates"]
            clon = feat["properties"]["centroid_lon"]
            clat = feat["properties"]["centroid_lat"]
            self.assertGreaterEqual(lon, 2.3)
            self.assertLessEqual(lon, 3.6)
            self.assertGreaterEqual(lat, 48.0)
            self.assertLessEqual(lat, 49.2)
            dist = math.hypot(lon - clon, lat - clat)
            if counts[feat["properties"]["insee"]] == 1:
                self.assertEqual(dist, 0.0)
            else:
                self.assertGreaterEqual(dist, 0.000399)
                self.assertLessEqual(dist, 0.004001)

    def test_04_mdf_2024_2026_schema_counts_sorting_and_matrix(self) -> None:
        mdf = json.loads((DATA_DIR / "mdf_2024_2026.json").read_text(encoding="utf-8"))

        # Exact yearly counts independently verified from raw .csv.gz
        expected_years = {
            "2024": (120, 120, 0, 0, 0),
            "2025": (120, 98, 21, 1, 0),
            "2026": (131, 42, 62, 27, 0),
        }
        for yr_str, (tot, v, j, o, r) in expected_years.items():
            raw_rows = self.raw_mdf[int(yr_str)]
            raw_c = Counter(row["niveau_j1"] for row in raw_rows)
            self.assertEqual((len(raw_rows), raw_c[1], raw_c[2], raw_c[3], raw_c[4]), (tot, v, j, o, r))
            y = mdf["years"][yr_str]
            self.assertEqual((y["total"], y["vert"], y["jaune"], y["orange"], y["rouge"]), (tot, v, j, o, r))

            # Strictly ascending valid_date (specifically catches unsorted mdf_2024.csv.gz)
            daily = mdf["daily"][yr_str]
            self.assertEqual(len(daily), tot)
            vdates = [d["valid_date"] for d in daily]
            self.assertEqual(vdates, sorted(vdates), f"Unsorted daily array for {yr_str}")
            self.assertEqual(len(set(vdates)), tot)

        self.assertEqual(mdf["daily"]["2024"][0]["valid_date"], "2024-06-04")
        self.assertEqual(mdf["daily"]["2024"][-1]["valid_date"], "2024-10-01")

        # 11-day July 2026 Orange streak
        streak = mdf["orange_2026_july_streak"]
        self.assertEqual(len(streak), 11)
        self.assertEqual(streak[0], "2026-07-05")
        self.assertEqual(streak[-1], "2026-07-15")
        self.assertEqual(len(mdf["orange_2026_all_dates"]), 27)

        # Independent recomputation of 2024-2025 BDIFF x MDF cross-tab
        mdf_lookup = {
            row["valid_date"]: row["niveau_j1"]
            for yr in (2024, 2025)
            for row in self.raw_mdf[yr]
        }
        fires_24_25 = [r for r in self.raw_bdiff if r["year"] in (2024, 2025)]
        fire_days = sorted({r["date_day"] for r in fires_24_25})
        fd_in = [d for d in fire_days if d in mdf_lookup]
        fd_mat = mdf["matrix_2024_2025"]["fire_days"]
        self.assertEqual(fd_mat["total"], len(fire_days))
        self.assertEqual(fd_mat["total"], 56)
        self.assertEqual(fd_mat["in_campaign"], len(fd_in))
        self.assertEqual(fd_mat["in_campaign"], 30)
        self.assertEqual(fd_mat["out_campaign"], 26)
        self.assertEqual(fd_mat["vert"], 24)
        self.assertEqual(fd_mat["jaune"], 6)
        self.assertEqual(fd_mat["orange"], 0)
        self.assertEqual(fd_mat["pct_jaune_in_campaign"], 20.0)
        self.assertEqual(fd_mat["pct_jaune_full_year"], 10.71)
        self.assertEqual(fd_mat["pct_orange_in_campaign"], 0.0)

        f_mat = mdf["matrix_2024_2025"]["fires"]
        self.assertEqual(f_mat["total"], len(fires_24_25))
        self.assertEqual(f_mat["total"], 65)
        self.assertEqual(f_mat["in_campaign"], 36)
        self.assertEqual(f_mat["out_campaign"], 29)
        self.assertEqual(f_mat["vert"], 26)
        self.assertEqual(f_mat["jaune"], 10)
        self.assertEqual(f_mat["orange"], 0)

    def test_05_sites_77_schema_and_megafire_area(self) -> None:
        sites = json.loads((DATA_DIR / "sites_77.json").read_text(encoding="utf-8"))
        self.assertEqual(len(sites["locations"]), 14)
        self.assertEqual(len(sites["cis_bases"]), 9)
        self.assertEqual(len(sites["pyronear_towers"]), 4)

        expected_loc_ids = {
            "fontainebleau", "trois_pignons", "la_faisanderie", "nemours", "barbizon",
            "melun_sdis77", "meaux", "provins", "coulommiers", "crecy",
            "villefermoy", "armainvilliers", "brie_cerneux", "donnemarie_dontilly",
        }
        actual_loc_ids = {loc["id"] for loc in sites["locations"]}
        self.assertEqual(actual_loc_ids, expected_loc_ids)

        # Verify dynamic BDIFF stats per location against raw CSV
        for loc in sites["locations"]:
            for key in ("id", "name", "aliases", "coords", "zoom", "pitch3d", "bearing", "zone", "summary", "bdiff_fires", "bdiff_ha", "recommended_units"):
                self.assertIn(key, loc)
            lon, lat = loc["coords"]
            self.assertTrue(2.3 <= lon <= 3.6 and 48.0 <= lat <= 49.2)
            codes = set(loc["bdiff_insee_codes"])
            matched = [r for r in self.raw_bdiff if r["insee"] in codes]
            self.assertEqual(loc["bdiff_fires"], len(matched))
            self.assertAlmostEqual(loc["bdiff_ha"], round(sum(r["surface_m2"] for r in matched) / 10000.0, 4), places=4)

        # Verify megafire 2026 polygon
        mf = sites["megafire_2026"]
        self.assertEqual(mf["surface_ha"], 1960)
        self.assertEqual(mf["date"], "2026-07-12")
        ring = mf["polygon"]
        self.assertEqual(ring[0], ring[-1], "Megafire ring must be closed")
        self.assertGreater(_signed_area(ring), 0.0, "Megafire ring must be CCW (RFC 7946)")
        area_ha = _geodesic_area_ha(ring)
        self.assertGreaterEqual(area_ha, 1900.0)
        self.assertLessEqual(area_ha, 2020.0)

    def test_06_communes_77_offline_size_and_validity(self) -> None:
        path = DATA_DIR / "communes_77_offline.geojson"
        size_bytes = path.stat().st_size
        self.assertLess(size_bytes, 400_000, f"Offline GeoJSON too large: {size_bytes} bytes")

        fc = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(fc["type"], "FeatureCollection")
        layers = Counter(f["properties"]["layer"] for f in fc["features"])
        self.assertEqual(layers["department"], 1)
        self.assertEqual(layers["massif"], 5)
        self.assertEqual(layers["corridor"], 5)

        massif_ids = {f["properties"]["id"] for f in fc["features"] if f["properties"]["layer"] == "massif"}
        self.assertEqual(massif_ids, {"fontainebleau", "trois_pignons", "crecy", "villefermoy", "armainvilliers"})

        for f in fc["features"]:
            if f["properties"]["layer"] in ("department", "massif"):
                ring = f["geometry"]["coordinates"][0]
                self.assertEqual(ring[0], ring[-1])
                self.assertGreater(_signed_area(ring), 0.0, f"Ring not CCW: {f['properties']}")

    def test_07_kpi_roi_summary_accuracy_and_no_forbidden_stale_numbers(self) -> None:
        summary = json.loads((DATA_DIR / "kpi_roi_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["total_fires"], 221)
        self.assertEqual(summary["total_m2"], 529133)
        self.assertEqual(summary["total_ha"], 52.9133)
        self.assertEqual(summary["fires_under_1ha"], 206)
        self.assertEqual(summary["pct_under_1ha"], 93.21)
        self.assertEqual(summary["out_of_season_fires"], 76)
        self.assertEqual(summary["pct_out_of_season"], 34.39)
        self.assertEqual(summary["april_fires"], 38)
        self.assertEqual(summary["window_13_20_fires"], 139)
        self.assertEqual(summary["pct_window_13_20_fires"], 62.9)
        self.assertEqual(summary["window_12_20_fires"], 148)
        self.assertEqual(summary["pct_window_12_20_fires"], 66.97)
        self.assertEqual(summary["pct_window_12_20_surface"], 90.25)
        self.assertEqual(summary["tue_wed_fires"], 78)
        self.assertEqual(summary["pct_tue_wed"], 35.29)
        self.assertEqual(summary["missing_causes_fires"], 116)
        self.assertEqual(summary["pct_missing_causes"], 52.49)
        self.assertEqual(summary["populated_stand_type_pct"], 0.0)
        self.assertEqual(summary["total_communes_77"], 507)
        self.assertEqual(summary["unique_communes_affected"], 64)

        self.assertEqual(len(summary["yearly"]), 7)
        self.assertEqual(len(summary["monthly"]), 12)
        self.assertEqual(len(summary["hourly"]), 24)
        self.assertEqual(len(summary["weekday"]), 7)
        self.assertEqual(len(summary["top_fires"]), 10)

        z12 = summary["zone_split"]["massif_12_communes"]
        self.assertEqual(z12["fontainebleau"]["fires"], 159)
        self.assertEqual(z12["reste_77"]["fires"], 62)
        self.assertEqual(z12["reste_vs_fb_mean_delta_pct"], 64.83)

        z11 = summary["zone_split"]["massif_11_communes_excl_samoreau"]
        self.assertEqual(z11["fontainebleau"]["fires"], 158)
        self.assertEqual(z11["reste_77"]["fires"], 63)

        kpi_ids = [k["id"] for k in summary["kpis"]]
        self.assertEqual(kpi_ids, ["K03", "K06", "K07", "K09", "Concentration"])

        ref = summary["roi_references"]
        self.assertEqual(ref["arrete_spv_date"], "2026-09-29")
        self.assertEqual(ref["spv_hourly_eur_min"], 8.77)
        self.assertEqual(ref["spv_hourly_eur_max"], 13.21)
        self.assertEqual(ref["farmer_hourly_eur_ht"], 50.0)
        self.assertEqual(ref["farmer_megafire_2026_indemnity_eur"], 70000)

        opt_ids = [o["id"] for o in summary["roi_options"]]
        self.assertEqual(opt_ids, ["option_a", "option_b", "option_c"])
        self.assertTrue(summary["roi_options"][2]["recommended"])

        # Scan ALL 5 generated files for forbidden stale numbers
        for filename in EXPECTED_FILES:
            text = (DATA_DIR / filename).read_text(encoding="utf-8")
            for pattern in FORBIDDEN_STALE_PATTERNS:
                self.assertNotIn(
                    pattern,
                    text,
                    f"Forbidden stale pattern {pattern!r} found in {filename}",
                )

    def test_08_build_data_byte_for_byte_determinism_and_offline_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
            for out_dir in (tmp1, tmp2):
                res = subprocess.run(
                    [sys.executable, str(BUILD_SCRIPT), "--offline", "--out-dir", out_dir],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertEqual(res.returncode, 0)

            for filename in EXPECTED_FILES:
                p1 = Path(tmp1) / filename
                p2 = Path(tmp2) / filename
                self.assertEqual(_sha256(p1), _sha256(p2), f"Non-deterministic offline output: {filename}")

            # Offline fallback GeoJSON must also be valid and < 400 KB
            offline_geo = Path(tmp1) / "communes_77_offline.geojson"
            self.assertLess(offline_geo.stat().st_size, 400_000)

            # All 4 core data artifacts must be byte-for-byte identical between online and --offline
            for filename in ("bdiff_fires.geojson", "mdf_2024_2026.json", "sites_77.json", "kpi_roi_summary.json"):
                self.assertEqual(
                    _sha256(Path(tmp1) / filename),
                    _sha256(DATA_DIR / filename),
                    f"Online vs --offline mismatch on {filename}",
                )

    def test_09_analyse_interface_script_compiles_and_is_not_hardcoded_46(self) -> None:
        script = REPO_ROOT / "scripts" / "analyse_interface_habitat_foret_consolidee.py"
        self.assertTrue(script.is_file(), f"Missing script: {script}")
        res = subprocess.run(
            [sys.executable, "-m", "py_compile", str(script)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, f"py_compile failed: {res.stderr}")
        source = script.read_text(encoding="utf-8")
        self.assertNotIn("!= 46", source)
        self.assertNotIn("/46", source)
        self.assertNotIn("interface-habitat-foret-46-communes.csv", source)


if __name__ == "__main__":
    unittest.main()
