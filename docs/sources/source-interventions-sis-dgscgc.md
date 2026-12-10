# Fiche Source & Audit Qualité — Interventions Réalisées par les SIS (DGSCGC, 2020–2024)

**Responsabilité :** Sources, Qualité & Gouvernance — Harald Maforikan (Groupe 8)  
**Dernière vérification officielle `data.gouv.fr` :** 10 décembre 2026

## 1. Métadonnées officielles de la source
- **Titre officiel :** *Interventions réalisées par les services d'incendie et de secours*
- **URL officielle :** https://www.data.gouv.fr/datasets/interventions-realisees-par-les-services-d-incendie-et-de-secours
- **Identifiant `data.gouv.fr` :** `53699736a3a729239d204c29`
- **Producteur :** Ministère de l'Intérieur — Direction générale de la sécurité civile et de la gestion des crises (**DGSCGC**)
- **Licence :** Licence Ouverte / Open Licence (`fr-lo`, équivalent `CC-BY-4.0`)
- **Granularité & fréquence :** Départementale (`SDIS`, `BSPP`, `BMPM`), publication **annuelle**
- **Couverture retenue pour le projet SDIS 77 :** **`2020–2024`** (`5` fichiers Parquet dans `scripts/pipeline_modelisation/data/raw/interventions_sis/`)

## 2. Calendrier officiel et justification de l'absence de 2025
- Les exports DGSCGC présentent un **délai récurrent de 12 à 19 mois** après la clôture de l'année civile (`2023` publié le 4 août 2025 ; `2024` publié le **2 juillet 2026**).
- En conséquence, **aucune donnée d'intervention SIS `2025` ni `2026` n'est publiée à ce jour**.
- **Règle de gouvernance du projet :** les analyses croisant les interventions réelles portent strictement sur **`2020–2024`** (départ fixé à `2020`, `2019` exclu du socle principal). Les années **`2025–2026`** (BDIFF `2025`, Météo des Forêts `2025–2026`, mégafeu juillet `2026`) sont traitées séparément en **analyse complémentaire sans SIS**.

## 3. Règles métier officielles (DGSCGC) & RGPD
1. **Règle anti-double comptage « Incendies »** : la colonne `Incendies` somme les colonnes `Feux` **à l'exclusion de `dont feux de cheminées`** (déjà inclus dans `Feux d'habitations-bureaux`).
2. **Définition officielle `Malaises à domicile : carence`** : interventions assurées par le SDIS qui auraient dû être prises en charge par un transporteur sanitaire privé (`77 645` sorties en Seine-et-Marne sur `2020–2024`, soit `14,08 %` de l'activité).
3. **Conformité RGPD** : aucune fiche individuelle d'intervention n'est diffusée en open data (risque de réidentification indirecte). L'usage des futures données 1st-Party **NexSIS 18-112** (en production au SDIS 77 depuis S1 2025) nécessitera une anonymisation stricte à la maille secteur/horaire.

## 4. Anomalies techniques détectées & corrigées dans le pipeline ETL
- **Corruptions d'encodage en `2022` et `2024`** : mojibake sur les en-têtes (`ŕ` → `a`, `č` → `e`), séparateurs de milliers corrompus en `?` (`"1?786"`) et types mixtes (`int64` / `float64` / `str`) corrigés dans `scripts/pipeline_modelisation/pipeline/prepare_interventions_sis.py`.
- **Anomalie de codification SDIS 77** : `0` « Fausses alertes » et `0` « Piquets de sécurité » déclarés sur `2020–2024` (contre `6 525` fausses alertes dans les Yvelines et `1 042` en Essonne). Ne pas comparer ces deux indicateurs bruts entre SDIS sans harmonisation de nomenclature.

## 5. Chiffres de référence vérifiés pour la Seine-et-Marne (77 · 2020–2024)
- **Total interventions :** `551 641` (`#9` en France, `~302` sorties/jour)
- **Secours à personne (SUAP) :** `463 425` (`84,01 %`), dont `77 645` carences (`14,08 %`)
- **Incendies :** `26 084` (`4,73 %`, `#10` en France)
- **Feux de végétations :** `2 518` (**`#1` d'Île-de-France** — ratio **`×16,35`** vs `154` feux BDIFF sur la même période, Pearson `r = 0,9231`)
- **Feux de locaux agricoles :** `98` (**`#1` d'Île-de-France**)
