"""SDIS 77 — calcul reproductible S3 sur les tables Gold locales.

Usage (depuis la racine du depot):
  python kpi/calculs/calculs_kpi.py

Ne produit aucun seuil d'alerte opérationnel sans historique de référence
suffisant et sans validation métier.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
GOLD = ROOT / "scripts/pipeline_modelisation/data/processed/gold"
OUT = ROOT / "kpi/calculs/resultats_s3.json"
ANNEES = (2019, 2025)


def lire(nom: str, colonnes: list[str]) -> pd.DataFrame:
    chemin = GOLD / (nom + ".csv")
    if not chemin.is_file():
        raise FileNotFoundError(f"Table Gold absente : {chemin}. Regenerer le pipeline d'abord.")
    df = pd.read_csv(chemin, dtype={"code_insee": "string"}, encoding="utf-8-sig") if nom in ("fact_incendies", "dim_commune_foret") else pd.read_csv(chemin, encoding="utf-8-sig")
    absentes = sorted(set(colonnes) - set(df.columns))
    if absentes:
        raise ValueError(f"{nom} : colonnes absentes : {absentes}")
    return df


def calculer() -> dict:
    feux = lire("fact_incendies", ["id_incendie", "code_insee", "date_alerte", "surface_brulee_ha", "surface_foret_ha"])
    foret = lire("dim_commune_foret", ["code_insee", "surface_boisee_ha"])
    meteo = lire("fact_meteo_danger", ["code_departement", "date_validite", "niveau_danger"])

    feux["date_alerte"] = pd.to_datetime(feux["date_alerte"], errors="coerce")
    meteo["date_validite"] = pd.to_datetime(meteo["date_validite"], errors="coerce")
    if feux["date_alerte"].isna().any():
        raise ValueError("Dates de feux invalides : impossible de calculer les KPI")
    if feux["id_incendie"].isna().any() or feux["id_incendie"].duplicated().any():
        raise ValueError("ID d'incendie manquants ou dupliques")
    feux = feux.loc[feux["date_alerte"].dt.year.between(*ANNEES) & feux["code_insee"].str.startswith("77", na=False)].copy()
    if feux.empty:
        raise ValueError("Aucun incendie dans la periode 2019-2025")
    for col in ("surface_brulee_ha", "surface_foret_ha"):
        feux[col] = pd.to_numeric(feux[col], errors="coerce")
    foret["surface_boisee_ha"] = pd.to_numeric(foret["surface_boisee_ha"], errors="coerce")
    if foret["code_insee"].duplicated().any():
        raise ValueError("Codes communes dupliques dans la dimension foret")

    feux["annee"] = feux["date_alerte"].dt.year
    comptages = feux.groupby("annee")["id_incendie"].nunique().reindex(range(ANNEES[0], ANNEES[1] + 1), fill_value=0)
    ecarts = comptages.diff().dropna()
    # Descriptif uniquement : 7 annees ne suffisent pas a estimer le bruit saisonnier.
    annuels = [{"annee": int(y), "k01_feux": int(n)} for y, n in comptages.items()]

    communes = feux.groupby("code_insee", as_index=False).agg(
        k01=("id_incendie", "nunique"),
        k02_ha=("surface_brulee_ha", lambda x: float(x.sum(min_count=1))),
        surface_foret_ha=("surface_foret_ha", lambda x: float(x.sum(min_count=1))),
        annees_avec_feu=("annee", "nunique"),
    ).merge(foret[["code_insee", "surface_boisee_ha"]], on="code_insee", how="left", validate="one_to_one")
    communes["k03"] = 1000 * communes["surface_foret_ha"] / communes["surface_boisee_ha"].where(communes["surface_boisee_ha"].gt(0))
    # P02 : une commune a deux lectures disponibles si frequences et surfaces forestieres sont connues.
    p02_valides = communes["k01"].notna() & communes["surface_foret_ha"].notna()
    p02 = 100 * int(p02_valides.sum()) / len(communes)
    # P01 exige des fiches relues, des sources et limitations : ces donnees ne figurent pas dans Gold.
    # Ne pas assimiler p02 ou une ligne par commune a une fiche controlee.

    meteo = meteo.loc[(meteo["code_departement"].astype(str).str.strip().str.zfill(2) == "77") & meteo["date_validite"].dt.year.between(2024, 2025)].copy()
    if meteo["date_validite"].isna().any() or meteo["date_validite"].duplicated().any():
        raise ValueError("Dates meteo manquantes ou dupliquees dans la fenetre")
    levels = {"vert": 1, "jaune": 2, "orange": 3, "rouge": 4}
    niveau = meteo["niveau_danger"].astype(str).str.strip().str.lower().replace(levels)
    meteo["niveau_num"] = pd.to_numeric(niveau, errors="coerce")
    if meteo["niveau_num"].isna().any():
        raise ValueError("Niveau meteo non interpretable")
    jours_feu = set(feux.loc[feux["date_alerte"].dt.year.between(2024, 2025), "date_alerte"].dt.normalize())
    dates_meteo = set(meteo["date_validite"].dt.normalize())
    apparies = jours_feu & dates_meteo
    non_apparies = jours_feu - dates_meteo
    p03 = 100 * len(apparies) / len(jours_feu) if jours_feu else None
    meteo["jour_feu"] = meteo["date_validite"].dt.normalize().isin(jours_feu)
    matrices = {}
    for nom, seuil in (("jaune", 2), ("orange", 3)):
        vigilance = meteo["niveau_num"].ge(seuil)
        feu = meteo["jour_feu"]
        vp = int((vigilance & feu).sum())
        fn = int((~vigilance & feu).sum())
        fp = int((vigilance & ~feu).sum())
        vn = int((~vigilance & ~feu).sum())
        matrices[nom] = {"vp": vp, "fn": fn, "fp": fp, "vn": vn,
                         "k06_pct": round(100 * vp / (vp + fn), 2) if vp + fn else None,
                         "k07_jours_vigilance_theorique": vp + fp}

    return {
        "genere_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {"incendies": "scripts/pipeline_modelisation/data/processed/gold/fact_incendies.csv",
                    "foret": "scripts/pipeline_modelisation/data/processed/gold/dim_commune_foret.csv",
                    "meteo": "scripts/pipeline_modelisation/data/processed/gold/fact_meteo_danger.csv"},
        "periode_feux": "2019-2025", "periode_meteo": "2024-2025",
        "k01_total": int(feux["id_incendie"].nunique()),
        "k02_surface_totale_ha": round(float(feux["surface_brulee_ha"].sum(min_count=1)), 4),
        "surface_foret_ha": round(float(feux["surface_foret_ha"].sum(min_count=1)), 4),
        "nombre_communes_avec_feu": int(len(communes)),
        "k01_par_annee": annuels,
        "variations_absolues_annee_a_annee": [int(x) for x in ecarts],
        "variation_maximale_absolue_observee": int(ecarts.abs().max()) if not ecarts.empty else None,
        "tendance_et_bruit": "non estimables de facon robuste : 7 points annuels et saisonnalite non evaluee",
        "seuil_alerte_k01": None,
        "justification_seuil": "non fixe : seuil exigeant reference comparable, saisonnalite et decision metier",
        "p01_fiches_controlees_pct": None,
        "p01_raison": "aucun registre de validation des fiches dans les tables Gold",
        "p02_communes_deux_metriques_pct": round(p02, 2),
        "p02_nombre_eligibles": int(p02_valides.sum()),
        "p02_denominateur": int(len(communes)),
        "p03_couverture_jours_feu_pct": round(p03, 2) if p03 is not None else None,
        "p03_jours_feu_2024_2025": len(jours_feu),
        "p03_jours_apparies": len(apparies),
        "p03_jours_non_apparies": len(non_apparies),
        "jours_meteo_observables_2024_2025": int(len(meteo)),
        "meteo_matrices": matrices,
        "p04_temps_median_min": None,
        "p04_raison": "pas de journal d'essai avant/apres disponible",
        "k03_communes_sans_ratio": int(communes["k03"].isna().sum()),
        "k03_valeurs_inferables": int(communes["k03"].notna().sum()),
    }


if __name__ == "__main__":
    resultats = calculer()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(resultats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resultats, ensure_ascii=False, indent=2))
    print("\nResultats S3 ecrits dans :", OUT)
