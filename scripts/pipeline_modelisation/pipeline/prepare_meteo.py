"""Prepare les archives Meteo des forets (J+1) pour le pipeline SDIS77.

Hypothese a documenter : date_validite = date UTC de publication + 1 jour.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def convert(sources: list[Path], output: Path, departement: str = "77") -> pd.DataFrame:
    frames = []
    for source in sources:
        df = pd.read_csv(
            source,
            compression="infer",
            sep=None,
            engine="python",
            dtype={"num_dep": "string"},
        )
        df.columns = df.columns.str.strip()
        missing = {"date", "num_dep", "niveau_j1"} - set(df.columns)
        if missing:
            raise ValueError(f"{source}: colonnes absentes : {sorted(missing)}")
        dep = df["num_dep"].str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(2)
        df = df.loc[dep == departement].copy()
        dates = pd.to_datetime(df["date"], utc=True, errors="coerce")
        df["date_publication"] = dates
        df["date_validite"] = (dates.dt.normalize() + pd.Timedelta(days=1))
        df["niveau_danger"] = pd.to_numeric(df["niveau_j1"], errors="coerce")
        if (df["date_validite"].isna().any()
                or not df["niveau_danger"].isin([1, 2, 3, 4]).all()):
            raise ValueError(f"{source} : dates ou niveaux invalides pour le 77")
        print(f"{source.name} : {len(df)} lignes du 77")
        frames.append(df)

    if not frames:
        raise ValueError("Aucune archive fournie")
    joined = pd.concat(frames, ignore_index=True)
    if joined.empty:
        raise ValueError("Aucune prevision pour le departement demande")
    duplicated = int(joined.duplicated(["date_validite"]).sum())
    joined = (joined.sort_values("date_publication")
              .drop_duplicates("date_validite", keep="last")
              .sort_values("date_validite"))
    out = pd.DataFrame({
        "code_departement": departement,
        "date_validite": joined["date_validite"].dt.strftime("%Y-%m-%d"),
        "niveau_danger": joined["niveau_danger"].astype(int),
    })
    output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output, index=False, encoding="utf-8-sig")
    print(f"METEO : {len(out)} jours, {duplicated} doublons de date elimines -> {output}")
    print("Periode :", out["date_validite"].min(), "a", out["date_validite"].max())
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", nargs="+", type=Path,
                        default=[Path("data/raw/meteo/mdf_2024.csv.gz"),
                                 Path("data/raw/meteo/mdf_2025.csv.gz"),
                                 Path("data/raw/meteo/mdf_2026.csv.gz")])
    parser.add_argument("--output", type=Path, default=Path("data/raw/meteo.csv"))
    parser.add_argument("--departement", default="77")
    args = parser.parse_args()
    convert(args.sources, args.output, args.departement)


if __name__ == "__main__":
    main()
