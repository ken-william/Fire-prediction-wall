# Fiches KPI — SDIS 77 (données observées et limites)

**Version :** 2.0 — 8 décembre 2026  
**Responsabilité :** Linda MAKAMTA  
**Problématique SMART :** identifier les communes/secteurs méritant une attention prioritaire pour la prévention et la surveillance des feux de forêt, avant la saison 2027.

Les identifiants **K01 à K15** restent ceux du catalogue `kpis.md`. Trois fiches détaillées (K03, K06, K07) sont maintenues, avec les résultats disponibles ; K01 et K02 sont désormais des indicateurs de diagnostic **centraux**.

## 1. Synthèse validée techniquement

| Point | Résultat observé | Précaution |
|---|---:|---|
| K01 — événements BDIFF 2021–2025, 77 | 147 | Filtre type de feu `F` dans l'export source |
| K02 — surface **parcourue** totale | 24,924 ha | Ne pas nommer « surface forestière brûlée » |
| Communes avec couverture forestière calculée | 507 | Surface forestière totale estimée 151 045,65 ha |
| K03 calculable techniquement | Aucun résultat manquant dans le rapport qualité | Numérateur et classes IGN à valider pour le sens métier |
| Jours météo J+1 2024–2025 | 240 | Échantillon saisonnier, pas cinq années entières |
| Jours avec feu sans météo correspondante | 92 | Hors dénominateur de K06 |
| Tests ETL | 4/4 réussis | Tests techniques distincts de validation métier |

**Bilan annuel K01/K02 (surface parcourue)**

| Année | Feux | Ha parcourus |
|---|---:|---:|
| 2021 | 29 | 5,714 |
| 2022 | 35 | 10,984 |
| 2023 | 18 | 4,230 |
| 2024 | 10 | 0,252 |
| 2025 | 55 | 3,744 |
| **Total** | **147** | **24,924** |

## 2. Fiche K03 — Surface rapportée à 1 000 ha boisés

| Champ | Définition |
|---|---|
| Finalité | Comparer les territoires de taille forestière différente et identifier ceux à examiner |
| Décision éclairée | Priorité d'investigation / de prévention, **pas** affectation automatique de moyens |
| Formule | `1000 × SUM(surface_ha sur période) / surface_boisee_ha_commune` |
| Grain | Commune × année ou commune × période fixée |
| Numérateur dans le Gold actuel | `surface_brulee_ha` issu de **`Surface parcourue (m2)`**, convertie en ha |
| Dénominateur | Surface des géométries `FORMATION_VEGETALE` intersectées avec les contours des communes ; calcul Lambert-93 |
| Données sources | BDIFF, IGN BD Forêt V2, communes GeoJSON généralisées 50 m |
| Statut | **Calculé techniquement, non validé comme ratio de forêt brûlée** |

**Exemples du calcul actuel (commune × année, classement exploratoire)** : code 77066 en 2022 : 4,0200 ha parcourus / 368,408169 ha de surface forestière estimée × 1000 = **10,911810** ; code 77159 en 2022 : **5,744676**. Ces valeurs ne prouvent pas qu'il s'agisse des zones ayant la plus forte **surface forestière brûlée**.

**Contrôles obligatoires avant validation :**

1. Lire le dictionnaire BDIFF et analyser les différences entre `Surface parcourue (m2)` et `Surface forêt (m2)` : couverture, surfaces non forestières, cas incomplets.
2. Recalculer une variable explicite `surface_foret_parcourue_ha` à partir de la colonne forestière, lorsque sa définition le permet. Conserver parallèlement `surface_totale_parcourue_ha`.
3. Auditer la nomenclature IGN (`CODE_TFV`, `TFV`, `TFV_G11`) avant d'assimiler toutes les géométries `FORMATION_VEGETALE` à des surfaces boisées strictes.
4. Consigner année de référence de BD Forêt, année des contours, incertitude des limites communales à 50 m, codes INSEE et dénominateurs très faibles.
5. Comparer les classements selon les périodes et numérateurs ; afficher K01 et surface absolue avec K03 afin d'éviter les ratios trompeurs.

**Visualisation proposée :** carte communale + Top 10 + nombre de feux et dénominateur forestier affichés ; filtres année/commune et avertissement sur la méthode.

## 3. Fiche K06 — Couverture des journées avec feu par seuil météo

| Champ | Définition |
|---|---|
| Finalité | Comprendre, rétrospectivement, combien de jours avec incendie ont coïncidé avec un danger météorologique au moins égal au seuil |
| Formule | `100 × VP / (VP + FN)` |
| Grain | Département 77 × date de validité J+1 |
| Sources | BDIFF + archives de la Météo des forêts |
| Période effective | 240 jours saisonniers en 2024–2025, sans prétendre couvrir toutes les dates |
| Statut | Calculé, **exploratoire**, sur jours appariables uniquement |

| Seuil | VP | FN | K06 |
|---|---:|---:|---:|
| Jaune ou plus | 6 | 24 | **20 %** |
| Orange ou plus | 0 | 30 | **0 %** |

**Interprétation :** parmi les 30 journées avec incendie couvertes par les 240 dates météo disponibles, six correspondent au niveau jaune ou supérieur et aucune au niveau orange ou supérieur. **92 autres journées distinctes avec feu dans l'historique ne disposent pas de météo correspondante**. La sensibilité descriptive ne mesure pas la capacité d'une prévision météo à prévoir la survenue d'un feu ; elle ne permet pas de choisir seule un seuil de mobilisation.

**Contrôles et robustesse :** valider la convention `date` d'émission UTC → J+1 (date de validité), considérer les saisons et événements non couverts, vérifier le code département `77`, exclure tout doublon département/date, comparer plusieurs saisons et seuils identiques.

**Visualisation :** matrice VP/FP/FN/VN, comparaison seuils, jours couverts et non couverts avec note méthodologique.

## 4. Fiche K07 — Jours de vigilance théoriques

| Champ | Définition |
|---|---|
| Finalité | Comparer le volume de jours pendant lesquels un niveau météo est supérieur ou égal à un seuil |
| Formule | `COUNT DISTINCT(date_validite si niveau_danger >= seuil)` |
| Grain | Département × date valide, même périmètre que K06 |
| Source | Météo des forêts, prévision J+1 |
| Statut | Calculé, **ne mesure pas de mobilisation réelle** |

| Seuil | Jours météo observables | K07 |
|---|---:|---:|
| Jaune ou plus | 240 | **22 jours** |
| Orange ou plus | 240 | **1 jour** |

Ces jours représentent seulement des **conditions de vigilance potentielles**, pas des journées réelles de patrouille. Les jours « d'alerte sans feu » sont respectivement **16** et **1**, sans que cela prouve un défaut de prévision.

**Avant une recommandation de moyens :** collecter auprès du SDIS, si disponible, des données de personnel, d'engagement, de contraintes de disponibilité, d'exposition des enjeux et de coûts. Une projection budgétaire ou un ROI chiffré sans ces sources n'est pas défendable.

**Visualisation :** histogramme comparatif jaune/orange + information sur les dates observables et les journées avec feu.

## 5. Fiches abrégées des KPI complémentaires

- **K01 — Nombre d'incendies :** événements distincts par commune/année, à comparer avec les superficies et les périodes.
- **K02 — Surface parcourue :** somme des surfaces totales parcourues ; conserver séparément la surface forestière quand elle sera préparée.
- **K04 — Feux / 100 km² :** nécessite superficie administrative homogène par commune ; non calculé.
- **K05 — Journées avec feu :** dates distinctes de première alerte par périmètre défini ; calculable.
- **K08 — Part des alertes sans feu :** 100 × FP/(VP+FP), à ne pas appeler « taux d'erreur ».
- **K09 — Petits feux (< 1 ha) :** part des événements de surface connue sous 1 ha.
- **K10 — Évolution annuelle :** pourcentage si l'année de base est non nulle, ou afficher variations absolues.
- **K11 — Concentration Top 5 :** nécessite mêmes surfaces et même période au numérateur et dénominateur ; à calculer.
- **K12 — Médiane K03 :** recalculer après validation des superficies forestières touchées.
- **K13 — Stabilité Top 10 :** comparer classement selon périodes ou définition de surface.
- **K14 — Surface moyenne par feu :** ne compter que les feux avec surface connue dans les deux composantes.
- **K15 — Jours avec feu sous le seuil :** complément de K06 pour le même échantillon météo.

## 6. Données complémentaires et étapes suivantes

**Étude ouverte à documenter :** doctrine de prévention/DFCI, risques et contraintes du territoire (DDRM, préfecture), enjeux humains et bâtiments (INSEE, IGN BD TOPO), éventuellement moyens et interventions internes au SDIS 77 si accessibles. Indiquer URLs, licences, granularité, millésime et limites. Ne pas faire de rapprochement non vérifié avec les événements 2026.

**EDA ciblée :** recalcul forestier de K03, fréquence et gravité par commune, saisonnalité, robustesse des principaux rangs, comparaison de scénarios de seuils uniquement sur des fenêtres valides. Une carte de communes ne localise pas l'emprise exacte des feux.

**Restitution :** Streamlit + Plotly (diagnostic, priorisation territoriale, météo, qualité et recommandations), et non obligation de Power BI. **ROI :** plus tard, après collecte d'informations sur les coûts et les effets mesurables.

**Statut global :** première validation technique accomplie ; validation métier, enrichissement et recommandations opérationnelles encore à conduire.
