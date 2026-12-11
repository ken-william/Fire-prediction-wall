"""Preparation et nettoyage des donnees DGSCGC Interventions SIS (2020-2024).

Corrige les corruptions d'encodage (2022/2024 : '?', 'ŕ', 'č', types mixtes
int/float/str), normalise les numeros de departement et produit les tables
Gold croisees avec BDIFF (perimetre 2020-2024 AVEC interventions SIS vs
perimetre d'extension 2025-2026 SANS interventions SIS).

Usage :
    python scripts/pipeline_modelisation/pipeline/prepare_interventions_sis.py
"""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PIPELINE_DIR = Path(__file__).resolve().parents[1]
RAW_SIS_DIR = PIPELINE_DIR / "data/raw/interventions_sis"
GOLD_DIR = PIPELINE_DIR / "data/processed/gold"


def norm_col(name: str) -> str:
    s = (
        str(name)
        .replace("ŕ", "a")
        .replace("č", "e")
        .replace("é", "e")
        .replace("è", "e")
        .replace("ê", "e")
        .replace("à", "a")
        .replace("ô", "o")
        .replace("î", "i")
        .replace("ç", "c")
    )
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s).strip()


def to_int(val) -> int:
    if pd.isna(val):
        return 0
    if isinstance(val, (int, np.integer)):
        return int(val)
    if isinstance(val, (float, np.floating)):
        return int(round(float(val)))
    s = re.sub(r"[^0-9]", "", str(val).strip())
    return int(s) if s else 0


COL_MAP = {
    "Annee": "annee",
    "Zone": "zone",
    "Region": "region",
    "Numero": "code_departement",
    "Departement": "departement",
    "Total interventions": "total_interventions",
    "Secours a personne": "secours_a_personne",
    "Secours a victime": "secours_a_victime",
    "Aides a personne": "aides_a_personne",
    "Malaises a domicile : urgence vitale": "malaises_urgence_vitale",
    "Malaises a domicile : carence": "carences_ambulancieres",
    "Accidents de circulation": "accidents_circulation",
    "Accidents routiers": "accidents_routiers",
    "Risques technologiques": "risques_technologiques",
    "Operations diverses": "operations_diverses",
    "Fausses alertes": "fausses_alertes",
    "Piquets de securite - surveillances": "piquets_securite",
    "Incendies": "incendies_total",
    "Feux de vegetations": "feux_vegetations",
    "Feux de locaux agricoles": "feux_locaux_agricoles",
    "Feux d'habitations-bureaux": "feux_habitations_bureaux",
    "Feux de vehicules": "feux_vehicules",
    "Feux sur voie publique": "feux_voie_publique",
    "Feux de locaux industriels": "feux_locaux_industriels",
    "Feux de locaux artisanaux": "feux_locaux_artisanaux",
    "Autres feux": "autres_feux",
}


def build_sis_gold() -> dict:
    files = sorted(RAW_SIS_DIR.glob("interventions-SIS-*.parquet"))
    if not files:
        raise FileNotFoundError(f"Aucun fichier parquet SIS trouve dans {RAW_SIS_DIR}")

    frames = []
    anomalies_encodage = []
    for f in files:
        df = pd.read_parquet(f)
        raw_cols = list(df.columns)
        if any(("ŕ" in c or "č" in c) for c in raw_cols):
            anomalies_encodage.append(f"{f.name}: colonnes corrompues (mojibake cp1250/utf8) + '?' dans separateurs de milliers")
        df.columns = [norm_col(c) for c in raw_cols]
        # Keep only mapped columns that exist
        keep = [c for c in COL_MAP if c in df.columns]
        sub = df[keep].rename(columns=COL_MAP).copy()
        for col in sub.columns:
            if col not in ("zone", "region", "code_departement", "departement"):
                sub[col] = sub[col].apply(to_int)
        sub["code_departement"] = (
            sub["code_departement"]
            .astype(str)
            .str.strip()
            .str.zfill(2)
            .str.replace(r"^0+([A-Z])", r"\1", regex=True)
        )
        sub["departement"] = sub["departement"].astype(str).str.strip()
        frames.append(sub)

    france = pd.concat(frames, ignore_index=True)
    france = france[france["annee"].between(2020, 2024)].copy()

    # Derived indicators
    tot = france["total_interventions"].replace(0, np.nan)
    inc = france["incendies_total"].replace(0, np.nan)
    france["part_suap_pct"] = (100.0 * france["secours_a_personne"] / tot).round(2)
    france["part_carences_pct"] = (100.0 * france["carences_ambulancieres"] / tot).round(2)
    france["part_incendies_pct"] = (100.0 * france["incendies_total"] / tot).round(2)
    france["part_veg_dans_incendies_pct"] = (100.0 * france["feux_vegetations"] / inc).round(2)
    france["part_veg_dans_total_pct"] = (100.0 * france["feux_vegetations"] / tot).round(3)
    france["interventions_par_jour"] = (france["total_interventions"] / 365.25).round(1)

    s77 = france[france["code_departement"] == "77"].sort_values("annee").copy()

    # Cross with BDIFF Gold (2020-2024) + Extension 2025-2026
    bdiff_path = GOLD_DIR / "fact_incendies.csv"
    bdiff = pd.read_csv(bdiff_path, encoding="utf-8-sig", dtype={"code_insee": "string"})
    bdiff["date_alerte"] = pd.to_datetime(bdiff["date_alerte"], errors="coerce")
    bdiff["annee"] = bdiff["date_alerte"].dt.year.astype(int)
    bdiff["surface_brulee_ha"] = pd.to_numeric(bdiff["surface_brulee_ha"], errors="coerce")
    bdiff["surface_foret_ha"] = pd.to_numeric(bdiff["surface_foret_ha"], errors="coerce")

    b_ann = bdiff.groupby("annee", as_index=False).agg(
        bdiff_feux=("id_incendie", "nunique"),
        bdiff_surface_ha=("surface_brulee_ha", "sum"),
        bdiff_surface_foret_ha=("surface_foret_ha", "sum"),
        bdiff_communes=("code_insee", "nunique"),
        bdiff_contenus_1ha_pct=("surface_brulee_ha", lambda s: round(100.0 * float((s < 1.0).mean()), 2)),
    )

    cross = s77.merge(b_ann, on="annee", how="left")
    cross["perimetre"] = "2020-2024 · Socle consolide AVEC interventions SIS"
    cross["sis_disponible"] = True
    cross["ratio_sis_veg_sur_bdiff"] = (cross["feux_vegetations"] / cross["bdiff_feux"].replace(0, np.nan)).round(2)
    cross["part_bdiff_dans_veg_pct"] = (100.0 * cross["bdiff_feux"] / cross["feux_vegetations"].replace(0, np.nan)).round(2)

    # Append 2025 (BDIFF only, no SIS) and 2026 (MDF + Megafeu, no SIS/BDIFF) with explicit flags
    b2025 = b_ann[b_ann["annee"] == 2025]
    ext_rows = []
    if not b2025.empty:
        r25 = b2025.iloc[0]
        ext_rows.append({
            "annee": 2025,
            "code_departement": "77",
            "departement": "Seine-et-Marne",
            "perimetre": "2025-2026 · Extension SANS interventions SIS",
            "sis_disponible": False,
            "bdiff_feux": int(r25["bdiff_feux"]),
            "bdiff_surface_ha": round(float(r25["bdiff_surface_ha"]), 4),
            "bdiff_surface_foret_ha": round(float(r25["bdiff_surface_foret_ha"]), 4),
            "bdiff_communes": int(r25["bdiff_communes"]),
            "bdiff_contenus_1ha_pct": float(r25["bdiff_contenus_1ha_pct"]),
        })
    ext_rows.append({
        "annee": 2026,
        "code_departement": "77",
        "departement": "Seine-et-Marne",
        "perimetre": "2025-2026 · Extension SANS interventions SIS (Rupture juil. 2026)",
        "sis_disponible": False,
        "bdiff_feux": np.nan,
        "bdiff_surface_ha": np.nan,
        "bdiff_surface_foret_ha": np.nan,
        "bdiff_communes": np.nan,
        "bdiff_contenus_1ha_pct": np.nan,
    })
    synthese_perimetres = pd.concat([cross, pd.DataFrame(ext_rows)], ignore_index=True)

    # Export CSV + Parquet
    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    for name, df in [
        ("fact_interventions_sis_france_2020_2024", france),
        ("fact_interventions_sis_77_2020_2024", s77),
        ("fact_croisement_bdiff_sis_77_2020_2024", cross),
        ("fact_synthese_perimetres_77_2020_2026", synthese_perimetres),
    ]:
        df.to_csv(GOLD_DIR / f"{name}.csv", index=False, encoding="utf-8-sig")
        df.to_parquet(GOLD_DIR / f"{name}.parquet", index=False)

    r_feux = float(np.corrcoef(cross["feux_vegetations"], cross["bdiff_feux"])[0, 1])
    r_ha = float(np.corrcoef(cross["feux_vegetations"], cross["bdiff_surface_ha"])[0, 1])

    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source": "DGSCGC / Ministere de l'Interieur — Interventions SIS 2020-2024",
        "perimetre_avec_interventions": "2020-2024",
        "perimetre_extension_sans_interventions": "2025-2026",
        "exclu_perimetre_principal": "2019 (12 feux BDIFF, hors fenetre SIS 2020-2024)",
        "sdis77_2020_2024": {
            "total_interventions": int(s77["total_interventions"].sum()),
            "secours_a_personne": int(s77["secours_a_personne"].sum()),
            "part_suap_pct": round(100.0 * float(s77["secours_a_personne"].sum() / s77["total_interventions"].sum()), 2),
            "carences_ambulancieres": int(s77["carences_ambulancieres"].sum()),
            "part_carences_pct": round(100.0 * float(s77["carences_ambulancieres"].sum() / s77["total_interventions"].sum()), 2),
            "incendies_total": int(s77["incendies_total"].sum()),
            "feux_vegetations": int(s77["feux_vegetations"].sum()),
            "feux_locaux_agricoles": int(s77["feux_locaux_agricoles"].sum()),
            "bdiff_feux_2020_2024": int(cross["bdiff_feux"].sum()),
            "bdiff_surface_ha_2020_2024": round(float(cross["bdiff_surface_ha"].sum()), 4),
            "ratio_sis_veg_sur_bdiff": round(float(cross["feux_vegetations"].sum() / cross["bdiff_feux"].sum()), 2),
            "part_bdiff_dans_veg_pct": round(100.0 * float(cross["bdiff_feux"].sum() / cross["feux_vegetations"].sum()), 2),
            "pearson_r_veg_vs_bdiff_feux": round(r_feux, 4),
            "pearson_r_veg_vs_bdiff_ha": round(r_ha, 4),
        },
        "anomalies_qualite": anomalies_encodage + [
            "SDIS 77 declare 0 fausses alertes et 0 piquets de securite sur 2020-2024 (codification locale differente du 78/91)."
        ],
    }
    (GOLD_DIR / "rapport_qualite_sis.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


if __name__ == "__main__":
    rep = build_sis_gold()
    print(json.dumps(rep, indent=2, ensure_ascii=False))
