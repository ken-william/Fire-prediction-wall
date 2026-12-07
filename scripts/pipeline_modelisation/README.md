# SDIS 77 — Pipeline DataOps (implémentation à valider sur données réelles)

**Objet.** Compléter la documentation `docs/modelisation/` existante (branche `feature/modelisation-dataviz-mercredi`) par une implémentation **séparée** destinée à la couche analytique publique. Respecter Bronze -> Silver -> Gold, sans modifier la documentation originale de Mike. Ce code représente une contribution technique de relais, à faire relire/valider par lui.

## Ce qui fonctionne
- Lecture CSV des 3 sources préparées (`incendies`, `foret`, `meteo`) ; détection séparateur, encodages courants.
- Contrôles de clés, dates, doublons, unités, niveaux météo ; refus d'identifier artificiellement des événements.
- Standardisation dans la mémoire, calculs Gold `k03`, `k06`, `k07` avec filtres du 77, exports Parquet + CSV, rapport qualité JSON.
- Module géospatial optionnel IGN + communes pour calculer des hectares boisés par intersection en Lambert-93.
- Tests automatiques sur des **jeux synthétiques uniquement**.

## Ce qui reste à faire avant un vrai livrable validé
- Télécharger les **véritables** exports BDIFF 2021–2025 via le site officiel et contrôler exhaustivité, régime de définition et couverture du département. La BDIFF autorise l'export CSV depuis les résultats filtrés.
- Télécharger le CSV compressé Météo des forêts et confirmer noms de colonnes, échéance et saisons disponibles (depuis 2023) ; mapper vers `meteo.csv`.
- Récupérer la BD Forêt IGN et les polygones communaux compatibles (codes INSEE) ; faire tourner `forest_geo.py` puis vérifier les surfaces calculées.
- Documenter pour chaque ressource : URL, licence, date de téléchargement, période, colonnes exactes et transformations dans un manifeste.
- Produire `incendies.csv`, `meteo.csv` et `foret_communes.csv` selon `config/colonnes.md` à partir de données officielles. Aucun adaptateur aux schémas bruts n'est fourni tant que les colonnes réelles ne sont pas inspectées.
- Réconcilier couverture temporelle et spatialité ; si l'export officiel n'est pas journalier pour la période choisie, ne pas conclure.
- Ajouter la gestion du périmètre de saison pour K06/K07 (comparer uniquement jours valides) et rapporter l'absence de météo via `jours_avec_feu_sans_meteo`.
- En l'absence d'exports internes SDIS, **ne pas** présenter de coûts ou de déploiements de moyens réels.
- Faire réviser et intégrer cette branche par le responsable de modélisation.

## Installation (PowerShell depuis la racine du dossier)
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

## Calcul optionnel de la forêt communale
```powershell
.\.venv\Scripts\python.exe -m pip install geopandas pyogrio
.\.venv\Scripts\python.exe -m pipeline.forest_geo --foret-geo data/raw/foret_ign.gpkg --communes-geo data/raw/communes_77.geojson --code-col code_insee --output data/raw/foret_communes.csv
```
Vérifier CRS, nomenclature forestière et millésimes avant ce calcul. Le calcul suppose que la couche IGN ne contient que les formations boisées retenues (ne pas inclure arbitrairement toutes les formations semi-naturelles).

## Exécution ETL
```powershell
.\.venv\Scripts\python.exe -m pipeline.etl --incendies data/raw/incendies.csv --foret data/raw/foret_communes.csv --meteo data/raw/meteo.csv --output data/processed
```
Exports attendus dans `data/processed/gold` : `fact_incendies`, `dim_commune_foret`, `fact_meteo_danger`, `kpi_commune_annee`, `jointure_meteo_feu_jour`, `kpi_seuils` en `.csv` et `.parquet` et `rapport_qualite.json`.

## Décisions et limites méthodologiques
- `k03 = 1000 × surface_brulee_ha / surface_boisee_ha`, avec dénominateur unique par commune ; quand la surface est absente, le KPI reste indisponible.
- `k06 = 100 × VP / (VP+FN)` ; `k07 = VP+FP` par saison/échantillon observé. Ne jamais évaluer une fenêtre de cinq ans avec météo absente avant 2023.
- `FP` signifie « alerte sans feu enregistré », pas une erreur météorologique ni une preuve de mobilisation inutile.
- Le modèle n'établit aucun effet causal du pré-positionnement.
- Les résultats de `pytest` sont synthétiques et ne représentent **aucun** résultat SDIS 77.

## Sources officielles
- BDIFF : https://bdiff.agriculture.gouv.fr/incendies
- Archives MdF : https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets
- BD Forêt V2 IGN : https://www.data.gouv.fr/datasets/bd-foret-r
- INSEE COG : https://www.insee.fr/fr/information/2560452

## Organisation recommandée Git
Ajouter cette implémentation sous un nom indépendant, par ex. `scripts/pipeline_relais/`, ou via une branche dédiée à faire relire par Mike ; éviter de fusionner du code non validé sans discussion. Ne pas versionner `data/raw/` contenant d'éventuelles données confidentielles. Les sorties Gold sont régénérables.
