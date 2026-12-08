# Arbre de KPI décisionnels — SDIS 77 (recadrage SMART)

**Version :** 2.0 — 8 décembre 2026  
**Décision principale :** quels territoires examiner en priorité pour les actions de prévention et de surveillance avant la saison 2027 ?  
**Référence :** `kpis.md` et `questions-analytiques.md`.

## 1. Arbre actualisé

```mermaid
flowchart TD
  A["Objectif SMART : diagnostic territorial argumenté pour 2027"]
  A --> T["Question centrale : où concentrer l'attention ?"]
  T --> F["K01 : nombre de feux enregistrés"]
  T --> I["K02 : surface parcourue, à distinguer de la seule forêt"]
  T --> R["K03 : surface rapportée à 1 000 ha boisés — validation métier requise"]
  T --> C["K11 : concentration dans les cinq communes principales"]
  F --> S["K05 / K10 : saisonnalité et évolution"]
  I --> G["K09 / K14 : tailles et gravité relative des événements"]
  R --> B["Surface boisée IGN : dénominateur et qualité géospatiale"]
  R --> ST["K12 / K13 : robustesse temporelle et stabilité du classement"]
  A --> M["Analyse secondaire : quand renforcer la vigilance ?"]
  M --> D["K06 : couverture historique des jours avec feu"]
  M --> J["K07 : jours de vigilance théoriques"]
  M --> X["K08 / K15 : jours d'alerte sans feu et jours avec feu sous le seuil"]
  A --> Q["Transverse : qualité, couverture, limites des données et sources externes"]
  Q --> E["Enjeux population/bâtiments, accessibilité, doctrine métier : à rechercher"]
```

**Lecture :** les indicateurs territoriaux éclairent la **priorité d'investigation**. Les niveaux météo sont départementaux : ils ne permettent pas de départager directement deux communes un même jour. Les KPI ne mesurent ni la probabilité individuelle d'un départ de feu ni l'effet causal des patrouilles.

## 2. Formules, périmètres et état

| ID | Formule | Périmètre | État au 08/12/2026 |
|---|---|---|---|
| K01 | `COUNT DISTINCT(id_incendie)` | Commune, année, 2021–2025 | 147 événements au total |
| K02 | `SUM(surface_parcourue_ha)` ; mesure forestière spécifique à recalculer | Commune/année | 24,924 ha **parcourus**, pas forcément boisés |
| K03 | `1000 × surface_ha / surface_boisee_ha` | Commune/année | Calcul technique effectué ; numérateur métier à clarifier |
| K05 | `COUNT DISTINCT(date_alerte)` | Jours avec feu | Calculable |
| K06 | `100 × VP/(VP+FN)` | 240 jours météo observables 2024–2025 | 20 % (jaune), 0 % (orange) |
| K07 | `COUNT DISTINCT(date_validite si niveau>=seuil)` | Même fenêtre météo | 22 (jaune), 1 (orange) |
| K08 | `100 × FP/(VP+FP)` | Même fenêtre météo | Calculable |
| K11 | `100 × surface_top5/surface_totale` | Même période/variable de surface | À calculer |
| K12 | Médiane des K03 annuels admissibles | Dénominateur et années harmonisés | À calculer après correction métier |
| K13 | `100 × |Top10_A ∩ Top10_B| / |Top10_A ∪ Top10_B|` | Deux classements comparables | À calculer |
| K14 | Surface totale renseignée / nombre de feux renseignés | Même sous-population | Calculable |
| K15 | `100 × FN/(VP+FN)` | Même fenêtre que K06 | Calculable |

Les autres indicateurs restent disponibles dans le catalogue : **K04** feux/100 km² nécessite les superficies administratives, **K09** part des feux de moins de 1 ha, **K10** évolution annuelle. Aucun KPI historique ne prouve à lui seul un bénéfice opérationnel futur.

## 3. Questions métier associées

- **Territoires** : QA1, QA2, QA5, QA7, QA9, QA10 — où les feux et dommages se concentrent-ils et le classement est-il stable ?
- **Saison / météo** : QA3, QA4, QA6, QA8 — quels jours sont couverts par des données comparables et quels compromis descriptifs observe-t-on ?
- **Décision** : distinguer priorisation analytique, confrontation à l'expertise métier, puis choix opérationnel du SDIS.

## 4. Mesures de qualité transverses

- Taux de dates, codes, identifiants et surfaces manquants par source ; tests de doublons et de jointure.
- Fenêtre BDIFF **2021–2025**, météo **2024–2025** (240 dates disponibles), et **92 jours distincts avec feu sans météo correspondante** dans l'historique.
- Surface forestière estimée de **151 045,65 ha pour 507 communes**, issue d'IGN et de contours communaux généralisés ; contrôler les classes de végétation retenues et les millésimes.
- Vérifier les résultats sensibles à de très petites surfaces boisées et au choix de la surface au numérateur.

## 5. Implémentation visuelle

**Streamlit + Plotly** remplace les anciennes références à une implémentation obligatoire dans Power BI. Pages attendues : diagnostic, territoire, météo, qualité et recommandations. Une carte ne doit pas laisser supposer que le lieu de départ correspond à l'emprise du feu ; le jeu source renseigne la commune, pas le contour exact de chaque incendie.

**Statut :** arbre recadré ; le classement final des secteurs et les décisions de mobilisation nécessitent les approfondissements métier et la validation des définitions de surface.
