import pandas as pd
import unicodedata
import re
from pathlib import Path

BASE = Path("docs/analyse")
SOURCE = BASE / "classement-communes-enrichi.csv"
SORTIE = BASE / "classement-communes-reglementaire.csv"
RAPPORT = BASE / "croisement-reglementaire.md"

# Communes de Seine-et-Marne citees dans l'annexe 1
# de l'arrete du 13 avril 2026 (version en vigueur).
COMMUNES_CLASSEES = [
    "Acheres-la-Foret",
    "Arbonne-la-Foret",
    "Bourron-Marlotte",
    "Fleury-en-Biere",
    "Fontainebleau",
    "Le Vaudoue",
    "Noisy-sur-Ecole",
    "Recloses",
    "Ury",
    "Grez-sur-Loing",
    "La Chapelle-la-Reine",
    "Larchant",
    "Saint-Pierre-les-Nemours",
    "Villiers-sous-Grez",
    "Nemours",
    "Poligny",
]

def normaliser(valeur):
    texte = unicodedata.normalize("NFKD", str(valeur))
    texte = "".join(
        c for c in texte if not unicodedata.combining(c)
    )
    return re.sub(r"[^a-z0-9]", "", texte.lower())

df = pd.read_csv(
    SOURCE,
    encoding="utf-8-sig",
    dtype={"code_insee": str}
)

if df["commune"].isna().any():
    raise ValueError("Des noms de communes sont manquants.")

cles_officielles = {normaliser(x) for x in COMMUNES_CLASSEES}
df["commune_normalisee"] = df["commune"].map(normaliser)

if df["code_insee"].duplicated().any():
    raise ValueError("Codes INSEE dupliques.")

df["massif_classe_2026"] = (
    df["commune_normalisee"].isin(cles_officielles)
)

df = df.drop(columns="commune_normalisee")

# Aucun changement dans les indicateurs historiques.
df.to_csv(SORTIE, index=False, encoding="utf-8-sig")

top = df.sort_values(
    "nb_incendies", ascending=False
).head(10)

nb = int(df["massif_classe_2026"].sum())

lignes = [
    "# Croisement avec le classement reglementaire 2026",
    "",
    "Source : arrete du 13 avril 2026 modifiant "
    "l'arrete du 6 fevrier 2024, annexe 1.",
    "https://www.legifrance.gouv.fr/loda/id/"
    "JORFTEXT000049111873/2026-08-30",
    "",
    "Le classement concerne des portions de massifs, "
    "pas necessairement toute la commune.",
    "",
    f"Communes avec incendies historiques : {len(df)}",
    f"Communes correspondantes a l'arrete : {nb}",
    "",
    "## Top 10 historique et statut reglementaire",
    "",
    "| Commune | Incendies | Commune concernee |",
    "|---|---:|---|",
]

for _, r in top.iterrows():
    statut = "Oui" if r["massif_classe_2026"] else "Non"
    lignes.append(
        f'| {r["commune"]} | {int(r["nb_incendies"])} '
        f'| {statut} |'
    )

lignes += [
    "",
    "## Interpretation",
    "",
    "Ce croisement est descriptif. Il ne valide pas "
    "automatiquement un score de risque ni la "
    "priorite operationnelle d'une commune.",
    "",
]

RAPPORT.write_text("\n".join(lignes), encoding="utf-8")

print("\n=== CROISEMENT REGLEMENTAIRE ===")
print("Communes avec incendies :", len(df))
print("Communes concernees par l'arrete :", nb)
print(
    top[["commune", "nb_incendies", "massif_classe_2026"]]
    .to_string(index=False)
)
print("\nFichiers crees :", SORTIE, RAPPORT)
