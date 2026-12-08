# SDIS 77 — Pipeline de données (BDIFF, IGN, Météo des forêts)

Cette branche contient une implémentation **à faire relire par le responsable de modélisation**. Elle complète les documents existants sans les remplacer. Elle transforme trois sources préparées en tables analytiques Gold.

## Environnement (PowerShell)

Depuis la racine du dépôt `Fire-prediction-wall` :

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r scripts\pipeline_modelisation\requirements.txt
```

Puis entrer dans le dossier du pipeline :

```powershell
cd scripts\pipeline_modelisation
```

## Données locales attendues (non versionnées)

- `data/raw/bdiff/Incendies.csv` : export BDIFF filtré, département 77, 2021–2025, séparateur `;`, trois lignes de préambule.
- `data/raw/foret/BDFORET/1_DONNEES_LIVRAISON/BDF_2-0_SHP_LAMB93_D077/FORMATION_VEGETALE.shp` et fichiers associés `.dbf`, `.shx`, `.prj` : BD Forêt V2 IGN, millésime livré dans l'archive.
- `data/raw/communes/communes-50m.geojson` : contours communaux décompressés de `communes-50m.geojson.gz`.
- `data/raw/meteo/mdf_2024.csv.gz` et `mdf_2025.csv.gz` : archives Météo des forêts.

Ne pas committer les archives, données brutes, tables Gold ou fichiers de travail contenant de potentielles informations confidentielles. Les dossiers `data/raw/` et `data/processed/` sont ignorés par Git.

## Pipeline complet depuis `scripts/pipeline_modelisation`

```powershell
# BDIFF : 3 lignes de préambule, surface parcourue en m2 -> hectares
& "..\..\.venv\Scripts\python.exe" -m pipeline.prepare_bdiff

# IGN : contours reprojetés en Lambert-93 pour calculer les hectares par commune
& "..\..\.venv\Scripts\python.exe" -m pipeline.forest_geo `
  --foret-geo "data/raw/foret/BDFORET/1_DONNEES_LIVRAISON/BDF_2-0_SHP_LAMB93_D077/FORMATION_VEGETALE.shp" `
  --communes-geo "data/raw/communes/communes-50m.geojson" `
  --code-col code `
  --output "data/raw/foret_communes.csv"

# Meteo : departement 77, uniquement echeance J+1, 2024 et 2025
& "..\..\.venv\Scripts\python.exe" -m pipeline.prepare_meteo

# ETL et tables Gold
& "..\..\.venv\Scripts\python.exe" -m pipeline.etl `
  --incendies "data/raw/incendies.csv" `
  --foret "data/raw/foret_communes.csv" `
  --meteo "data/raw/meteo.csv" `
  --output "data/processed"

# Tests de logique sur donnees synthetiques
& "..\..\.venv\Scripts\python.exe" -m pytest -q
```

Les sorties figurent dans `data/processed/gold/` en CSV et Parquet :
`fact_incendies`, `dim_commune_foret`, `fact_meteo_danger`, `kpi_commune_annee`, `jointure_meteo_feu_jour`, `kpi_seuils` et `rapport_qualite.json`.

## Validation locale du 8 décembre 2026

Résultats rapportés lors de l'exécution locale (données non incluses au dépôt) : **147 incendies**, **507 communes**, **151 045,65 ha de formations forestières intersectées**, **240 jours météo** (2024–2025), **0 code de commune incendiée sans surface boisée**, **0 K03 indisponible**, **92 jours avec incendie sans météo correspondante**. À recontrôler sur les sources originales et avant toute diffusion métier.

- `K03` actuellement : `1000 × surface parcourue des incendies (ha) / surface de formations végétales IGN (ha)` ; **la surface parcourue n'est pas nécessairement la surface de forêt brûlée**. L'intitulé de l'indicateur doit être validé avant publication.
- `K06` : sensibilité historique du seuil météo sur **les seuls jours documentés**, pas sur l'ensemble 2021–2025. `K07` : nombre de journées atteignant le seuil, **pas** nombre d'interventions effectivement réalisées.
- Les archives météo contiennent des niveaux `niveau_j1` et `niveau_j2` ; l'adaptateur sélectionne J+1 et suppose `date_validite = date UTC de publication + 1 jour`. Cette convention doit être confirmée à partir de la documentation officielle.
- La couche `FORMATION_VEGETALE` peut inclure des catégories qui ne correspondent pas toutes à une forêt arborée ; la nomenclature IGN doit être vérifiée pour arrêter la définition de « surface boisée ».
- Le jeu de contours « 50m » est généralisé, et les millésimes des couches géographiques diffèrent de la période d'étude. Les surfaces sont estimées, non des mesures annuelles exactes.
- BDIFF contient potentiellement des surfaces non forestières. Les résultats décrivent **l'export filtré** (type F, département 77), pas nécessairement tous les feux du département.
- Aucun chiffre présenté ne mesure un impact causal, le déploiement des équipes SDIS ni les coûts opérationnels.

## Sources et documentation

- BDIFF : https://bdiff.agriculture.gouv.fr/incendies
- Météo des forêts : https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets
- BD Forêt V2 : https://geoservices.ign.fr/bdforet
- Contours : https://www.data.gouv.fr/datasets/contours-administratifs
- Schémas internes : `config/colonnes.md`

Documenter avant livraison finale les URL précises de chaque ressource, les licences, les millésimes et les dates de téléchargement. Faire valider les définitions de KPI avec l'équipe.
