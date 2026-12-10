# SDIS 77 — Note de Réconciliation KPIs (S1–S4 Linda × Interventions SIS 2020–2024 × Direction SDIS 77)

> **Synchronisation du 10/12/2026 — convention analytique prioritaire.** Le perimetre BDIFF principal du projet est **2019–2025** (221 incendies, 64 communes, 52,9133 ha parcourus, 45,7175 ha forestiers). La serie **2021–2025** (147 feux, 46 communes) reste uniquement un **sous-ensemble historique comparatif** quand elle apparait ci-dessous. Les interventions SIS couvrent **2020–2024** (551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation). La comparaison SIS/BDIFF s'effectue sur **2020–2024** (154 BDIFF). L'appariement incendies/meteo reste limite a **2024–2025** (30/56 jours, 53,57 %, 240 jours meteo). Les chiffres 2026 ne sont pas des observations BDIFF ou SIS. Les decisions, essais terrain, gains de temps et ROI operationnels ne sont pas validates par cette synchronisation.


**Objet :** Garantir une cohérence totale entre les livrables académiques `kpi/01` à `kpi/08` (synchronises pour 2019–2025) et l'intégration des données réelles d'interventions DGSCGC SIS (`2020–2024`) sur la Seine-et-Marne (`77`).
**Date :** 10 décembre 2026

## 1. Cohérence mathématique vérifiée sur la même couche Gold (`fact_incendies.csv`)
| Plage temporelle | Statut SIS | Feux BDIFF (type F) | Communes BDIFF | Surface totale / forêt | Feux végétations SIS | Usage dans le projet |
|---|---|---:|---:|---:|---:|---|
| **2020–2024** | **AVEC SIS** | **154** | **47** | `45,29 / 38,10 ha` | **2 518** (`×16,35`) | Socle principal consolidé (charge réelle SDIS 77, SUAP `84,01 %`, corrélation `r = 0,9231`) |
| **2021–2025** | Partiel (2025 sans SIS) | **147** | **46** | `24,92 / 18,78 ha` | *2025 non publié* | Ancienne serie principale S3 (comparaison historique) (`kpi/calculs/resultats_s3.json`, `P02 = 100 %`, `P03 = 53,57 %`) |
| **2020–2025** | Partiel (2025 sans SIS) | **209** | **64** | `49,04 / 41,84 ha` | *2025 non publié* | Série continue BDIFF depuis 2020 (`12h–20h = 90,81 %` ha, `34` feux avril) |
| **2025–2026** | **SANS SIS** | `55` (2025) / *2026 hors BDIFF* | `25` (2025) | `3,74 ha` (2025) + `1 960 ha` (juil. 2026) | *Non publié (délai 12–19 mois)* | Analyse complémentaire climatique (`22 → 89 j` Jaune/Orange) & rupture juillet 2026 |

## 2. Articulation des KPIs (Socle Qualité `P01–P04` + Pilotage Opérationnel `K03/K06/K07/K09/SIS`)
- **KPIs Qualité & Outil (`kpi/02_fiches_indicateurs.md` — Linda)** : `P01` (fiches contrôlées, *non mesuré*), `P02` (`100 %` double métrique), `P03` (`53,57 %` couverture météo `2024–2025`), `P04` (temps dashboard, *reporté avant pilote*), garde-fou `G01`.
- **KPIs Opérationnels SDIS 77 (Slides & Streamlit)** :
  - **`SIS-01`** (`2 518` feux végétations vs `154` BDIFF = `×16,35`) → justifie la détection hors-forêt (`OroraTech` + `Pacte Brie`).
  - **`SIS-02`** (`84,01 %` SUAP, `77 645` carences) → justifie la désaturation SUAP (`Hub Santé NexSIS–SAMU`, `-50 %` carences) et le ciblage `12h–20h`.
  - **`K03, K06, K07, K09`** → pilotent la sévérité, la couverture mars–octobre (`> 80 %`), la charge (`-80 %` heures-GIFF) et l'attaque initiale (`≥ 95 % < 1 ha`, contre-audit satellite).

## 3. Articulation des deux ROI (zéro contradiction)
1. **ROI Outil Interne (`O1`, `kpi/06_roi_previsionnel.md`)** : fiabilisation des `46` fiches communales — coût incrémental simulé `2 100 € / 3 ans`, ROI central hypothétique `+72,5 %`, **sans monétiser de feux évités** (`D-S4-08`).
2. **ROI Opérationnel CASDIS (`Option C`, Slides & Streamlit)** : comparaison budgétaire des dispositifs de garde (`150–250 k€/saison` vs `0,80–1,07 M€` en garde 24h uniforme, économie `550–820 k€`, ordre de grandeur `×10 à ×20` face au coût plurimillionnaire d'un mégafeu type juillet 2026).


## Perimetre BDIFF principal et calculs SIS synchronises

- **BDIFF 2019–2025 : 221 incendies, 64 communes, 52,9133 ha au total, 45,7175 ha forestiers** (calcul S3 principal).
- **SIS 2020–2024 : 551 641 interventions, 26 084 incendies toutes categories, 2 518 feux de vegetation**.
- **SIS/BDIFF 2020–2024 : 154 incendies BDIFF** ; ratio descriptif, non taux de couverture.
- **Meteo 2024–2025 : P03 = 30/56 = 53,57 %** ; observation partielle, aucun seuil operationnel calibre.
- **2026** : aucune observation SIS ou BDIFF dans ces tables ; les chiffres de contexte cites plus haut doivent etre traces et verifies independamment.
- Les **8 fiches K-SIS-01 a K-SIS-08** et leurs formules figurent dans `02_fiches_indicateurs.md`.
- Les propositions de dispositifs et leurs ROI operationnels cites plus haut ne sont **pas valides par la production de ces KPI**.
