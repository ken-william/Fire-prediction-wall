from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


# ============================================================
# 1. CONFIGURATION
# ============================================================

COLS = {
    "incendies": [
        "id_incendie",
        "code_insee",
        "date_alerte",
        "surface_brulee_ha",
        "surface_foret_ha",
    ],
    "foret": [
        "code_insee",
        "surface_boisee_ha",
    ],
    "meteo": [
        "code_departement",
        "date_validite",
        "niveau_danger",
    ],
}

LEVELS = {
    "vert": 1,
    "jaune": 2,
    "orange": 3,
    "rouge": 4,
    "1": 1,
    "2": 2,
    "3": 3,
    "4": 4,
}


# ============================================================
# 2. LECTURE DES FICHIERS
# ============================================================

def read_csv(path: Path, kind: str) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"{kind} : fichier absent : {path}"
        )

    try:
        df = pd.read_csv(
            path,
            sep=None,
            engine="python",
            dtype=str,
            encoding="utf-8-sig",
        )
    except UnicodeDecodeError:
        df = pd.read_csv(
            path,
            sep=None,
            engine="python",
            dtype=str,
            encoding="cp1252",
        )

    df.columns = df.columns.str.strip()

    missing = set(COLS[kind]) - set(df.columns)

    if missing:
        raise ValueError(
            f"{kind} : colonnes absentes : {sorted(missing)}. "
            f"Colonnes disponibles : {list(df.columns)}"
        )

    return df


def number(series: pd.Series) -> pd.Series:
    return pd.to_numeric(
        series.astype("string")
        .str.strip()
        .str.replace(" ", "", regex=False)
        .str.replace(",", ".", regex=False),
        errors="coerce",
    )


def normalize_code(series: pd.Series) -> pd.Series:
    codes = (
        series.astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
        .str.zfill(5)
    )

    return codes.where(
        codes.str.fullmatch(r"\d{5}", na=False)
    )


# ============================================================
# 3. TRAITEMENT DES INCENDIES
# ============================================================

def incendies(raw: pd.DataFrame, qa: dict) -> pd.DataFrame:
    df = raw.copy()

    qa["incendies_brut"] = len(df)

    df["code_insee"] = normalize_code(df["code_insee"])

    # Dates normalisees au format AAAA-MM-JJ
    df["date_alerte"] = pd.to_datetime(
        df["date_alerte"],
        format="%Y-%m-%d",
        errors="coerce",
    ).dt.normalize()

    # Conserver l'heure de premiere alerte si elle figure dans l'export BDIFF.
    # La date quotidienne reste utilisee pour les KPI meteo.
    if "date_heure_alerte" in df.columns:
        df["date_heure_alerte"] = pd.to_datetime(
            df["date_heure_alerte"],
            format="%Y-%m-%d %H:%M:%S",
            errors="coerce",
        )
        qa["incendies_heures_alerte_manquantes"] = int(
            df["date_heure_alerte"].isna().sum()
        )
    else:
        qa["incendies_heures_alerte_manquantes"] = len(df)

    df["surface_brulee_ha"] = number(
        df["surface_brulee_ha"]
    )
    df["surface_foret_ha"] = number(
        df["surface_foret_ha"]
    )

    df["id_incendie"] = (
        df["id_incendie"].astype("string").str.strip()
    )

    # Une surface negative ou une surface foret > surface totale est invalide.
    if (df[["surface_brulee_ha", "surface_foret_ha"]] < 0).any().any():
        raise ValueError("Incendies : surfaces negatives detectees.")

    if (df["surface_foret_ha"] > df["surface_brulee_ha"]).any():
        raise ValueError("Incendies : surface foret superieure a la surface totale.")

    qa["incendies_ids_vides"] = int(
        df["id_incendie"].isna().sum()
        + df["id_incendie"].eq("").sum()
    )

    qa["incendies_ids_dupliques"] = int(
        df["id_incendie"].duplicated(keep=False).sum()
    )

    qa["incendies_sans_surface"] = int(
        df["surface_brulee_ha"].isna().sum()
    )
    qa["incendies_sans_surface_foret"] = int(
        df["surface_foret_ha"].isna().sum()
    )

    qa["incendies_dates_invalides"] = int(
        df["date_alerte"].isna().sum()
    )

    qa["incendies_codes_invalides"] = int(
        df["code_insee"].isna().sum()
    )

    if (
        qa["incendies_ids_dupliques"]
        or qa["incendies_ids_vides"]
    ):
        raise ValueError(
            "Incendies : identifiants vides ou dupliques."
        )

    if (
        qa["incendies_dates_invalides"]
        or qa["incendies_codes_invalides"]
    ):
        raise ValueError(
            "Incendies : dates ou codes INSEE invalides."
        )

    df = df[
        df["code_insee"].str.startswith("77", na=False)
    ].copy()

    df["annee"] = df["date_alerte"].dt.year

    qa["incendies_77"] = len(df)

    print("Incendies Seine-et-Marne :", len(df))

    return df


# ============================================================
# 4. TRAITEMENT DES FORETS
# ============================================================

def foret(raw: pd.DataFrame, qa: dict) -> pd.DataFrame:
    df = raw.copy()

    qa["foret_brut"] = len(df)

    df["code_insee"] = normalize_code(df["code_insee"])

    df["surface_boisee_ha"] = number(
        df["surface_boisee_ha"]
    )

    if (
        df["code_insee"].isna().any()
        or df["code_insee"].duplicated().any()
    ):
        raise ValueError(
            "Foret : codes INSEE manquants ou dupliques."
        )

    if (
        df["surface_boisee_ha"].isna().any()
        or (df["surface_boisee_ha"] < 0).any()
    ):
        raise ValueError(
            "Foret : surfaces manquantes ou negatives."
        )

    df = df[
        df["code_insee"].str.startswith("77", na=False)
    ].copy()

    qa["foret_communes_77"] = len(df)

    print("Communes avec donnees forestieres :", len(df))

    return df


# ============================================================
# 5. TRAITEMENT DE LA METEO
# ============================================================

def meteo(raw: pd.DataFrame, qa: dict) -> pd.DataFrame:
    df = raw.copy()

    qa["meteo_brut"] = len(df)

    df["code_departement"] = (
        df["code_departement"]
        .astype("string")
        .str.strip()
        .str.zfill(2)
    )

    # CORRECTION PRINCIPALE :
    # Lecture explicite des dates AAAA-MM-JJ.
    df["date_validite"] = pd.to_datetime(
        df["date_validite"],
        format="%Y-%m-%d",
        errors="coerce",
    ).dt.normalize()

    df["niveau_danger"] = (
        df["niveau_danger"]
        .astype("string")
        .str.lower()
        .str.strip()
        .map(LEVELS)
        .astype("Int64")
    )

    df = df[
        df["code_departement"] == "77"
    ].copy()

    qa["meteo_jours_77"] = len(df)

    dates_invalides = int(
        df["date_validite"].isna().sum()
    )

    niveaux_invalides = int(
        df["niveau_danger"].isna().sum()
    )

    qa["meteo_dates_invalides"] = dates_invalides
    qa["meteo_niveaux_invalides"] = niveaux_invalides

    print("\nMETEO SEINE-ET-MARNE")
    print("Jours meteo 77 :", len(df))
    print("Dates invalides :", dates_invalides)
    print("Niveaux invalides :", niveaux_invalides)

    if dates_invalides or niveaux_invalides:
        raise ValueError(
            "Meteo : date ou niveau invalide dans le departement 77."
        )

    if df.duplicated(
        ["code_departement", "date_validite"]
    ).any():
        raise ValueError(
            "Meteo : plusieurs previsions pour une meme date."
        )

    return df


# ============================================================
# 6. KPI ANNUELS PAR COMMUNE
# ============================================================

def annual_kpis(
    fires: pd.DataFrame,
    forest: pd.DataFrame,
    qa: dict,
) -> pd.DataFrame:

    missing = sorted(
        set(fires["code_insee"])
        - set(forest["code_insee"])
    )

    qa["communes_incendies_sans_foret"] = missing

    agg = fires.groupby(
        ["annee", "code_insee"],
        as_index=False,
    ).agg(
        nb_feux=("id_incendie", "nunique"),
        surface_brulee_ha=("surface_brulee_ha", "sum"),
        surface_foret_ha=("surface_foret_ha", "sum"),
        nb_surfaces_connues=("surface_brulee_ha", "count"),
        nb_surfaces_foret_connues=("surface_foret_ha", "count"),
    )

    agg.loc[
        agg["nb_surfaces_connues"].eq(0),
        "surface_brulee_ha",
    ] = float("nan")
    agg.loc[
        agg["nb_surfaces_foret_connues"].eq(0),
        "surface_foret_ha",
    ] = float("nan")

    agg = agg.merge(
        forest[
            ["code_insee", "surface_boisee_ha"]
        ],
        on="code_insee",
        how="left",
        validate="many_to_one",
    )

    # K03 : hectares de FORET touches pour 1000 ha boises.
    # K02 conserve la surface TOTALE parcourue.
    agg["k03_ha_pour_1000ha_boises"] = (
        agg["surface_foret_ha"]
        / agg["surface_boisee_ha"].where(
            agg["surface_boisee_ha"].gt(0)
        )
    ) * 1000

    qa["k03_indisponibles"] = int(
        agg["k03_ha_pour_1000ha_boises"].isna().sum()
    )

    return agg


# ============================================================
# 7. KPI METEO ET SEUILS DE DANGER
# ============================================================

def threshold_kpis(
    fires: pd.DataFrame,
    met: pd.DataFrame,
    qa: dict,
) -> tuple[pd.DataFrame, pd.DataFrame]:

    fire_days = (
        fires[["date_alerte"]]
        .drop_duplicates()
        .assign(feu=True)
    )

    # Comparaison uniquement sur les dates disponibles.
    daily = met[
        ["date_validite", "niveau_danger"]
    ].merge(
        fire_days,
        left_on="date_validite",
        right_on="date_alerte",
        how="left",
        validate="one_to_one",
    )

    daily["feu"] = daily["feu"].eq(True)

    daily = (
        daily.drop(columns="date_alerte")
        .sort_values("date_validite")
    )

    qa["jours_avec_feu_sans_meteo"] = int(
        (
            ~fire_days["date_alerte"].isin(
                met["date_validite"]
            )
        ).sum()
    )

    rows = []

    for threshold, label in [
        (2, "jaune"),
        (3, "orange"),
    ]:
        alert = daily["niveau_danger"].ge(threshold)
        fire = daily["feu"]

        vp = int((alert & fire).sum())
        fn = int((~alert & fire).sum())
        fp = int((alert & ~fire).sum())
        vn = int((~alert & ~fire).sum())

        sensibilite = (
            round(vp / (vp + fn) * 100, 2)
            if vp + fn
            else None
        )

        rows.append({
            "seuil": label,
            "vp": vp,
            "fp": fp,
            "fn": fn,
            "vn": vn,
            "k06_sensibilite_pct": sensibilite,
            "k07_jours_mobilisation": int(alert.sum()),
            "jours_meteo_observables": len(daily),
        })

    return daily, pd.DataFrame(rows)


# ============================================================
# 8. EXPORT DES TABLES GOLD
# ============================================================

def save(
    df: pd.DataFrame,
    root: Path,
    name: str,
) -> None:

    gold = root / "gold"
    gold.mkdir(parents=True, exist_ok=True)

    parquet_path = gold / f"{name}.parquet"
    csv_path = gold / f"{name}.csv"

    try:
        df.to_parquet(
            parquet_path,
            index=False,
        )
    except ImportError:
        print(
            f"AVERTISSEMENT : pyarrow absent pour {name}."
        )

    df.to_csv(
        csv_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("Table creee :", name)


# ============================================================
# 9. EXECUTION COMPLETE DU PIPELINE
# ============================================================

def run(
    root: Path,
    fires_file: Path,
    forest_file: Path,
    weather_file: Path,
) -> dict:

    qa = {
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "input_files": {
            "incendies": str(fires_file),
            "foret": str(forest_file),
            "meteo": str(weather_file),
        },
    }

    raw = {
        kind: read_csv(path, kind)
        for kind, path in [
            ("incendies", fires_file),
            ("foret", forest_file),
            ("meteo", weather_file),
        ]
    }

    fires = incendies(raw["incendies"], qa)
    forest = foret(raw["foret"], qa)
    weather = meteo(raw["meteo"], qa)

    annual = annual_kpis(
        fires,
        forest,
        qa,
    )

    daily, threshold = threshold_kpis(
        fires,
        weather,
        qa,
    )

    tables = [
        ("fact_incendies", fires),
        ("dim_commune_foret", forest),
        ("fact_meteo_danger", weather),
        ("kpi_commune_annee", annual),
        ("jointure_meteo_feu_jour", daily),
        ("kpi_seuils", threshold),
    ]

    for name, df in tables:
        save(df, root, name)

    rapport = root / "gold" / "rapport_qualite.json"

    rapport.write_text(
        json.dumps(
            qa,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("\nPIPELINE TERMINE")
    print("Rapport qualite :", rapport)

    return qa


# ============================================================
# 10. POINT D'ENTREE
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Pipeline SDIS 77 - tables Gold"
    )

    parser.add_argument(
        "--incendies",
        type=Path,
        required=True,
    )

    parser.add_argument(
        "--foret",
        type=Path,
        required=True,
    )

    parser.add_argument(
        "--meteo",
        type=Path,
        required=True,
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed"),
    )

    args = parser.parse_args()

    resultat = run(
        args.output,
        args.incendies,
        args.foret,
        args.meteo,
    )

    print(
        json.dumps(
            resultat,
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
