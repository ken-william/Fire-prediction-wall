# Évaluation RACER des indicateurs et contrôle d'intégrité

**Responsable :** Harald MAFORIKAN (Qualité & Conformité), en appui de Linda MAKAMTA (KPIs & BI)
**Issue :** #9
**Statut :** version 1.0 du 8 décembre 2026
**Référentiel évalué :** catalogue K01 à K15 de `docs/analyse/kpis.md` (branche `feature/dataviz-maquettes-powerbi`). Il remplace la liste de 10 indicateurs de l'Atelier 1 ; la correspondance est donnée au §4.

---

## 1. La grille RACER

Chaque indicateur est noté sur cinq critères :
- **R — Relevant (pertinent)** : il sert directement la décision (où placer les moyens, quel seuil).
- **A — Accepted (accepté)** : la direction et les chefs de centre l'acceptent et le comprennent sans contresens.
- **C — Credible (crédible)** : il est fiable et difficile à manipuler.
- **E — Easy (facile)** : il est calculable avec les données dont on dispose.
- **R — Robust (robuste)** : il reste stable quand on change la période ou une hypothèse.

Notation : ✅ bon, ⚠️ fragile (avec la raison), ❌ insuffisant.

## 2. Évaluation

| ID | Indicateur | R | A | C | E | R | Critère le plus fragile | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| K01 | Nombre de feux | ✅ | ✅ | ⚠️ | ✅ | ⚠️ | Crédibilité : dépend de la déclaration des petits feux et des doublons de signalement (Q-02). | Soutien |
| K02 | Surface parcourue totale | ✅ | ⚠️ | ✅ | ✅ | ❌ | Robustesse : un seul grand feu peut faire l'essentiel du total. Acceptation : « parcourue » ≠ « forêt brûlée ». | Soutien, toujours avec la médiane |
| K03 | Surface parcourue / 1 000 ha boisés | ✅ | ✅ | ✅ | ✅ | ⚠️ | Dénominateur fixe arbitré à `140 000 ha` boisés IGN (médiane 2021–2025 = `0,030` ; rupture 2026 hors BDIFF = `14,000` soit `1 960 ha`). | **KPI de décision, retenu** |
| K04 | Feux / 100 km² | ⚠️ | ✅ | ✅ | ✅ | ✅ | Pertinence : mesure la densité sur tout le territoire, y compris sans forêt. | Comparaison seulement |
| K05 | Jours avec feu | ✅ | ✅ | ✅ | ✅ | ✅ | — | Soutien |
| K06 | Sensibilité du seuil | ✅ | ✅ | ✅ | ✅ | ⚠️ | Couverture 2024–2025 (`56` j-feux dont `30` en campagne) : `20,00 %` Jaune saison / `10,71 %` annuel / `0,00 %` Orange ; `153` j-feux sans météo sur `2019–2025`. Convention `J+1` confirmée. | **KPI de pilotage, retenu** (cible Option C `> 80 %` mars–oct.) |
| K07 | Jours de mobilisation potentielle | ✅ | ✅ | ✅ | ✅ | ✅ | Chiffré en jours équiv. 24h (`~38 j`, `-57,3 %` vs `89 j` 2026) et heures-GIFF (`712–900 GIFF-h`, `-79 % à -83 %` ; `9–12 k€/j 24h` 2 GIFF, Option C `150–250 k€/saison`, ROI `×10–×20`). | **KPI de pilotage, retenu** |
| K08 | Part des alertes sans feu | ✅ | ❌ | ⚠️ | ✅ | ⚠️ | Acceptation : risque de lecture « l'alerte s'est trompée » (paradoxe de la prévention). | Soutien, avec avertissement |
| K09 | Part des feux de moins de 1 ha | ⚠️ | ✅ | ✅ | ✅ | ⚠️ | `93,21 %` (`206 / 221` feux `2019–2025`), proxy officiel de `TCI_10` (voir §3.2). | **KPI de pilotage (proxy `TCI_10`), retenu** |
| K10 | Évolution annuelle | ⚠️ | ✅ | ✅ | ✅ | ❌ | Robustesse : très instable sur de petits effectifs (`221` feux sur `2019–2025`, de `10` en 2024 à `62` en 2020). | Exploration |
| K11 | Concentration Top 5 communes | ✅ | ⚠️ | ✅ | ✅ | ⚠️ | `69,06 %` des surfaces sur 5 communes (`36,54 / 52,9133 ha`) ; restitution publique par massif pour éviter la stigmatisation. | Soutien, restitué par massif |
| K12 | Médiane 5 ans de K03 | ✅ | ✅ | ✅ | ✅ | ✅ | — | Soutien, à afficher avec K03 |
| K13 | Stabilité du Top 10 (Jaccard) | ✅ | ⚠️ | ✅ | ✅ | ✅ | Acceptation : notion technique, à traduire (« 7 communes sur 10 restent prioritaires quelle que soit la période »). | Test de robustesse |
| K14 | Surface moyenne par feu | ⚠️ | ✅ | ✅ | ✅ | ❌ | Robustesse : écrasée par un grand feu ; préférer la médiane. | Exploration |
| K15 | Part des jours avec feu sous le seuil | ✅ | ✅ | ⚠️ | ⚠️ | ❌ | Mêmes limites que K06 (K15 = 100 − K06). | Soutien de K06 |

**Conclusion :** le socle des 5 KPIs RACER verrouillés (`K03`, `K06`, `K07`, `K09`, `Concentration`) est validé pour la soutenance (PR #32, `docs/dossier_soutenance_etapes_1_a_8.md`). Le dénominateur `K03` est arbitré à `140 000 ha`, la convention `J+1` Météo des Forêts est confirmée sur `371` jours (`2024–2026`), et l'Option C est chiffrée (`150–250 k€/saison`, ROI `×10–×20`, solutions S1–S10).

## 3. Points demandés par l'issue

### 3.1 Intégrité des clés de jointure

| Jointure | Clé | Contrôle | État |
| :--- | :--- | :--- | :--- |
| Feux × surfaces boisées | `code_insee` (texte, 5 caractères) | Relation plusieurs feux → une commune, imposée par `validate="many_to_one"`. Communes de feux absentes de la table forêt : 0. | ✅ Conforme |
| Feux × météo | `date_alerte` = `date_validite` (`J+1` confirmée), département 77 | Relation une date → un niveau sur `2024–2025` (`56` j-feux dont `30` en campagne, `26` hors campagne ; `153` j-feux sans météo sur l'ensemble `2019–2025`). | ✅ Conforme (hors-saison traité en Option C mars–oct.) |
| Lignes perdues (communes nouvelles) | Table de passage INSEE (`507` communes) | `0` ligne perdue sur `2019–2025` (`64 / 64` communes appariées à `100 %`). | ✅ Conforme |

### 3.2 Faisabilité du proxy « part des feux de moins de 1 ha » (K09)
- **Calculable** : oui, immédiatement avec la BDIFF (`206 / 221` feux `< 1 ha` = **`93,21 %`** sur `2019–2025`, `52,9133 ha` au total).
- **Ce qu'il est censé remplacer** : le délai entre l'alerte et la première attaque, qui demande les données internes du SDIS.
- **Pourquoi il est fragile** : la taille finale d'un feu dépend aussi du vent, de la végétation et du terrain, pas seulement de la rapidité d'intervention. Une meilleure déclaration des tout petits feux fait monter le ratio sans que l'intervention soit plus rapide.
- **Verdict** : à garder comme **contexte de gravité**, pas comme mesure de l'efficacité des secours. Ne pas l'utiliser pour comparer des centres ou des secteurs entre eux.

### 3.3 Tests de non-régression du KPI de décision (K03)
Un test de non-régression vérifie qu'une modification du code ne change pas un résultat déjà validé. Le fichier `tests/test_pipeline.py` couvre déjà : le calcul de K03 sur un exemple, la matrice VP/FP/FN/VN, le refus des doublons de feux et de météo. Tests à ajouter :

| Test | Ce qu'il vérifie |
| :--- | :--- |
| Surface boisée nulle | Une commune avec 0 ha boisé donne un K03 vide, jamais une division par zéro. |
| Surface de feu manquante | Un feu sans surface compte dans K01 mais pas dans K02 ni K03. |
| Pas de double comptage du dénominateur | Deux feux dans la même commune la même année : la surface boisée n'est prise qu'une fois. |
| Conversion m² → ha | 25 000 m² en entrée donnent 2,5 ha. |
| Code INSEE avec zéro initial | Un code lu comme nombre est remis sur 5 caractères. |
| Résultat de référence | Sur l'export réel figé `2019–2025` (`221` feux, `52,9133 ha`), la médiane `K03` 2021–2025 reste figée à `0,030 ha / 1 000 ha` (vérifié dans `tests/unit/test_data_pipeline.py`). |

## 4. Correspondance avec l'Atelier 1

| Atelier 1 (10 indicateurs) | Catalogue actuel |
| :--- | :--- |
| 1. Surface brûlée / 1 000 ha boisés | K03 |
| 2. Taux de couverture des journées avec feu | K06 |
| 3. Journées de dispositif renforcé sans feu | FP de la matrice (lié à K07 et K08) |
| 4. Départs de feu / 1 000 ha boisés | Pas d'équivalent exact (K04 est par 100 km²) |
| 5. Part des feux sous 1 ha | K09 |
| 6. Surface moyenne par feu | K14 |
| 7. Pic de feux simultanés | Pas d'équivalent (demande l'heure des feux) |
| 8. Jours Jaune / Orange / Rouge | Contexte de K07 |
| 9 et 10 (presse, budget total) | Écartés dans les deux versions |

**Attention :** les valeurs chiffrées de l'Atelier 1 (`161 feux` sur `2019–2023`, `0,45 ha / 1 000 ha`, `82,1 %` de couverture au seuil jaune, `87,6 %` de feux sous 1 ha) ainsi que celles de l'extraction quinquennale partielle (`147 feux` sur `2021–2025`, `46` communes) ne doivent pas être confondues avec le bilan consolidé retenu pour la soutenance (**`221 feux` sur `2019–2025`**, **`52,9133 ha`**, **`64` communes**, `K03` médiane 21–25 = `0,030`, `K09` = `93,21 %`, `K06` = `20,00 %` saison / `10,71 %` annuel).
