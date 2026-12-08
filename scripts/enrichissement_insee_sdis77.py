from pathlib import Path
import pandas as pd

BASE = Path("docs/analyse")
INSEE = Path("data/externes/insee/donnees_communes.csv")

SOURCE = BASE / "classement-communes-reglementaire.csv"
SORTIE = BASE / "classement-communes-insee.csv"
RAPPORT = BASE / "croisement-population-insee.md"

# 1. Lecture des populations officielles
pop = pd.read_csv(
    INSEE,
    sep=None, engine="python",
    encoding="utf-8-sig",
    dtype=str
)

colonnes = ["DEP", "COM", "Commune", "PMUN"]
absentes = set(colonnes) - set(pop.columns)

if absentes:
    raise ValueError(f"Colonnes INSEE absentes : {absentes}")

# 2. Garder uniquement la Seine-et-Marne
pop["DEP"] = pop["DEP"].str.strip()
pop = pop[pop["DEP"] == "77"].copy()

pop["code_insee"] = (
    pop["COM"].str.strip().str.zfill(5)
)

pop["population_municipale_2023"] = pd.to_numeric(
    pop["PMUN"].str.replace(" ", "", regex=False),
    errors="coerce"
)

if pop["code_insee"].duplicated().any():
    raise ValueError("Codes INSEE dupliques dans la source.")

if pop["population_municipale_2023"].isna().any():
    raise ValueError("Populations INSEE manquantes ou invalides.")

pop = pop[
    ["code_insee", "Commune", "population_municipale_2023"]
].rename(columns={"Commune": "nom_insee"})

# 3. Lecture de notre classement reglementaire
df = pd.read_csv(
    SOURCE,
    encoding="utf-8-sig",
    dtype={"code_insee": str}
)

if df["code_insee"].duplicated().any():
    raise ValueError("Codes INSEE dupliques dans le classement.")

# 4. Jointure par code INSEE
df = df.merge(
    pop,
    on="code_insee",
    how="left",
    validate="one_to_one",
    indicator=True
)

non_trouvees = df[df["_merge"] != "both"]

if not non_trouvees.empty:
    print("Communes sans correspondance INSEE :")
    print(non_trouvees[["code_insee", "commune"]])
    raise ValueError("Jointure INSEE incomplete.")

df = df.drop(columns="_merge")

if len(df) != 46:
    raise ValueError(
        f"Nombre inattendu de communes : {len(df)}"
    )

# 5. Classements descriptifs
df["population_municipale_2023"] = (
    df["population_municipale_2023"].astype(int)
)

cols = [
    "commune",
    "code_insee",
    "population_municipale_2023",
    "nb_incendies",
    "surface_foret_ha",
    "K03",
    "massif_classe_2026"
]

top_population = df.nlargest(
    10, "population_municipale_2023"
)

top_incendies = df.nlargest(
    10, "nb_incendies"
)

# 6. Export
df.to_csv(
    SORTIE,
    index=False,
    encoding="utf-8-sig"
)

rapport = [
    "# Croisement des incendies avec la population INSEE",
    "",
    "Source : INSEE, populations legales 2023,",
    "en vigueur au 1er janvier 2026.",
    "https://www.insee.fr/fr/statistiques/8680726",
    "",
    "## Controle qualite",
    "",
    f"- Communes enrichies : {len(df)}",
    "- Jointures manquantes : 0",
    "- Cle de jointure : code INSEE",
    "",
    "## Top 10 des communes avec incendies, par population",
    "",
    top_population[cols].to_markdown(index=False),
    "",
    "## Top 10 par nombre d'incendies",
    "",
    top_incendies[cols].to_markdown(index=False),
    "",
    "## Limites",
    "",
    "- La population municipale ne mesure pas directement",
    "  la population exposee a un feu de foret.",
    "- Aucun taux de risque individuel n'est calcule.",
    "- Les incendies couvrent 2021-2025, tandis que",
    "  la population correspond au millesime 2023.",
    "- La proximite habitat-foret doit encore etre etudiee.",
    ""
]

RAPPORT.write_text(
    "\n".join(rapport),
    encoding="utf-8"
)

print("\n=== ENRICHISSEMENT INSEE TERMINE ===")
print("Communes enrichies :", len(df))
print("Jointures manquantes : 0")

print("\n=== TOP 10 PAR POPULATION ===")
print(
    top_population[
        ["commune", "population_municipale_2023",
         "nb_incendies", "massif_classe_2026"]
    ].to_string(index=False)
)

print("\n=== TOP 10 PAR INCENDIES AVEC POPULATION ===")
print(
    top_incendies[
        ["commune", "nb_incendies",
         "population_municipale_2023", "K03"]
    ].to_string(index=False)
)

print("\nFichiers crees :")
print(SORTIE)
print(RAPPORT)

