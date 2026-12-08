# Catalogue de KPI recadré — SDIS 77

**Version :** 2.0 — 8 décembre 2026  
**Responsabilité analytique :** Linda MAKAMTA  
**Périmètre :** Seine-et-Marne (77)  
**Références :** `cadrage-smart-etude-ouverte.md`, `questions-analytiques.md`, `arbre-kpis.md`, `fiches-kpis.md`

## 1. Décision métier et problématique SMART

**Problématique :** Comment aider le SDIS 77 à identifier, avant la saison 2027, les communes et secteurs forestiers nécessitant un examen prioritaire pour les actions de prévention et de surveillance, à partir de l'historique des incendies 2021–2025, de l'exposition forestière et des données météorologiques disponibles ?

**Livrable mesurable :** diagnostic comparatif traçable des communes, avec couverture et limites de chaque KPI, classement exploratoire fondé sur plusieurs dimensions et dashboard de restitution. **Une priorité analytique ne vaut pas ordre opérationnel.** Aucun nombre de patrouilles, coût réel, temps de réponse ni impact causal ne peut être déduit des seuls jeux ouverts.

La météo est une **analyse complémentaire**, pas un indice de risque local par commune : l'indicateur Météo des forêts est à l'échelle départementale et exprime un danger météorologique, non une probabilité certaine de feu.

## 2. État de la donnée — résultats effectivement observés

| Source / contrôle | État constaté au 08/12/2026 | Réserve |
|---|---:|---|
| BDIFF, export filtré 77, 2021–2025 | 147 événements, 0 identifiant dupliqué, 0 date ou code INSEE invalide, 0 surface manquante | Export de **type de feu F**, pas inventaire exhaustif de tous les feux de végétation |
| Surfaces BDIFF **parcourues** (somme) | 24,924 ha | Ce total n'est **pas** encore la seule surface forestière brûlée |
| BD Forêt V2 IGN + contours communaux généralisés | 507 communes ; 151 045,65 ha de surface forestière estimée | Millésimes différents ; contours communaux 50 m ; nomenclature `FORMATION_VEGETALE` à auditer |
| Jointure feux / communes forestières | 0 commune incendiée sans surface boisée, 0 K03 techniquement indisponible | La validation technique ne suffit pas à valider l'interprétation métier de K03 |
| Météo des forêts J+1, 2024–2025 | 240 dates départementales, 0 date ou niveau invalide | Couverture saisonnière partielle ; 92 jours distincts avec feu sans météo correspondante sur l'historique complet |
| Tests techniques du pipeline | 4 tests automatiques réussis, 6 tables Gold générées localement | Les tests ne valident pas à eux seuls les hypothèses métier |

**Évolution annuelle — BDIFF** : 2021 : 29 événements / 5,714 ha parcourus ; 2022 : 35 / 10,984 ; 2023 : 18 / 4,230 ; 2024 : 10 / 0,252 ; 2025 : 55 / 3,744. Ces valeurs sont issues du fichier harmonisé `incendies.csv` basé sur `Surface parcourue (m2)`.

## 3. Catalogue K01 à K15 — identifiants conservés

| ID | Intitulé / calcul | Statut | Place dans la décision |
|---|---|---|---|
| **K01** | `COUNT DISTINCT(id_incendie)` sur le périmètre et la période | **Calculé** | **Principal** : occurrence des feux enregistrés |
| **K02** | `SUM(surface_parcourue_ha)` ; **renommer** si l'on utilise la surface totale parcourue ; définir séparément la composante `Surface forêt (m2)` | **Calculé pour la surface parcourue**, composante forêt à retraiter | **Principal** : ampleur observée |
| **K03** | `1000 × surface_ha / surface_boisee_ha` à même commune et même période | **Calculé techniquement ; interprétation à corriger** | **Principal sous condition** : exposition relative ; ne pas appeler « forêt brûlée » tant que le numérateur vient de `Surface parcourue` |
| K04 | `100 × nb_feux / surface_territoire_km2` | À enrichir (surface totale communale) | Exploratoire : comparaison normalisée |
| **K05** | Nombre de dates distinctes avec au moins un feu | Calculable | Soutien : saisonnalité |
| **K06** | `100 × VP / (VP+FN)` sur dates météo observables | **Calculé, exploratoire** | Complément météo : couverture historique des jours de feu |
| **K07** | Nombre de jours météo où `niveau >= seuil` | **Calculé, exploratoire** | Complément : jours de vigilance théoriques, **pas** mobilisation effective |
| K08 | `100 × FP / (VP+FP)` si au moins une alerte | Calculable | Contexte des scénarios ; pas un taux d'erreur de Météo-France |
| K09 | `100 × nombre_feux_surface<1ha / nombre_feux_surface_connue` | Calculable | Distribution de taille des événements |
| K10 | `100 × (N - N-1)/(N-1)` si base non nulle | Calculable | Tendance à contextualiser |
| **K11** | `100 × surface_top5 / surface_totale` sur même période | À calculer | Soutien : concentration territoriale |
| K12 | Médiane des K03 annuels calculables sur période identique | À calculer après correction de K03 | Robustesse des classements |
| K13 | Indice de Jaccard entre deux Top 10 homogènes | À calculer | Stabilité des priorités |
| K14 | `surface_totale_connue / nombre_feux_surface_connue` | Calculable | Distribution/impact moyen |
| K15 | `100 × FN/(VP+FN)` sur jours observables | Calculable | Complément de K06 |

### Hiérarchie proposée

- **Diagnostic territorial prioritaire :** K01, K02 (surface parcourue explicitement nommée), K03 (après correction métier), K11 et une mesure simple de couverture/qualité.
- **Compréhension et robustesse :** K05, K09, K10, K12, K13, K14 ; K04 après ajout de surface communale totale.
- **Analyse météorologique secondaire :** K06, K07, K08, K15, sur 240 jours observables exclusivement.

## 4. Résultats météo observés — ne pas surinterpréter

| Seuil | VP | FP | FN | VN | K06 | K07 |
|---|---:|---:|---:|---:|---:|---:|
| Jaune ou plus | 6 | 16 | 24 | 194 | 20 % | 22 jours |
| Orange ou plus | 0 | 1 | 30 | 209 | 0 % | 1 jour |

Les 240 jours météo couvrent des saisons partielles 2024–2025. Les **30 jours avec feu appariés à une journée météo** sont ceux utilisés dans ces matrices. Les **92 jours distincts avec feu sans météo correspondante** sur 2021–2025 n'entrent pas dans le dénominateur de K06. Une absence de feu constaté un jour d'alerte n'est pas une erreur météorologique ; la présence d'un feu un jour vert ne signifie pas que le danger départemental est « faux ».

## 5. Recadrage exploratoire requis avant validation des KPI

1. **Recalculer la variable incendie forestier :** partir du fichier original `data/raw/bdiff/Incendies.csv`, contrôler les champs `Surface forêt (m2)` et `Surface parcourue (m2)`, leurs définitions, valeurs nulles et éventuelles incohérences ; nommer distinctement les deux mesures.
2. **Contrôler le dénominateur IGN :** audit des catégories `TFV`, `TFV_G11`, période de référence de la couche, contour 50 m, communes et surfaces forestières très faibles ou nulles.
3. **EDA guidée par la décision :** distribution du nombre de feux et des surfaces par commune/année, concentration, saisonnalité, sensibilité du Top 10 et poids d'événements extrêmes ; ne pas considérer automatiquement un ratio élevé comme un risque futur élevé.
4. **Recherche ouverte :** doctrine et retours d'expérience DFCI, DDRM, informations préfectorales, INSEE et éventuellement BD TOPO pour les enjeux exposés (bâtiments, accessibilité) ; vérifier licences et comparabilité.
5. **Comparer des options sans inventer des ressources :** sélection des territoires à investiguer, hypothèses de surveillance et besoins de données internes du SDIS pour valider la faisabilité.

## 6. RACER — grille d'examen des KPI

Le terme RACER a été mentionné dans les notes du professeur ; **son développement exact doit être confirmé dans le support de cours**. En attendant, évaluer explicitement pour chaque KPI : pertinence pour la décision, qualité et traçabilité, comparabilité, reproductibilité, robustesse et coût/effort de collecte. Ne pas attribuer une définition officielle de l'acronyme sans source.

## 7. Restitution Streamlit + Plotly

1. **Diagnostic 2021–2025 :** K01, K02, saisonnalité et distributions par commune.
2. **Priorisation territoriale :** carte communale, K03 corrigé, concentration, tailles d'échantillon et incertitudes.
3. **Danger météo :** K06/K07 et matrice des jours, sur les seules saisons communes observées.
4. **Qualité, sources et recommandations :** données manquantes, limites, scénarios à discuter avec le SDIS.

**Statut :** catalogue recadré ; données techniques traitées ; validation des définitions et enrichissement analytique encore nécessaires. Ne pas revendiquer de ROI avant de disposer de coûts, moyens engagés et effet mesurable.
