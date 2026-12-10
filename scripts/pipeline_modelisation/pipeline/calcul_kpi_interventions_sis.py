from pathlib import Path
import calendar
import numpy as np
import pandas as pd

GOLD = Path(__file__).resolve().parents[1] / "data/processed/gold"

sis = pd.read_csv(
    GOLD / "fact_interventions_sis_77_2020_2024.csv"
)

cross = pd.read_csv(
    GOLD / "fact_croisement_bdiff_sis_77_2020_2024.csv"
)

assert len(sis) == 5
assert sis["annee"].is_unique
assert sorted(sis["annee"].tolist()) == list(range(2020, 2025))
assert cross["annee"].is_unique

colonnes = [
    "annee", "total_interventions", "incendies_total",
    "feux_vegetations", "secours_a_personne",
    "carences_ambulancieres",
]

kpi = sis[colonnes].copy()

for c in colonnes[1:]:
    kpi[c] = pd.to_numeric(kpi[c], errors="raise")
    if kpi[c].isna().any() or (kpi[c] < 0).any():
        raise ValueError(f"Valeurs invalides dans {c}")

if (kpi["total_interventions"] <= 0).any():
    raise ValueError("Total des interventions nul")

if (kpi["incendies_total"] <= 0).any():
    raise ValueError("Total des incendies nul")

kpi = kpi.sort_values("annee")

kpi["k_sis_01_interventions"] = kpi["total_interventions"]

kpi["k_sis_02_evolution_pct"] = (
    kpi["total_interventions"].pct_change(fill_method=None) * 100
).round(2)

kpi["k_sis_03_part_incendies_pct"] = (
    100 * kpi["incendies_total"] / kpi["total_interventions"]
).round(2)

kpi["k_sis_04_part_vegetation_pct"] = (
    100 * kpi["feux_vegetations"] / kpi["incendies_total"]
).round(2)

kpi["k_sis_05_part_suap_pct"] = (
    100 * kpi["secours_a_personne"] / kpi["total_interventions"]
).round(2)

kpi["k_sis_06_part_carences_pct"] = (
    100 * kpi["carences_ambulancieres"] / kpi["total_interventions"]
).round(2)

kpi["k_sis_07_interventions_jour"] = kpi.apply(
    lambda r: round(
        r["total_interventions"] /
        (366 if calendar.isleap(int(r["annee"])) else 365), 2
    ),
    axis=1
)

kpi = kpi.merge(
    cross[["annee", "bdiff_feux"]],
    on="annee",
    how="left",
    validate="one_to_one"
)

if kpi["bdiff_feux"].isna().any():
    raise ValueError("Annees BDIFF manquantes")

kpi["k_sis_08_ratio_sis_bdiff"] = (
    kpi["feux_vegetations"] /
    kpi["bdiff_feux"].replace(0, np.nan)
).round(2)

sortie = GOLD / "kpi_interventions_sis_77_2020_2024.csv"
kpi.to_csv(sortie, index=False, encoding="utf-8-sig")

print("KPI SIS calcules avec succes.")
print("Fichier :", sortie)
print(kpi[[
    "annee",
    "k_sis_01_interventions",
    "k_sis_02_evolution_pct",
    "k_sis_03_part_incendies_pct",
    "k_sis_04_part_vegetation_pct",
    "k_sis_05_part_suap_pct",
    "k_sis_06_part_carences_pct",
    "k_sis_07_interventions_jour",
    "k_sis_08_ratio_sis_bdiff"
]].to_string(index=False))
