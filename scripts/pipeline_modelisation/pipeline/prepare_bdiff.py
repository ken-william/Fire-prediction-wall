
"""Preparation des donnees BDIFF pour le pipeline SDIS 77.

Conserve deux mesures distinctes :
- surface_brulee_ha : surface totale parcourue
- surface_foret_ha : surface classee foret dans BDIFF

Execution :
python -m pipeline.prepare_bdiff
"""

from __future__ import annotations

import argparse
import unicodedata
from pathlib import Path

import pandas as pd


def canonical(name: str) -> str:
    value = unicodedata.normalize("NFKD", str(name).strip())
    return "".join(
        c for c in value if not unicodedata.combining(c)
    ).lower()


def parse_surface(series: pd.Series) -> pd.Series:
    """Convertit une surface en m2 vers les hectares."""
    numeric = (
        series.astype("string")
        .str.strip()
        .str.replace(" ", "", regex=False)
        .str.replace(",", ".", regex=False)
    )

    return pd.to_numeric(numeric, errors="coerce") / 10000


def convert(source: Path, output: Path) -> pd.DataFrame:

    # Lecture du fichier BDIFF
    try:
        df = pd.read_csv(
            source,
            sep=";",
            skiprows=3,
            dtype=str,
            encoding="utf-8-sig",
        )
    except UnicodeDecodeError:
        df = pd.read_csv(
            source,
            sep=";",
            skiprows=3,
            dtype=str,
            encoding="cp1252",
        )

    df.columns = [canonical(c) for c in df.columns]

    # Verification des colonnes officielles
    needed = [
        "annee",
        "numero",
        "departement",
        "code insee",
        "date de premiere alerte",
        "surface parcourue (m2)",
        "surface foret (m2)",
    ]

    absent = [c for c in needed if c not in df.columns]

    if absent:
        raise ValueError(
            f"Colonnes BDIFF manquantes : {absent}"
        )

    # Selection du departement 77
    df = df.loc[
        df["departement"].str.strip().eq("77")
    ].copy()

    # Creation d'un identifiant technique
    ids = (
        df["departement"].str.strip()
        + "-"
        + df["annee"].str.strip()
        + "-"
        + df["numero"].str.strip()
    )

    # Normalisation des dates
    dates = pd.to_datetime(
        df["date de premiere alerte"],
        errors="coerce",
        format="%Y-%m-%d %H:%M:%S",
    )

    # Surface totale parcourue
    surface_totale = parse_surface(
        df["surface parcourue (m2)"]
    )

    # Surface classee foret
    surface_foret = parse_surface(
        df["surface foret (m2)"]
    )

    # Construction du fichier harmonise
    resultat = pd.DataFrame({
        "id_incendie": ids,
        "code_insee": df["code insee"].str.strip(),
        "date_alerte": dates.dt.strftime("%Y-%m-%d"),
        "date_heure_alerte": dates.dt.strftime("%Y-%m-%d %H:%M:%S"),
        "surface_brulee_ha": surface_totale,
        "surface_foret_ha": surface_foret,
    })

    # Controles de qualite
    print("\n=== CONTROLES QUALITE BDIFF ===")
    print("Nombre d'incendies :", len(resultat))
    print(
        "Identifiants dupliques :",
        resultat["id_incendie"].duplicated().sum()
    )
    print(
        "Dates invalides :",
        resultat["date_alerte"].isna().sum()
    )
    print(
        "Surfaces totales manquantes :",
        resultat["surface_brulee_ha"].isna().sum()
    )
    print(
        "Surfaces foret manquantes :",
        resultat["surface_foret_ha"].isna().sum()
    )

    if resultat.isna().any().any():
        raise ValueError(
            "BDIFF : certaines valeurs obligatoires sont manquantes."
        )

    if resultat["id_incendie"].duplicated().any():
        raise ValueError(
            "BDIFF : identifiants dupliques."
        )

    if not resultat["code_insee"].str.fullmatch(
        r"77\d{3}"
    ).all():
        raise ValueError(
            "BDIFF : codes INSEE invalides."
        )

    if (
        resultat[["surface_brulee_ha", "surface_foret_ha"]] < 0
    ).any().any():
        raise ValueError(
            "BDIFF : surfaces negatives detectees."
        )

    if (
        resultat["surface_foret_ha"]
        > resultat["surface_brulee_ha"]
    ).any():
        raise ValueError(
            "BDIFF : surface foret superieure a la surface totale."
        )

    # Export CSV
    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    resultat.to_csv(
        output,
        index=False,
        encoding="utf-8-sig",
    )

    # Bilan
    print("\n=== BILAN DES SURFACES ===")
    print(
        "Surface totale parcourue (ha) :",
        round(resultat["surface_brulee_ha"].sum(), 4)
    )
    print(
        "Surface foret (ha) :",
        round(resultat["surface_foret_ha"].sum(), 4)
    )

    print("\nFICHIER CREE :", output)
    print(resultat.head().to_string(index=False))

    return resultat


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--source",
        type=Path,
        default=Path("data/raw/bdiff/Incendies.csv"),
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/incendies.csv"),
    )

    args = parser.parse_args()
    convert(args.source, args.output)


if __name__ == "__main__":
    main()
