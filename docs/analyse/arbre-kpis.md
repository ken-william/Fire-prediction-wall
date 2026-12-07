# Arbre de KPIs décisionnels — SDIS 77

**Auteure :** Linda MAKAMTA  
**Projet :** Prévention des feux de forêt — Seine-et-Marne (77)  
**Objectif :** Allouer les ressources et proposer un seuil de vigilance pour l'été 2027.  
**Référence :** `docs/analyse/kpis.md` (catalogue K01 à K15)

## 1. Hiérarchie de décision

L'arbre comporte **un KPI de décision territorial** (K03), **quatre KPIs de pilotage** (K01, K02, K06, K07) et des indicateurs opérationnels et complémentaires (K05, K08, K11, K12, K13, K14, K15). Deux branches couvrent les **deux arbitrages** du SDIS. Les indicateurs de seuil ne sont pas des composantes mathématiques de la surface brûlée normalisée.

## 2. Diagramme Mermaid (visible dans GitHub)

```mermaid
flowchart TD
  A["Objectif : préparer la prévention 2027"]
  A --> T["Décision 1 : où concentrer les moyens ?"]
  A --> S["Décision 2 : quand renforcer ?"]
  T --> D["K03 — Surface brûlée / 1 000 ha boisés (décision)"]
  D --> P1["K01 — Nombre de feux (pilotage)"]
  D --> P2["K02 — Surface brûlée totale (pilotage)"]
  D --> DEN["Surface boisée du territoire (dénominateur)"]
  P2 --> MOY["K14 — Surface moyenne par feu"]
  T --> CONC["K11 — Concentration Top 5 communes"]
  T --> ROB["K12 / K13 — Médiane et stabilité du classement"]
  S --> P3["K06 — Sensibilité du seuil (pilotage)"]
  S --> P4["K07 — Jours de mobilisation (pilotage)"]
  P3 --> VP["Jours avec feu ET alerte (VP)"]
  P3 --> FN["Jours avec feu sans alerte (FN)"]
  P4 --> ALERT["Jours avec niveau météo supérieur ou égal au seuil"]
  S --> FP["K08 — Part des alertes sans feu"]
  S --> MISS["K15 — Part des jours avec feu sous le seuil"]
```

**Indicateurs de contexte (à représenter en pointillés dans la présentation finale) :** météo/saisons, surface forestière, couverture des déclarations et disponibilité des ressources. Ils sont distingués des indicateurs de performance directement actionnables.

## 3. Formules, unités et conditions

| ID | Formule | Unité | Condition de validité |
|---|---|---|---|
| K01 | `COUNT DISTINCT(id_incendie)` | événements | identifiant fiable, périmètre BDIFF fixé |
| K02 | `SUM(surface_brulee_ha)` | ha | unités et absences vérifiées |
| K03 | `1000 × K02 / surface_boisee_ha` | ha / 1 000 ha boisés | superficie non nulle, même commune/période |
| K06 | `100 × VP / (VP + FN)` | % | uniquement jours avec feu et météo observable |
| K07 | `COUNT DISTINCT(date_validite SI niveau_danger >= seuil)` | jours/saison | département et échéance météo fixés |
| K08 | `100 × FP / (VP + FP)` | % | jours avec alerte observables |
| K11 | `100 × surface_brulee_top5 / surface_brulee_totale` | % | rang sur même zone/période, total > 0 |
| K12 | `MEDIANE(K03 annuel)` | ha / 1 000 ha boisés | 5 années calculables et même dénominateur |
| K13 | `100 × |Top10_A ∩ Top10_B| / |Top10_A ∪ Top10_B|` | % | classements et règles d'égalité définis |
| K14 | `surface_brulee_connue / nombre_feux_surface_connue` | ha/feu | même population au numérateur/dénominateur |
| K15 | `100 × FN / (VP + FN)` | % | même périmètre que K06 |

**Relation exacte (si données complètes et cohérentes) :**

`K03 = (nombre_feux_avec_surface × surface_moyenne_par_feu / surface_boisee_ha) × 1000`

**Partition des journées :**

`jours_observables = VP + FP + FN + VN` (une observation par département/jour/échéance).  
`jours_avec_feu = VP + FN`.  
`K06 + K15 = 100 %` lorsque les deux sont calculés sur les mêmes jours observables.

## 4. Options et branches influencées

- **Option A — seuil orange :** agit sur les KPIs de seuil K06, K07, K08 et K15. Généralement moins de jours mobilisés qu'un seuil jaune sur une même série météo.
- **Option B — seuil jaune :** agit sur les mêmes KPIs. En principe plus de jours mobilisés et une sensibilité au moins aussi grande, sur la même série.
- **Option C — dispositif gradué territorial :** combine lecture territoriale K03 avec seuils, mais **ne peut pas être validée à maille communale** par la seule météo départementale.

Le calcul historique permet de comparer les règles ; il ne mesure **pas** causalement le nombre de feux évités grâce au renforcement.

## 5. Correspondance avec les questions analytiques

- QA1 → K01, K02, K03 ; QA2 → K01, K02, K10 ; QA3 → K05, K06, K08.
- QA4 → K06, K07, K08 ; QA5 → K03, K04 ; QA6 → K01, K05, K10.
- QA7 → K01, K02, K09, K14 ; QA8 → K06, K15 ; QA9 → K11 ; QA10 → K03, K06, K12, K13.

## 6. Sources de données et usage

| Source exacte | Producteur | Accès | Rôle dans l'arbre |
|---|---|---|---|
| Base de Données sur les Incendies de Forêts en France (BDIFF) | Ministère chargé de l'Agriculture | https://bdiff.agriculture.gouv.fr/incendies | K01, K02, K03, K05, K09, K10, K11, K12, K14 |
| Archives de la Météo des forêts | Météo-France | https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets | K06, K07, K08, K15 |
| BD Forêt V2 | IGN | https://www.data.gouv.fr/datasets/bd-foret-r | dénominateur forestier de K03/K12 |
| Code officiel géographique | INSEE | https://www.insee.fr/fr/information/2560452 | codes communes, rattachements et comparaisons |

**Contrôles préalables :** vérifier les colonnes exactes après ouverture, la période des jeux, les dates de validité des prévisions, l'unicité des observations, les surfaces calculées à maille homogène, les codes INSEE et le taux de jointure. Aucun chiffre n'est encore calculé.

## 7. Préparation du dashboard Power BI

**Page 1 — Territoires :** carte K03, K01/K02, Top 5 K11, filtres années et communes.  
**Page 2 — Seuils :** K06/K07/K08/K15, VP/FP/FN/VN et scénario jaune/orange.  
**Page 3 — Comparaisons et robustesse :** K04/K10, K12 et K13, comparaison Île-de-France/France et analyse de sensibilité.

**Statut :** diagramme et formules documentés ; validation et calculs à réaliser avec les données réelles.
