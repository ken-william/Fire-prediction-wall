"""Telechargement reproductible des donnees ouvertes officielles SDIS 77.

Sources publiques :
- BDIFF (2019-2025, departement 77) : https://bdiff.agriculture.gouv.fr/incendies
- Meteo des forets (2024, 2025, 2026) : https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets
- Contours communaux 50m : https://etalab-datasets.geo.data.gouv.fr/contours-administratifs/latest/geojson/communes-50m.geojson.gz
- IGN BD Foret V2 D077 : https://data.geopf.fr/telechargement/download/BDFORET/BDFORET_2-0__SHP_LAMB93_D077_2017-10-04/BDFORET_2-0__SHP_LAMB93_D077_2017-10-04.7z
"""

from __future__ import annotations

import gzip
import http.cookiejar
import shutil
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent / "data" / "raw"

METEO_URLS = {
    "mdf_2024.csv.gz": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2024.csv.gz",
    "mdf_2025.csv.gz": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2025.csv.gz",
    "mdf_2026.csv.gz": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2026.csv.gz",
}

COMMUNES_URL = "https://etalab-datasets.geo.data.gouv.fr/contours-administratifs/latest/geojson/communes-50m.geojson.gz"


def download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Telechargement : {url} -> {dest}")
    urllib.request.urlretrieve(url, dest)


def download_bdiff(dest_csv: Path, date_deb: str = "01/01/2019", date_fin: str = "31/12/2026", dep: str = "77") -> None:
    dest_csv.parent.mkdir(parents=True, exist_ok=True)
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    params = urllib.parse.urlencode({
        "if[dateAlerteDeb][date]": date_deb,
        "if[dateAlerteFin][date]": date_fin,
        "if[deprts][value]": dep,
    })
    search_url = f"https://bdiff.agriculture.gouv.fr/incendies?{params}"
    print(f"Requete BDIFF : {search_url}")
    opener.open(search_url).read()

    zip_path = dest_csv.parent / "bdiff_export.zip"
    with opener.open("https://bdiff.agriculture.gouv.fr/incendies/zip") as resp, open(zip_path, "wb") as out:
        shutil.copyfileobj(resp, out)

    with zipfile.ZipFile(zip_path) as zf:
        zf.extract("Incendies.csv", dest_csv.parent)
    zip_path.unlink(missing_ok=True)
    print(f"BDIFF extrait : {dest_csv}")


def main() -> None:
    download_bdiff(RAW_DIR / "bdiff" / "Incendies.csv")
    for fname, url in METEO_URLS.items():
        download_file(url, RAW_DIR / "meteo" / fname)

    communes_gz = RAW_DIR / "communes" / "communes-50m.geojson.gz"
    communes_geojson = RAW_DIR / "communes" / "communes-50m.geojson"
    download_file(COMMUNES_URL, communes_gz)
    with gzip.open(communes_gz, "rb") as src, open(communes_geojson, "wb") as dst:
        shutil.copyfileobj(src, dst)
    print(f"Contours communaux extraits : {communes_geojson}")


if __name__ == "__main__":
    main()
