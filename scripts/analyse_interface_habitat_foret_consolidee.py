from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "scripts/pipeline_modelisation/data/raw"
BDTOPO = ROOT / "data/externes/bdtopo_77"
DOCS = ROOT / "docs/analyse"

DISTANCES = [50, 100, 200]

print("=== SDIS 77 : ANALYSE GEOGRAPHIQUE CONSOLIDEE ===")

# 1. Identifier les communes historiques
historique = pd.read_csv(
    DOCS / "classement-communes-insee.csv",
    encoding="utf-8-sig",
    dtype={"code_insee": str}
)

codes = set(historique["code_insee"])

if not codes:
    raise ValueError("Aucune commune historique trouvee.")

# 2. Charger les communes precises IGN
gpkg = next(BDTOPO.glob("*.gpkg"))

communes = gpd.read_file(
    gpkg,
    layer="commune",
    columns=["code_insee", "nom_officiel"]
)

communes = communes[
    communes["code_insee"].isin(codes)
].copy()

if len(communes) != len(codes):
    raise ValueError(
        f"Communes IGN retrouvees : {len(communes)}/{len(codes)}"
    )

if communes.crs.to_epsg() != 2154:
    communes = communes.to_crs("EPSG:2154")

if communes["code_insee"].duplicated().any():
    raise ValueError("Communes IGN dupliquees.")

print("Communes IGN :", len(communes))

# 3. Definir uniquement la zone d'etude
zone = communes.geometry.union_all()

# 4. Charger les formations vegetales dans la zone
shp = next(RAW.rglob("FORMATION_VEGETALE.shp"))

foret = gpd.read_file(
    shp,
    mask=zone.buffer(200)
)

foret = foret.to_crs("EPSG:2154")

# Definition exploratoire : formations forestieres arborees
# Inclus : forets fermees arborees, forets ouvertes, peupleraies
# Exclus : landes (LA4), sans couvert arbore (FF0)
codes_foret = (
    foret["CODE_TFV"]
    .fillna("")
    .astype(str)
    .str.strip()
)

selection_foret = (
    (codes_foret.str.startswith(("FF1", "FF2", "FF3", "FO")))
    | codes_foret.eq("FP")
)

print("Polygones avant filtre :", len(foret))
foret = foret.loc[selection_foret].copy()
print("Polygones forestiers retenus :", len(foret))

if foret.empty:
    raise ValueError("Aucune formation forestiere retenue.")
foret = foret[
    foret.geometry.notna()
    & ~foret.geometry.is_empty
].copy()

print("Formations vegetales :", len(foret))

# 5. Charger seulement les batiments de la zone
batiments = gpd.read_file(
    gpkg,
    layer="batiment",
    mask=zone,
    columns=[
        "cleabs",
        "usage_1",
        "nature",
        "nombre_de_logements"
    ]
)

batiments = batiments.to_crs("EPSG:2154")

batiments = batiments[
    batiments.geometry.notna()
    & ~batiments.geometry.is_empty
].copy()

batiments = batiments.drop_duplicates("cleabs")

print("Batiments candidats :", len(batiments))

# 6. Affecter chaque batiment a une seule commune
points = batiments[["cleabs", "geometry"]].copy()

points["geometry"] = (
    points.geometry.representative_point()
)

jointure = gpd.sjoin(
    points,
    communes[["code_insee", "geometry"]],
    how="inner",
    predicate="within"
)

jointure = jointure.drop_duplicates("cleabs")

batiments = batiments.merge(
    jointure[["cleabs", "code_insee"]],
    on="cleabs",
    how="inner",
    validate="one_to_one"
)

batiments = gpd.GeoDataFrame(
    batiments,
    geometry="geometry",
    crs="EPSG:2154"
).reset_index(drop=True)

batiments["residentiel"] = (
    batiments["usage_1"]
    .fillna("")
    .astype(str)
    .str.contains("sidentiel", case=False, regex=False)
)

print("Batiments attribues :", len(batiments))

# 7. Calculer les proximites sans buffer geant
index_foret = foret.sindex

for distance in DISTANCES:
    print(f"Calcul proximite {distance} m")

    paires = index_foret.query(
        batiments.geometry,
        predicate="dwithin",
        distance=distance
    )

    proche = np.zeros(len(batiments), dtype=bool)

    if paires.size:
        proche[np.unique(paires[0])] = True

    batiments[f"proche_{distance}m"] = proche

# 8. Agreger par commune
lignes = []

for code, groupe in batiments.groupby("code_insee"):
    residentiels = groupe[groupe["residentiel"]]

    ligne = {
        "code_insee": code,
        "nb_batiments": len(groupe),
        "nb_residentiels": len(residentiels)
    }

    for distance in DISTANCES:
        colonne = f"proche_{distance}m"

        nombre = int(groupe[colonne].sum())
        nb_res = int(residentiels[colonne].sum())

        ligne[f"nb_proches_{distance}m"] = nombre
        ligne[f"part_proches_{distance}m_pct"] = (
            100 * nombre / len(groupe)
        )

        ligne[f"nb_residentiels_proches_{distance}m"] = nb_res
        ligne[f"part_residentiels_{distance}m_pct"] = (
            100 * nb_res / len(residentiels)
            if len(residentiels) else np.nan
        )

    lignes.append(ligne)

resultat = pd.DataFrame(lignes)

resultat = communes[
    ["code_insee", "nom_officiel"]
].merge(
    resultat,
    on="code_insee",
    how="left",
    validate="one_to_one"
)

if resultat["nb_batiments"].isna().any():
    raise ValueError("Communes sans batiments attribues.")

# 9. Controles de coherence
for d1, d2 in [(50, 100), (100, 200)]:
    if not (
        resultat[f"nb_proches_{d1}m"]
        <= resultat[f"nb_proches_{d2}m"]
    ).all():
        raise ValueError("Proximites non croissantes.")

# 10. Enrichissement avec les KPI existants
resultat = resultat.merge(
    historique,
    on="code_insee",
    how="left",
    validate="one_to_one"
)

if resultat["nb_incendies"].isna().any():
    raise ValueError("Jointure historique incomplete.")

# 11. Export
sortie = DOCS / f"interface-habitat-foret-{len(resultat)}-communes.csv"

resultat.to_csv(
    sortie,
    index=False,
    encoding="utf-8-sig"
)

colonnes = [
    "nom_officiel",
    "nb_batiments",
    "part_proches_50m_pct",
    "part_proches_100m_pct",
    "part_proches_200m_pct",
    "nb_incendies",
    "K03"
]

print("\n=== TOP 15 PROXIMITE A 100 M ===")
print(
    resultat.nlargest(
        15, "part_proches_100m_pct"
    )[colonnes].round(2).to_string(index=False)
)

print("\n=== CONTROLES ===")
print("Communes traitees :", len(resultat))
print("Batiments analyses :", len(batiments))
print("Jointures historiques manquantes : 0")
print("Proportions croissantes : OK")
print("Fichier cree :", sortie)

