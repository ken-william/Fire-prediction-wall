# Analyse Consolidée — Interventions Réelles DGSCGC SIS (2020–2024) vs Extension Veille (2025–2026)

**Projet :** SDIS 77 — Prévention & Pré-positionnement Feux de Forêt et de Végétation (Saison 2027)  
**Sources croisées :** DGSCGC `interventions-SIS-2020..2024.parquet` (Ministère de l'Intérieur) · BDIFF 77 (`2020–2025`) · Météo des Forêts (`2024–2026`) · IGN BD TOPO 2026 & BD Forêt V2  
**Date de mise à jour :** 10 décembre 2026

---

## 1. Règle méthodologique : séparation stricte des deux périmètres temporels

L'intégration des **données réelles d'interventions des SIS (DGSCGC, 2020–2024)** redéfinit la borne de départ du projet à **2020** (l'année `2019` — `12` feux BDIFF — est sortie du socle principal) et impose une **séparation hermétique** entre deux régimes de données afin de ne jamais biaiser les indicateurs :

| Périmètre | Période | Sources disponibles | Ce qu'on peut prouver (Questions / Réponses) | Ce qu'on ne mélange PAS |
|---|---|---|---|---|
| **Périmètre A — Socle consolidé AVEC interventions réelles** | **2020–2024** (5 ans) | DGSCGC SIS (toutes interventions) + BDIFF (type F) + BD Forêt + BD TOPO + INSEE (+ MDF 2024) | Charge réelle du SDIS 77 (`551 641` sorties), tension SUAP (`84,01 %`), **ratio iceberg feux de végétations vs BDIFF (`×16,35`)**, corrélation annuelle (`r = 0,9231`), classement Île-de-France & France. | Aucune donnée 2025–2026 dans les ratios SIS. |
| **Périmètre B — Extension & Veille récente SANS interventions SIS** | **2025–2026** (2 ans) | BDIFF 2025 (`55` feux) + Météo des Forêts `2025–2026` (`22 → 89` j Jaune+) + Bilan ouvert Juillet 2026 (`1 960 ha`) + Preuve Pyronear avril 2026 (`-20 min`) | Basculement climatique (`×4,05` jours Jaune/Orange), rupture à queue lourde (`1 960 ha`), preuve terrain Pyronear et calibration budgétaire Option C (`2027`). | Pas d'interventions SIS 2025–2026 publiées à ce jour : pas de calcul de part SUAP ni de volume SIS 2025–2026. |

---

## 2. Les 4 découvertes majeures apportées par les interventions réelles (2020–2024)

### Découverte 1 — L'iceberg caché des feux de végétations (`×16,35` vs BDIFF !)
Sur `2020–2024`, la BDIFF (feux de forêt type F uniquement) n'enregistre que **`154` feux** (`45,2918 ha`, `47` communes), alors que le SDIS 77 est réellement intervenu sur **`2 518` feux de végétations** (`+ 98` feux de locaux agricoles) :

| Année | Total SIS 77 | SUAP (`%`) | Carences amb. | Incendies | Feux végétations (SIS) | Feux locaux agric. | Feux forêt (BDIFF) | Surface BDIFF (ha) | Ratio SIS / BDIFF |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **2020** | 106 571 | 89 490 (84,0 %) | 18 372 | 5 806 | **852** | 25 | 62 | 24,1118 | ×13,74 |
| **2021** | 116 228 | 98 994 (85,2 %) | 22 363 | 4 807 | **348** | 24 | 29 | 5,7140 | ×12,00 |
| **2022** | 117 994 | 100 411 (85,1 %) | 17 971 | 5 462 | **662** | 24 | 35 | 10,9841 | ×18,91 |
| **2023** | 104 183 | 86 822 (83,3 %) | 9 907 | 5 274 | **431** | 9 | 18 | 4,2300 | ×23,94 |
| **2024** | 106 665 | 87 708 (82,2 %) | 9 032 | 4 735 | **225** | 16 | 10 | 0,2519 | ×22,50 |
| **Cumul 2020–2024** | **551 641** | **463 425 (84,01 %)** | **77 645 (14,08 %)** | **26 084** | **2 518** | **98** | **154** | **45,2918** | **×16,35** |

- **La BDIFF ne capture que `6,12 %` des feux de végétations réels du SDIS 77.** Les **`93,88 %` restants** (chaumes, bords de routes/autoroutes/voies ferrées, friches, broussailles périurbaines) représentent l'essentiel de la sollicitation estivale des engins.
- **Corrélation annuelle très forte** : Pearson **`r = 0,9231`** entre `Feux de végétations SIS` et `Feux BDIFF`, et **`r = 0,9524`** avec les `Surfaces brûlées BDIFF (ha)`. Les années sèches font exploser **simultanément** les deux fronts.

### Découverte 2 — La contrainte structurelle du SUAP (`84,01 %` de l'activité)
- Avec **`551 641` interventions** sur 5 ans (**#9e département de France sur 107**, soit **`302` sorties/jour**), dont **`84,01 %` de Secours à personne (SUAP)** et **`77 645` carences ambulancières (`14,08 %`)**, le SDIS 77 est sous tension permanente.
- **Preuve chiffrée contre l'Option B (garde 24h uniforme)** : immobiliser des volontaires 24h/24 sur 89 jours d'été sec entre directement en conflit avec un cœur d'activité composé à `84 %` de SUAP. L'Option C (`12h–20h`, capturant **`90,84 %`** des surfaces brûlées sur `2020–2024`) devient une nécessité opérationnelle prouvée.

### Découverte 3 — Seine-et-Marne : n°1 d'Île-de-France sur les feux de végétations et agricoles
| Département (2020–2024) | Total interventions | SUAP (`%`) | Incendies | Feux végétations | Feux locaux agricoles | Part vég. / Incendies |
|---|---:|---:|---:|---:|---:|---:|
| **77 · Seine-et-Marne** | **551 641** | **84,01 %** | **26 084** | **2 518 (#1 ÎdF)** | **98 (#1 ÎdF)** | **9,65 %** |
| 91 · Essonne | 475 264 | 82,23 % | 20 762 | 2 405 | 57 | 11,58 % |
| 78 · Yvelines | 496 162 | 83,94 % | 26 155 | 2 242 | 27 | 8,57 % |
| BSPP · Paris & PC | 2 354 905 | 87,82 % | 62 348 | 1 825 | 46 | 2,93 % |
| 95 · Val-d'Oise | 421 284 | 80,23 % | 25 059 | 317 | 31 | 1,27 % |

### Découverte 4 — Audit qualité des fichiers DGSCGC SIS (2020–2024)
1. **Corruptions d'encodage en 2022 et 2024** : séparateurs de milliers corrompus en `?` (`"1?786"`), caractères accentués corrompus (`ŕ` → `a`, `č` → `e`), types mixtes (`float64` / `int64` / `str`) corrigés dans `prepare_interventions_sis.py`.
2. **Anomalie de codification SDIS 77** : `0` « Fausses alertes » et `0` « Piquets de sécurité » déclarés sur 5 ans (vs `6 525` fausses alertes dans le 78 et `1 042` dans le 91), signalant une ventilation comptable différente à ne pas comparer telle quelle entre SDIS.

---

## 3. Tables Gold générées (directement accessibles après `git pull`)

Toutes les tables nettoyées sont publiées en **CSV** et **Parquet** dans `scripts/pipeline_modelisation/data/processed/gold/` :
- `fact_interventions_sis_france_2020_2024.csv` / `.parquet`
- `fact_interventions_sis_77_2020_2024.csv` / `.parquet`
- `fact_croisement_bdiff_sis_77_2020_2024.csv` / `.parquet`
- `fact_synthese_perimetres_77_2020_2026.csv` / `.parquet`
- `rapport_qualite_sis.json`
