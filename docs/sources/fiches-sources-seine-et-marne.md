> [!NOTE]
> **Alignement final (PR #32 — `integration/coherence-finale-sdis77`) :** Cette branche conserve l'inventaire initial des sources. La version harmonisée et à jour des fiches sources (`docs/sources/fiches-sources-seine-et-marne.md`) ainsi que les données vérifiées (**221 feux BDIFF 2019–2025**, **371 jours MDF 2024–2026**, **140 000 ha IGN**) sont consolidées sur `integration/coherence-finale-sdis77` (PR #32).

# Cadrage Analytique & Fiches Descriptives des Sources — Seine-et-Marne (SDIS 77)

Ce document formalise le cadrage analytique des questions de décision et l'inventaire des sources de données pour la préparation de la saison feux 2027 dans le département de Seine-et-Marne (SDIS 77) et en région Île-de-France.

---

## 1. Questions de Cadrage Stratégique

| IDENTIFIANT | Questionnement modal | Décision rendue possible | Objectif / Règle d'arbitrage |
| :--- | :--- | :--- | :--- |
| **Q1** | Quels territoires de Seine-et-Marne présentent la plus forte fréquence de départs de feu, rapportée à leur exposition forestière ? | Localisation des patrouilles préventives et du guet armé sur les massifs critiques (massif de Fontainebleau, forêts de Crécy, Villefermoy, lisières périurbaines et plaines de la Brie). | Évite de classer les territoires sur des volumes bruts seulement : normalise le nombre de feux par surface boisée réelle (ha). |
| **Q2** | Quelle proportion des journées avec départ de feu serait couverte par chaque seuil de la Météo des forêts ? | Définition du niveau minimal de déclenchement du dispositif renforcé (Jaune, Orange ou Rouge). | Mesure les journées avec événement réel qui échappaient au dispositif (taux de faux négatifs / feux non couverts). |
| **Q3** | Combien de journées de dispositif renforcé chaque seuil entraînerait-il, y compris sans départ de feu ? | Choix d'un seuil compatible avec le budget d'astreinte et la disponibilité des sapeurs-pompiers (SPP et SPV). | Rendre visible le compromis économique entre couverture des risques et mobilisation à vide (taux de faux positifs). |
| **Q4** | Les résultats obtenus en Seine-et-Marne sont-ils stables dans le temps et cohérents avec ceux des autres départements d'Île-de-France et de France ? | Choix entre un seuil local propre à la Seine-et-Marne ou une différenciation territoriale régionale (Essonne, Yvelines, Val-d'Oise, etc.). | Vérifie que la recommandation ne dépend pas d'une année atypique (ex. sécheresses records de 2022 ou été 2026). |

---

## 2. Deux Questions Opérationnelles Validées

Ces questions complètent les quatre questions de cadrage sans préjuger de la disponibilité des données internes du SDIS 77 :

| IDENTIFIANT | Questionnement modal | Décision rendue possible | Données idéales et limites |
| :--- | :--- | :--- | :--- |
| **Q5** | Dans quels secteurs les délais d'arrivée et les capacités de première intervention sont-ils insuffisants au regard des besoins ? | Prépositionner des équipes mobiles, réorganiser la couverture territoriale ou renforcer un Centre d'Incendie et de Secours (CIS). | Horodatages des interventions réelles, géolocalisation des casernes CIS du 77, délais de transit (isochrones), effectifs de garde ; accès aux données internes SDIS 77 à confirmer. |
| **Q6** | Quels effectifs, compétences et engins (CCF / GIFF) seraient nécessaires pour répondre à plusieurs départs de feu simultanés pendant les journées de danger élevé ? | Dimensionner les réserves de garde, les colonnes de renfort départementales et les équipements prioritaires sous contrainte de simultanéité. | Disponibilités opérationnelles des SPV/SPP en Île-de-France, qualifications Feux de Forêts (FDF), parc de Camions Citernes Feux de Forêts (CCF), coûts de garde et scénarios de départs simultanés ; accès interne non vérifié. |

---

## 3. Validation de Pertinence Analytique (Revue Méthodologique)

Les six questions retenues ont chacune un scénario d'arbitrage explicite :
- **Q1 et Q5** éclairent l'**allocation territoriale** (où déployer les moyens humains et matériels en priorité).
- **Q2 et Q3** éclairent le **seuil d'activation et son coût de mobilisation** (arbitrage entre sécurité opérationnelle et contrainte budgétaire).
- **Q4** garantit la **robustesse des comparaisons** territoriales et temporelles (benchmarking Seine-et-Marne vs Île-de-France vs France).
- **Q6** cadre le **dimensionnement capacitaire des moyens** face au risque de saturation opérationnelle en cas de feux concomitants (feux de moissons en plaine + feu de massif à Fontainebleau).

Le cadrage est validé pour la coordination ; l'inventaire des sources de données ci-dessous établit l'opportunité et la faisabilité des analyses.

---

## 4. Fiches Descriptives des Sources de Données (Seine-et-Marne / 77)

### Source 1 : Base de Données sur les Incendies de Forêts en France (BDIFF)
- **Producteur** : Institut National de l'Information Géographique et Forestière (IGN), Ministère de l'Agriculture et de la Souveraineté Alimentaire, Ministère de l'Intérieur.
- **Portails d'accès** :
  - Observatoire des forêts françaises : https://observatoire.foret.gouv.fr/catalogue/base-de-donnees-sur-les-incendies-de-forets-en-france
  - Thématique feux de forêt : https://observatoire.foret.gouv.fr/themes/l-historique-des-feux-de-foret-en-france-metropolitaine
  - Jeu de données data.gouv.fr : https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff
  - Interface d'export utilisée par le pipeline : https://bdiff.agriculture.gouv.fr/incendies
- **Description & Périmètre** : Centralise l'historique national des incendies de forêt depuis 2006. Chaque enregistrement renseigne la commune, le département (code 77 pour la Seine-et-Marne), la date et l'heure de première alerte, la surface brûlée totale (en ha), la surface boisée touchée, le type de formation végétale et la cause d'éclosion présumée.
- **Couverture géographique** : France métropolitaine, filtre direct possible sur le département 77 (Seine-et-Marne) et la région 11 (Île-de-France).
- **Questions alimentées** : Q1, Q2, Q4.

### Source 2 : Archives et API de la Météo des Forêts
- **Producteur** : Météo-France.
- **Portails d'accès** :
  - Jeu de données data.gouv.fr : https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets
  - API officielle Météo des forêts : https://www.data.gouv.fr/dataservices/api-meteo-des-forets
- **Description & Périmètre** : Historique quotidien des niveaux officiels de danger de feu de forêt diffusés chaque jour de juin à septembre depuis 2023. Les niveaux sont codifiés de 1 à 4 : Vert (Faible), Jaune (Modéré), Orange (Élevé), Rouge (Très élevé), calculés pour le département de Seine-et-Marne à partir des conditions atmosphériques et de l'Indice Forêt Météo (IFM).
- **Questions alimentées** : Q2, Q3, Q4.

### Source 3 : Référentiel des Forêts et Taux de Boisement (IGN — Observatoire des Forêts)
- **Producteur** : IGN (Inventaire Forestier National & BD Forêt).
- **Portails d'accès** :
  - Observatoire des forêts françaises (territoires) : https://observatoire.foret.gouv.fr/mon-territoire
- **Description & Périmètre** : La Seine-et-Marne concentre plus de 140 000 ha d'espaces boisés, soit un taux de boisement de 24 % (représentant plus de 50 % de l'ensemble des forêts d'Île-de-France). Ce référentiel fournit la répartition fine par commune et massif forestier (massif de Fontainebleau avec 22 000 ha, forêts de Crécy, Villefermoy, Notre-Dame) et la part des essences (chênaies, pinèdes sur chaos gréseux, landes).
- **Questions alimentées** : Q1 (normalisation de la fréquence d'éclosion par hectare boisé).

### Source 4 : Dossier Expert & Synthèse Nationale des Risques (notre-environnement.gouv.fr)
- **Producteur** : Commissariat Général au Développement Durable (CGDD) / Ministère de la Transition Écologique.
- **Portail d'accès** :
  - Article risques feux de forêts : https://www.notre-environnement.gouv.fr/themes/risques/article/les-feux-de-forets
- **Description & Périmètre** : Référentiel national consolidé précisant la typologie des causes d'incendie (90 % anthropiques, 10 % d'origine naturelle par foudre), la distribution spatiale des éclosions (majorité à moins de 50 m des habitations en interface habitat-forêt WUI), la liste des communes déclarées exposées par les préfets et l'extension du risque d'incendie aux régions tempérées du nord de la France et d'Île-de-France sous l'effet du changement climatique.
- **Questions alimentées** : Q1, Q4, cadrage des causes naturelles vs anthropiques.

### Source 5 : Données d'Intervention & Opérationnelles SDIS 77 (First-Party Data)
- **Producteur** : SDIS 77 (Service Départemental d'Incendie et de Secours de Seine-et-Marne).
- **Portails d'accès** :
  - Base opérationnelle interne (GDO / Systel / Nexsis 18-112)
  - Cartographie départementale des Points d'Eau Incendie (DECI)
- **Description & Périmètre** : Registre d'intervention détaillé : horodatages précis (appel 18/112, départ engin, arrivée sur les lieux, extinction), localisation infra-communale, engins engagés (FPT, Camions Citernes Feux de Forêts CCF, Groupe d'Intervention Feux de Forêts GIFF), effectifs mobilisés et réseau des Points d'Eau Incendie (hydrants, mares, citernes forestières).
- **Questions alimentées** : Q5, Q6 (faisabilité conditionnée à l'ouverture des extraits anonymisés par le SDIS 77).

---

### Source 6 : Données climatologiques de base (stations Météo-France)
- **Gouvernance** : 3rd-Party (Open Data) — Licence Ouverte 2.0 (Etalab). Correspond à la source **S3** des annexes.
- **Producteur** : Météo-France.
- **Portail d'accès** : https://meteo.data.gouv.fr/
- **Description & Périmètre** : Relevés de stations (température, humidité relative, vent, précipitations) au pas horaire ou quotidien. Les documents de l'équipe citent les stations de Melun, Fontainebleau et Torcy : la liste exacte est à confirmer lors de l'extraction.
- **Couverture** : Stations ponctuelles ; historique long (bien antérieur à 2023).
- **Questions alimentées** : Q2 et Q4 (rétro-simulation du niveau de danger avant 2023, variables explicatives des jours avec feu).
- **Limites connues** : Mesure ponctuelle, pas un indice. Elle ne reproduit pas l'IFM officiel : toute rétro-simulation devra être calibrée sur les niveaux officiels 2023 et suivants avant d'être utilisée.

### Source 7 : Code officiel géographique (COG), superficies communales et tables de passage (INSEE)
- **Gouvernance** : 3rd-Party (Open Data) — Licence Ouverte 2.0 (Etalab). Correspond à la source **S5** des annexes.
- **Producteur** : INSEE.
- **Portails d'accès** :
  - Code officiel géographique et communes nouvelles : https://www.insee.fr/fr/information/8064273
  - Tables de passage des communes : https://www.insee.fr/fr/information/7671867
- **Description & Périmètre** : Le COG liste chaque année les communes, avec les événements qui les touchent (fusion, création de commune nouvelle, changement de nom) et un fichier des communes nouvelles créées depuis 2015. Les tables de passage donnent la correspondance entre chaque commune ayant existé depuis 2003 et la dernière géographie disponible. Les superficies communales (champ `SUPERF`, cité dans l'Atelier 1) servent de test de sensibilité du KPI de décision ; le fichier exact qui les porte est à confirmer.
- **Couverture** : Toute la France, maille communale, mise à jour annuelle.
- **Questions alimentées** : Q1 et Q4 (normalisation), et clé de jointure pivot de tout le modèle (code INSEE sur 5 caractères).
- **Limites connues** : Une commune fusionnée change de code. Sans table de passage, des feux BDIFF ne se rattachent plus à aucune commune et disparaissent du calcul (voir `docs/qualite/regles-qualite-et-audit.md`). Le code doit toujours être stocké en texte (le zéro initial se perd en numérique).

### Source 8 : RGE ALTI (modèle numérique de terrain)
- **Gouvernance** : 3rd-Party (Open Data) — Licence Ouverte 2.0 (Etalab). Correspond à la source **S6** des annexes.
- **Producteur** : IGN.
- **Portail d'accès** : https://geoservices.ign.fr/rgealti
- **Description & Périmètre** : Modèle numérique de terrain en grille de 1 m à 5 m, d'où l'on dérive la pente et l'exposition.
- **Questions alimentées** : Q1 (facteurs de risque liés au relief) et Q5 (accessibilité des secteurs).
- **Limites connues** : Fichiers raster volumineux et traitement SIG nécessaire. Source **optionnelle** pour la restitution du 11 décembre : aucun des KPI retenus à l'Atelier 1 ne l'utilise. À traiter en dernier, ou à documenter comme piste.

### Source 9 : NASA FIRMS (détections thermiques par satellite)
- **Gouvernance** : 3rd-Party (Open Data international). Correspond à la source **S7** des annexes.
- **Producteur** : NASA (LANCE), capteurs MODIS (≈ 1 km) et VIIRS (≈ 375 m).
- **Portail d'accès** : https://firms.modaps.eosdis.nasa.gov/
- **Description & Périmètre** : Points chauds détectés par satellite, quasi en temps réel, exportables en CSV ou GeoJSON.
- **Questions alimentées** : Contrôle qualité de la complétude de la BDIFF (parade à la sous-déclaration, Atelier 1 partie F), Q1 et Q4.
- **Limites connues** : Un point chaud n'est pas un feu confirmé. Une grande partie des feux de Seine-et-Marne sont de petite taille (part exacte à calculer avec l'indicateur K09) : ils risquent d'être trop petits pour être détectés. Le pouvoir de contrôle de FIRMS sur la BDIFF est donc **à tester sur un échantillon** avant d'être annoncé comme parade.

### Source 10 : Copernicus EFFIS (indice FWI européen et surfaces brûlées)
- **Gouvernance** : 3rd-Party (Open Data international) — Copernicus Open Access. Correspond à la source **S8** des annexes.
- **Producteur** : Commission européenne (JRC) / Copernicus Emergency Management Service.
- **Portails d'accès** :
  - EFFIS : https://forest-fire.emergency.copernicus.eu/ (l'URL `effis.jrc.ec.europa.eu` des annexes est à mettre à jour)
  - Reconstitution historique des indices de danger : https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1
- **Description & Périmètre** : Indice Forêt Météo (méthode canadienne FWI) et ses composantes, prévision quotidienne à partir des modèles ECMWF (≈ 8 km) et Météo-France (≈ 10 km), et reconstitution historique téléchargeable. Cartographie des surfaces brûlées pour les grands feux (supérieurs à 30 ha).
- **Questions alimentées** : Q2 et Q4 (indice continu sur une longue période pour tester les seuils avant 2023, comparaison avec d'autres départements).
- **Limites connues** : Maille de plusieurs kilomètres. Le FWI d'EFFIS n'est pas le niveau officiel Vert / Jaune / Orange / Rouge de Météo-France : une calibration est nécessaire. Les petits feux sont hors de portée de la cartographie des surfaces brûlées, donc sans intérêt pour les feux du 77.

### Source 11 : Pistes et défense des forêts contre l'incendie — DFCI (ONF / DDT 77)
- **Gouvernance** : 2nd-Party (partenaire institutionnel) — convention partenariale. Correspond à la source **S10** des annexes.
- **Producteur** : Office national des forêts (ONF) et Direction départementale des territoires de Seine-et-Marne.
- **Portail d'accès** : https://www.onf.fr/ (accès aux couches SIG à confirmer)
- **Description & Périmètre** : Pistes carrossables, points d'eau incendie et aménagements de défense des forêts, notamment sur le massif de Fontainebleau.
- **Questions alimentées** : Q5 (zones mal desservies et dépourvues de points d'eau).
- **Limites connues** : Accès non confirmé à ce jour. Les points d'eau incendie existent aussi dans la source 5 (cartographie DECI du SDIS 77) : il faudra choisir une source de référence et documenter le recoupement.

### Source 12 : Schéma départemental d'analyse et de couverture des risques (SDACR 77)
- **Gouvernance** : Document réglementaire local (SDIS 77 / préfecture). Cité dans le périmètre de l'issue #7 ; absent des annexes.
- **Description & Périmètre** : Document qui inventorie les risques du département et fixe les objectifs de couverture par les moyens du SDIS. Il donne le cadre dans lequel s'inscriront les recommandations (Q5, Q6).
- **Questions alimentées** : Q5 et Q6 (cadre de référence), insertion des recommandations dans la planification.
- **Limites connues** : Disponibilité publique du document, date de révision et contenu pour le 77 **à confirmer** auprès du SDIS. Fiche à compléter dès que le document est obtenu.

### Correspondance entre les fiches et les annexes

| Fiche | Source | Réf. annexes (`docs/modelisation/annexes-sources.md`) |
| :--- | :--- | :---: |
| 1 | BDIFF | S1 |
| 2 | Météo des forêts | S2 |
| 3 | IGN — référentiel forestier | S4 |
| 4 | CGDD / notre-environnement.gouv.fr | *absente des annexes* |
| 5 | SDIS 77 (données internes) | S9 |
| 6 | Climatologie Météo-France | S3 |
| 7 | INSEE (COG, superficies) | S5 |
| 8 | RGE ALTI | S6 |
| 9 | NASA FIRMS | S7 |
| 10 | Copernicus EFFIS | S8 |
| 11 | DFCI (ONF / DDT 77) | S10 |
| 12 | SDACR 77 | *absente des annexes* |

---

## 5. Matrice Sources × Questions (Seine-et-Marne / SDIS 77)

Ce tableau croise chaque question avec les sources de données mobilisées, les indicateurs extraits et les réponses opérationnelles concrètes apportées à la Direction du SDIS 77 :

| IDENTIFIANT | Questionnement modal | Sources primaires mobilisées | Indicateurs & variables extraites | Réponses et arbitrages opérationnels apportés |
| :--- | :--- | :--- | :--- | :--- |
| **Q1** | Fréquence des départs rapportée à l'exposition forestière (Seine-et-Marne) | BDIFF (data.gouv.fr) + BD Forêt / Inventaire IGN (Observatoire des forêts) | Nombre d'éclosions historiques par commune / massif ; Surface forestière communale (ha) ; Ratio : $\frac{\text{Nombre de feux}}{\text{1 000 ha de forêt}}$. | Cartographie des zones prioritaires dans le 77 (massif de Fontainebleau, lisières de Crécy/Villefermoy, interfaces périurbaines). Arbitrage : affectation ciblée des patrouilles de surveillance mobiles sur les massifs à fort ratio d'éclosion par hectare boisé. |
| **Q2** | Proportion des journées feux couvertes par chaque seuil Météo des forêts | BDIFF (dates et heures d'alerte en Seine-et-Marne) + Archives Météo des forêts (Météo-France) | Niveau d'alerte quotidien (Vert, Jaune, Orange, Rouge) croisé avec les jours où un départ de feu réel est survenu en 2023-2026. | Calcul de la matrice de couverture : identification du pourcentage de feux réels survenus lors de journées classées Vertes ou Jaunes. Décision : détermination du seuil plancher d'activation du dispositif renforcé pour éviter les feux non anticipés. |
| **Q3** | Nombre de journées de mobilisation renforcée entraînées par seuil | Archives Météo des forêts + Données budgétaires / barèmes d'indemnisation SDIS 77 | Décompte annuel des jours classés Vert, Jaune, Orange, Rouge dans le 77 ; Coût moyen d'une journée de mobilisation renforcée (heures de garde SPV/SPP, carburant CCF). | Révèle le coût budgétaire total par niveau : par exemple, un seuil Jaune entraîne une sur-mobilisation hors budget, tandis qu'un seuil Orange permet d'optimiser l'enveloppe budgétaire du SDIS 77 sur les journées critiques d'été. |
| **Q4** | Stabilité temporelle et cohérence Seine-et-Marne vs Île-de-France vs France | BDIFF nationale (2006-2026) + notre-environnement.gouv.fr + Météo des forêts Île-de-France | Fréquence annuelle des feux et surfaces brûlées sur 10-20 ans ; Comparaison Seine-et-Marne (77) vs Essonne (91), Yvelines (78) et moyenne nationale. | Vérifie si les saisons intenses récentes sont des anomalies isolées ou une tendance structurelle de réchauffement en Île-de-France. Décision : arbitrage entre un seuil francilien global ou une règle spécifique au massif de Fontainebleau. |
| **Q5** | Secteurs à délais d'arrivée et capacité de première intervention insuffisants | Données opérationnelles SDIS 77 (GDO/Systel) + Réseau routier/forestier IGN + Référentiel DECI | Délais de route réels et isochrones d'accès (> 15-20 min) depuis les casernes CIS ; Répartition des Points d'Eau Incendie (PEI) et pistes forestières. | Identification des « zones blanches » opérationnelles éloignées des casernes et dépourvues de points d'eau dans les grands massifs du 77. Décision : pré-positionnement tactique d'engins CCF aux entrées de massif pour garantir une attaque du feu à moins de 10 minutes. |
| **Q6** | Dimensionnement des effectifs, compétences et engins face aux départs simultanés | Main courante SDIS 77 (interventions concomitantes) + Tableau des effectifs de garde SPP/SPV | Nombre maximal de feux actifs simultanés enregistrés lors des journées de moissons et de fortes chaleurs ; Nombre de CCF mobilisables sans fragiliser les secours d'urgence. | Fixe la jauge de sécurité opérationnelle : calcul du nombre de Groupes d'Intervention Feux de Forêts (GIFF) à maintenir disponibles pour être capable de traiter simultanément un feu de récolte en plaine et un départ de feu en cœur de forêt à Fontainebleau. |

---

## 6. Sources transversales (qualité, jointure, contrôle)

Ces sources ne répondent pas directement à une question Q1 à Q6, mais elles conditionnent la fiabilité des calculs :

| Source | Rôle | Questions concernées |
| :--- | :--- | :--- |
| INSEE — COG et tables de passage (fiche 7) | Clé de jointure pivot, gestion des communes nouvelles, superficies pour le test de sensibilité | Q1, Q4 |
| Climatologie Météo-France (fiche 6) et EFFIS (fiche 10) | Rétro-simulation des niveaux de danger avant 2023 | Q2, Q3, Q4 |
| NASA FIRMS (fiche 9) | Contrôle de complétude de la BDIFF (à tester) | Q1, Q4 |
| RGE ALTI (fiche 8) | Facteurs de relief, source optionnelle | Q1, Q5 |
| DFCI ONF / DDT 77 (fiche 11) et SDACR 77 (fiche 12) | Accessibilité, couverture, cadre réglementaire | Q5, Q6 |

---

## 7. État d'utilisation des sources (PR #32 — `integration/coherence-finale-sdis77`)

Ce tableau aligne les fiches sur le pipeline déterministe (`scripts/build_data.py`) et le dossier de soutenance (`docs/dossier_soutenance_etapes_1_a_8.md`).

| Fiche | Source | Statut | Période réellement exploitée | Remarque |
| :--- | :--- | :--- | :--- | :--- |
| 1 | BDIFF | **Utilisée** | `2019–2025` (export filtré : type `F`, département `77`) | `221` feux, `52,9133 ha` (`529 133 m²`) sur `64` communes ; `2026` hors BDIFF (`1 960 ha` juillet 2026) traité séparément. |
| 2 | Météo des forêts | **Utilisée** | `2024–2026` (échéance `J+1` confirmée) | `371` jours Dep 77 (`120` j en 2024, `120` j en 2025, `131` j en 2026). Matrice `2024–2025` : `56` j-feux (`30` en campagne) ; `153` j-feux sans météo sur `2019–2025`. |
| 3 | IGN BD Forêt V2 | **Utilisée** | Référentiel forestier national | Dénominateur fixe arbitré à `140 000 ha` boisés pour `K03` (`24 %` du département). |
| 7 | Contours communaux / INSEE | **Utilisée** | COG `507` communes (`communes_77.json` + `geo.api.gouv.fr`) | Appariement `100 %` (`64 / 64` communes BDIFF). |
| 4 | CGDD | Contexte | — | Cadrage des causes et interface WUI. |
| 5 | SDIS 77 (interne) | **Non disponible** *(Vague 2)* | — | Proxy `K09` (`93,21 %` `< 1 ha`) utilisé pour `TCI_10` ; barèmes SPV (Arrêté 29/09/2026) et agriculteurs (`50 € HT/h`) sourcés pour l'Option C (`150–250 k€/saison`, ROI `×10–×20`). |
| 6, 10 | Climatologie, EFFIS | Contexte / Contre-audit | — | Contre-audit anti-Goodhart (`S8` avec NASA FIRMS). |
| 8, 9, 11, 12 | RGE ALTI, FIRMS, DFCI, SDACR | Pistes / Vague 2–3 | — | Intégrées à la feuille de route `S1–S10`. |
