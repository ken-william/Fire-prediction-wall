"""Convertit un export BDIFF (avec 3 lignes de preambule) au format ETL.

Usage: python -m pipeline.prepare_bdiff --source data/raw/bdiff/Incendies.csv
"""
from __future__ import annotations

import argparse
import unicodedata
from pathlib import Path

import pandas as pd


def canonical(name: str) -> str:
    value = unicodedata.normalize("NFKD", str(name).strip())
    return "".join(c for c in value if not unicodedata.combining(c)).lower()


def convert(source: Path, output: Path) -> pd.DataFrame:
    try:
        d = pd.read_csv(source, sep=";", skiprows=3, dtype=str, encoding="utf-8-sig")
    except UnicodeDecodeError:
        d = pd.read_csv(source, sep=";", skiprows=3, dtype=str, encoding="cp1252")

    d.columns = [canonical(c) for c in d.columns]
    needed = ["annee", "numero", "departement", "code insee",
              "date de premiere alerte", "surface parcourue (m2)"]
    absent = [c for c in needed if c not in d.columns]
    if absent:
        raise ValueError(f"Colonnes BDIFF manquantes : {absent}. Trouvees : {list(d.columns)}")

    d = d.loc[d["departement"].str.strip().eq("77")].copy()
    ids = (d["departement"].str.strip() + "-" + d["annee"].str.strip()
           + "-" + d["numero"].str.strip())
    date = pd.to_datetime(d["date de premiere alerte"], errors="coerce", format="%Y-%m-%d %H:%M:%S")
    numeric = (d["surface parcourue (m2)"].astype("string")
               .str.replace(" ", "", regex=False)
               .str.replace(",", ".", regex=False))
    area = pd.to_numeric(numeric, errors="coerce") / 10000
    out = pd.DataFrame({
        "id_incendie": ids,
        "code_insee": d["code insee"].str.strip(),
        "date_alerte": date.dt.strftime("%Y-%m-%d"),
        "surface_brulee_ha": area,
    })
    if (out.isna().any().any() or out["id_incendie"].duplicated().any()
            or (out["surface_brulee_ha"] < 0).any()
            or not out["code_insee"].str.fullmatch(r"77\d{3}").all()):
        raise ValueError("Anomalies BDIFF : champs vides, doublons, surfaces ou codes invalides")
    output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output, index=False, encoding="utf-8-sig")
    print(f"BDIFF : {len(out)} incendies -> {output}")
    print("Periode :", out["date_alerte"].min(), "a", out["date_alerte"].max())
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=Path("data/raw/bdiff/Incendies.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/raw/incendies.csv"))
    args = parser.parse_args()
    convert(args.source, args.output)


if __name__ == "__main__":
    main()
