"""Pipeline complet 1-clic SDIS 77 (Telechargement API/Open Data -> Gold -> Enrichissements).

Usage depuis la racine du depot :
    python scripts/run_all.py

Puis lancer le dashboard :
    streamlit run scripts/app_sdis77.py
"""
from __future__ import annotations

import gzip
import http.cookiejar
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIPE_DIR = ROOT / "scripts" / "pipeline_modelisation"
RAW_DIR = PIPE_DIR / "data" / "raw"
INSEE_DIR = ROOT / "data" / "externes" / "insee"

METEO_URLS = {
    "mdf_2024.csv.gz": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2024.csv.gz",
    "mdf_2025.csv.gz": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2025.csv.gz",
    "mdf_2026.csv.gz": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2026.csv.gz",
}
COMMUNES_URL = "https://etalab-datasets.geo.data.gouv.fr/contours-administratifs/latest/geojson/communes-50m.geojson.gz"
BDFORET_URL = "https://data.geopf.fr/telechargement/download/BDFORET/BDFORET_2-0__SHP_LAMB93_D077_2017-10-04/BDFORET_2-0__SHP_LAMB93_D077_2017-10-04.7z"
INSEE_URL = "https://www.insee.fr/fr/statistiques/fichier/8680726/ensemble.zip"


def download_if_missing(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        print(f"[OK] Deja present : {dest.relative_to(ROOT)}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"[DL] {url} -> {dest.relative_to(ROOT)}")
    urllib.request.urlretrieve(url, dest)


def download_bdiff(dest_csv: Path) -> None:
    if dest_csv.exists() and dest_csv.stat().st_size > 0:
        print(f"[OK] Deja present : {dest_csv.relative_to(ROOT)}")
        return
    dest_csv.parent.mkdir(parents=True, exist_ok=True)
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    params = urllib.parse.urlencode({
        "if[dateAlerteDeb][date]": "01/01/2019",
        "if[dateAlerteFin][date]": "31/12/2026",
        "if[deprts][value]": "77",
    })
    print("[DL] Export BDIFF 77 (2019-2026)...")
    opener.open(f"https://bdiff.agriculture.gouv.fr/incendies?{params}").read()
    zip_path = dest_csv.parent / "bdiff_export.zip"
    with opener.open("https://bdiff.agriculture.gouv.fr/incendies/zip") as resp, open(zip_path, "wb") as out:
        shutil.copyfileobj(resp, out)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extract("Incendies.csv", dest_csv.parent)
    zip_path.unlink(missing_ok=True)


def run_step(cmd: list[str], cwd: Path) -> None:
    print(f"\n>>> {' '.join(cmd)}")
    subprocess.run(cmd, cwd=cwd, check=True)


def main() -> None:
    # 1. Telechargement des sources ouvertes
    download_bdiff(RAW_DIR / "bdiff" / "Incendies.csv")
    for fname, url in METEO_URLS.items():
        download_if_missing(url, RAW_DIR / "meteo" / fname)

    communes_gz = RAW_DIR / "communes" / "communes-50m.geojson.gz"
    communes_geojson = RAW_DIR / "communes" / "communes-50m.geojson"
    if not communes_geojson.exists():
        download_if_missing(COMMUNES_URL, communes_gz)
        with gzip.open(communes_gz, "rb") as src, open(communes_geojson, "wb") as dst:
            shutil.copyfileobj(src, dst)

    shp_matches = list((RAW_DIR / "foret").rglob("FORMATION_VEGETALE.shp"))
    if not shp_matches:
        bd_7z = RAW_DIR / "foret" / "BDFORET_2-0__SHP_LAMB93_D077_2017-10-04.7z"
        download_if_missing(BDFORET_URL, bd_7z)
        seven_z = shutil.which("7z") or shutil.which("7za")
        if not seven_z:
            raise RuntimeError("Outil `7z` requis pour extraire l'archive IGN BD Foret V2 (.7z).")
        subprocess.run([seven_z, "x", "-y", str(bd_7z), f"-o{RAW_DIR / 'foret'}"], check=True)
        shp_matches = list((RAW_DIR / "foret").rglob("FORMATION_VEGETALE.shp"))
    foret_shp = shp_matches[0]

    insee_csv = INSEE_DIR / "donnees_communes.csv"
    if not insee_csv.exists():
        insee_zip = INSEE_DIR / "ensemble.zip"
        download_if_missing(INSEE_URL, insee_zip)
        with zipfile.ZipFile(insee_zip) as zf:
            zf.extract("donnees_communes.csv", INSEE_DIR)

    # 2. Pipeline Gold (Linda & Mike)
    py = sys.executable
    run_step([py, "-m", "pipeline.prepare_bdiff"], PIPE_DIR)
    run_step([
        py, "-m", "pipeline.forest_geo",
        "--foret-geo", str(foret_shp),
        "--communes-geo", str(communes_geojson),
        "--code-col", "code",
        "--output", "data/raw/foret_communes.csv",
    ], PIPE_DIR)
    run_step([py, "-m", "pipeline.prepare_meteo"], PIPE_DIR)
    run_step([
        py, "-m", "pipeline.etl",
        "--incendies", "data/raw/incendies.csv",
        "--foret", "data/raw/foret_communes.csv",
        "--meteo", "data/raw/meteo.csv",
        "--output", "data/processed",
    ], PIPE_DIR)

    # 3. EDA & Enrichissements
    run_step([py, "scripts/eda_ciblee_sdis77.py"], ROOT)
    run_step([py, "scripts/enrichissement_reglementaire_sdis77.py"], ROOT)
    run_step([py, "scripts/enrichissement_insee_sdis77.py"], ROOT)

    print("\n=== PIPELINE COMPLET TERMINE ===")
    print("Lancez le dashboard : streamlit run scripts/app_sdis77.py")


if __name__ == "__main__":
    main()
