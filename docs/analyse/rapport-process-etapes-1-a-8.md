> [!NOTE]
> **Convergence finale (PR #32 — `integration/coherence-finale-sdis77`) :** La branche autoritative de consolidation finale est désormais `integration/coherence-finale-sdis77` (PR #32), avec le livrable de référence `docs/dossier_soutenance_etapes_1_a_8.md` (**221 feux BDIFF 2019–2025**, **371 jours MDF 2024–2026**, **Option C : 150–250 k€/saison**, architecture cible **S1–S10**).

# Fiche Directrice & Rapport Final du Processus — SDIS 77 (Étapes 1 à 8)

> **Objet :** Document de synthèse et de pilotage permettant de comprendre l'ensemble des travaux réalisés sur les différentes branches GitHub, de valider les résultats recalculés sur le périmètre étendu (**BDIFF 2019–2025 + Météo des forêts 2024–2026**), et de choisir en toute clarté l'architecture de solution finale avant la soutenance.
>
> **Date de mise à jour :** 8 décembre 2026  
> **Branche de consolidation :** `feature/synthese-etapes-1-a-8`  
> **Périmètre vérifié :** Seine-et-Marne (77) — 507 communes, 221 incendies (2019–2025), 371 jours Météo des forêts (2024–2026).

---

## 0. Cartographie du Dépôt GitHub (Où se trouve quoi ?)

Pour éviter toute confusion, voici la correspondance exacte entre les branches du dépôt `Fire-prediction-wall` et leur rôle :

| Branche | Contenu principal | Statut |
| :--- | :--- | :--- |
| `feature/cadrage-questions` | Atelier 1 initial et questions de cadrage du groupe | Historique (cadrage initial) |
| `feature/sources-feux-seine-et-marne` | Inventaire initial des 10 sources et matrice Questions × Sources | Historique |
| `feature/harald-sources-qualite` | Fiches des 12 sources, glossaire, règles qualité/RGPD, évaluation RACER (`docs/qualite/`, `docs/sources/`, `docs/glossaire/`) | Référence Qualité & RACER |
| `feature/modelisation-dataviz-mercredi` | Diagramme UML, schéma cible Parquet, cahier des charges Power BI & DAX (`docs/modelisation/`, `docs/dataviz/`) | Référence Modèle & BI |
| `feature/pipeline-modelisation` | Pipeline Python reproductible (`download_open_data.py`, `prepare_bdiff.py`, `forest_geo.py`, `prepare_meteo.py`, `etl.py`, 6 tests `pytest` verts) | **Mis à jour** (support `;` Météo 2026 + BDIFF 2019–2025) |
| `feature/dataviz-maquettes-powerbi` | Cadrage SMART, catalogue K01–K15, scripts et résultats EDA ciblée + croisements INSEE 2023 et arrêté 2026 (`docs/analyse/`, `scripts/`) | **Mis à jour** (recalculé sur 221 feux / 64 communes) |
| `feature/synthese-etapes-1-a-8` | Consolidation de toutes les branches + présent rapport directeur Étapes 1 à 8 | **Branche de synthèse** |

---

## Étape 1 — Comprendre les données

### 1.1 Inventaire des sources ouvertes réellement exploitées

| Source | Couverture temporelle | Granularité | Volume vérifié (pipeline) | Limites structurelles |
| :--- | :--- | :--- | :--- | :--- |
| **BDIFF** (`Incendies.csv`, type de feu `F`) | **2019–2025** (7 ans) | Événement × Commune (`code_insee`) | **221 incendies**, 183 jours distincts, 64 communes | Pas de contour/polygone exact du feu (centroïde communal uniquement) ; millésime **2026 non encore publié** dans BDIFF ; distingue `Surface parcourue (m2)` et `Surface forêt (m2)`. |
| **IGN BD Forêt V2** + **Contours communaux 50 m** | Millésime BD Forêt V2 (D077) | Commune (`EPSG:2154`) | **507 communes**, **151 045,65 ha** boisés | Dénominateur fixe (ne reflète pas les variations annuelles) ; contours généralisés à 50 m. |
| **Météo des forêts** (`mdf_2024..2026.csv.gz`) | **2024–2026** (saisons estivales, 04/06/2024 → 06/10/2026) | Département (`77`) × Jour (`J+1`) | **371 jours** (120 en 2024, 120 en 2025, 131 en 2026) | Échelle **départementale** (ne différencie pas Fontainebleau de la Brie) ; couvre uniquement juin–septembre/octobre ; séparateur changé de `,` à `;` en 2026 (corrigé dans `prepare_meteo.py`). |
| **INSEE Populations légales 2023** | Millésime 2023 (en vigueur 01/01/2026) | Commune (`code_insee`) | **64/64 communes** incendiées jointes (0 manque) | Mesure la population municipale totale, pas la population directement exposée en lisière (WUI). |
| **Arrêté du 13 avril 2026** (massifs classés) | En vigueur 2026 | Commune citée en annexe 1 | **11 communes** sur 64 incendiées concernées | Classement réglementaire de massifs, ne couvre pas les feux de plaine/chaumes. |

### 1.2 Contrôles de qualité (Pipeline Gold)
- **0** identifiant dupliqué, **0** date invalide, **0** code INSEE invalide, **0** surface manquante, **0** ligne avec `surface_foret_ha > surface_brulee_ha`.
- **0** commune incendiée sans surface boisée IGN (`k03_indisponibles = 0`).
- **Point de vigilance majeur :** **153 jours avec feu** sur 2019–2025 n'ont pas de donnée Météo des forêts correspondante (années 2019–2023 + mois d'octobre à mai).

---

## Étape 2 — Analyse Exploratoire Brute (EDA 1)

### 2.1 Bilan global (BDIFF 2019–2025)
- **Nombre total d'incendies :** **221** sur **64 communes** (12,6 % des 507 communes du 77).
- **Surface totale parcourue :** **52,9133 ha** (médiane = **0,0050 ha**, moyenne = **0,2394 ha**, max = **5,0000 ha**).
- **Surface classée « forêt » :** **45,7175 ha** (médiane = **0,0020 ha**, moyenne = **0,2069 ha**, max = **5,0000 ha**).
- **Écart médiane / moyenne :** La quasi-totalité des feux sont maîtrisés très tôt (**K09 = 93,21 %** des feux font moins de 1 ha sur surface totale ; **94,12 %** sur surface forêt), mais quelques événements tirent la moyenne vers le haut.

### 2.2 Évolution annuelle (2019–2025)

| Année | Nb feux | Surface totale parcourue (ha) | Surface forêt (ha) | Constat |
| :---: | :---: | :---: | :---: | :--- |
| **2019** | 12 | 3,8777 | 3,8777 | Année basse en fréquence |
| **2020** | **62** | **24,1118** | **23,0606** | Pic historique de fréquence et de surface (45,6 % de la surface totale 7 ans) |
| **2021** | 29 | 5,7140 | 5,7120 | Niveau intermédiaire |
| **2022** | 35 | 10,9841 | 4,8516 | Écart important total vs forêt (feux hors forêt / espaces naturels) |
| **2023** | 18 | 4,2300 | 4,2200 | Baisse post-2022 |
| **2024** | 10 | 0,2519 | 0,2519 | Année la plus calme (été humide, 0 jour Jaune/Orange) |
| **2025** | **55** | 3,7438 | 3,7437 | Forte reprise des éclosions (+450 % vs 2024) mais surfaces contenues |

### 2.3 Saisonnalité et fenêtre horaire
- **Pic hors-été (printemps) :** **Avril** totalise **38 feux** (**6,0985 ha** forêt) et **Mars** **9 feux** (**5,9172 ha** forêt) — soit **47 feux (21,3 %)** et **12,02 ha forêt (26,3 %)** concentrés en mars–avril, **avant l'ouverture du bulletin Météo des forêts** (juin).
- **Cœur estival (juin–septembre) :** **145 feux (65,6 %)** et **30,27 ha forêt (66,2 %)**.
- **Fenêtre horaire critique (13h–20h) :** **65,61 %** des départs (**145 / 221**) surviennent entre 13h00 et 20h59.

### 2.4 Dynamique Météo des forêts (2024–2026)
- **2024 (120 jours) :** 120 Vert (`1`), **0 Jaune**, **0 Orange**.
- **2025 (120 jours) :** 98 Vert (`1`), **21 Jaune (`2`)**, **1 Orange (`3`)** → **22 jours Jaune+**.
- **2026 (131 jours) :** 42 Vert (`1`), **62 Jaune (`2`)**, **27 Orange (`3`)** → **89 jours Jaune+** (multiplication par **4×** par rapport à 2025).

---

## Étape 3 — Problématique Complète (Cadrage SMART)

> **Problématique :** Comment élaborer, à partir des données ouvertes BDIFF (2019–2025), IGN BD Forêt V2, INSEE 2023 et Météo des forêts (2024–2026), un diagnostic territorial reproductible permettant au SDIS 77 d'identifier et de hiérarchiser avant la saison 2027 les communes et massifs à examiner en priorité pour la prévention, tout en mesurant objectivement les limites des seuils météorologiques départementaux ?

| Critère | Traduction concrète |
| :--- | :--- |
| **Spécifique** | Hiérarchiser les communes/massifs du 77 pour la prévention et la surveillance, sans prétendre automatiser un ordre d'engagement opérationnel. |
| **Mesurable** | S'appuyer sur des indicateurs audités (`K01`, `K02`, `K03`, `K06`, `K07`, `K09`, `K11`) avec séparation stricte surface totale vs surface forêt. |
| **Atteignable** | Entièrement calculable via le pipeline Python reproductible (`scripts/pipeline_modelisation/`). |
| **Pertinent** | Répond directement aux deux arbitrages de la commande : (1) où concentrer la vigilance, (2) comment interpréter les seuils Jaune/Orange. |
| **Temporel** | Historique feux **2019–2025** (7 ans), météo **2024–2026** (3 saisons), restitution pour préparation **saison 2027**. |

---

## Étape 4 — Deuxième Analyse Exploratoire Ciblée (EDA 2, pilotée par la problématique)

### 4.1 Concentration territoriale vs normalisation forestière (`K01`, `K02`, `K03`, `K11`)
- **Concentration extrême (`K11`) :** Les **5 premières communes** en surface forêt représentent **71,68 %** de la surface forestière brûlée du département.
- **Fontainebleau (`77186`) domine en volume et récurrence :** **107 feux** (48,4 % du département), présente **7 années sur 7**, **21,1591 ha forêt** (46,3 % du total), pour `16 230 ha` boisés → **K03 = 1,3037 ha / 1 000 ha boisés**.
- **Ce que révèle `K03` (effet petite surface boisée) :**
  - Des communes très peu boisées comme **Gouvernes (`77201`)** (`1 feu`, `0,80 ha`, `19,47 ha` boisés → **K03 = 41,09**) ou **Montceaux-lès-Meaux (`77310`)** (`1 feu`, `0,05 ha`, `3,42 ha` boisés → **K03 = 14,60**) montent en tête de `K03` sur un **événement unique**.
  - À l'inverse, des communes combinant **récurrence multi-annuelle + K03 élevé + classement massif 2026** ressortent de manière robuste : **Nemours (`77333`)** (`12 feux`, `6 ans/7`, `K03 = 4,54`), **Le Vaudoué (`77485`)** (`7 feux`, `4 ans/7`, `K03 = 1,67`), **Noisy-sur-École (`77339`)** (`10 feux`, `4 ans/7`, `K03 = 1,20`).

### 4.2 Croisements réglementaire (2026) et démographique (INSEE 2023)
- **Arrêté du 13 avril 2026 :** Sur les 64 communes incendiées, **11** figurent en annexe 1 des massifs classés, dont les **6 communes les plus touchées en fréquence** (Fontainebleau, Nemours, Noisy-sur-École, Le Vaudoué, Larchant, Arbonne-la-Forêt).
- **Population INSEE 2023 :** Des communes périurbaines très peuplées enregistrent des feux ponctuels (Pontault-Combault `39 096 hab.`, Bussy-Saint-Georges `27 498 hab.`, Dammarie-les-Lys `23 559 hab.`), tandis que le cœur du massif de Fontainebleau associe forte fréquence et villages forestiers exposés (Le Vaudoué `731 hab.`, Arbonne-la-Forêt `1 021 hab.`).

### 4.3 Évaluation rigoureuse des seuils Météo des forêts (`K06`, `K07`, `K08`)
> **Règle méthodologique critique :** BDIFF s'arrêtant fin 2025, la matrice de confusion (`VP/FP/FN/VN`) ne doit être interprétée que sur la **période commune 2024–2025 (240 jours)**. Inclure 2026 sans BDIFF 2026 ajoute artificiellement 89 « faux positifs » (`FP` passe de 16 à 105).

| Période & Seuil | VP | FP | FN | VN | K06 (Sensibilité) | K07 (Jours alerte) | K08 (Alertes sans feu) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2024–2025 (240 j) — Jaune+** | 6 | 16 | 24 | 194 | **20,0 %** | **22 jours** | 72,7 % |
| **2024–2025 (240 j) — Orange+** | 0 | 1 | 30 | 209 | **0,0 %** | **1 jour** | 100,0 % |
| **2026 (131 j, hors BDIFF) — Jaune+** | — | — | — | — | — | **89 jours** (62 J + 27 O) | — |

**Conclusion EDA 2 :** En 2024–2025, attendre le seuil **Orange** aurait manqué 100 % des jours avec feu observés (`K06 = 0 %`) ; même au seuil **Jaune**, 80 % des jours de feu en été se produisent en niveau **Vert** (`FN = 24 / 30`). L'indice départemental seul est donc **insuffisant** pour déclencher ou inhiber une vigilance locale.

---

## Étape 5 — Étude Ouverte, Points de Tension & Sources Externes

### 5.1 Compréhension métier et points de tension (discordes)
1. **Paradoxe de la prévention (`K08`) :** Un jour classé Jaune/Orange sans départ de feu n'est pas une « erreur de prévision » ; la vigilance et la fermeture préventive des massifs réduisent justement les mises à feu humaines.
2. **Discordance temporelle (Hors-saison) :** **21,3 % des feux** ont lieu en **mars–avril** (sous-bois secs, litière de feuilles avant débourrement, fréquentation printanière), alors que la Météo des forêts n'est publiée que de **juin à septembre/octobre**.
3. **Discordance spatiale (Département vs Massif) :** Le massif sableux et résineux de Fontainebleau (sols filtrants, forte affluence touristique) réagit beaucoup plus vite à 5 jours sans pluie que les plateaux agricoles de la Brie (feux de chaumes lors des moissons de juillet–août).
4. **Absence de données opérationnelles SDIS :** Les données ouvertes ne contiennent ni les temps d'engagement (`TCI`), ni la disponibilité des engins (`CCF`, `GIFF`), ni le coût réel des gardes.

### 5.2 Sources externes complémentaires pour robustifier les KPIs

| Manque actuel | Source externe candidate | KPI / décision débloquée |
| :--- | :--- | :--- |
| **Exposition humaine réelle (WUI)** | **IGN BD TOPO** (bâtiments) + **carroyage INSEE 200 m** | Part de bâti dans la zone tampon 50 m (Obligations Légales de Débroussaillement — OLD). |
| **Accessibilité et défense** | **Pistes DFCI** & **Points d'eau DECI** (SDIS 77 / DDT 77) | Taux de couverture des massifs à < 10 min d'un point d'eau ou d'une piste praticable. |
| **Risque fin journalier hors-été** | **Météo-France SIM2** (humidité des sols 8 km) + **CFFDRS (FFMC/DC)** | Indicateur d'aridité des sols sableux dès le mois de mars (comble le vide mars–mai). |
| **Contre-audit et détection précoce** | **NASA FIRMS / Copernicus EFFIS** + caméras **Pyronear** | Délai de détection, validation indépendante des surfaces brûlées. |
| **Coûts & délais réels** | **Données internes CODIS / CASDIS 77** | Temps d'attaque réel, coût marginal des pré-positionnements, taux de mobilisation SUAP vs FDF. |

---

## Étape 6 — Sélection et Audit des KPIs (Grille RACER)

L'audit complet (`docs/qualite/evaluation-racer-kpis.md`) retient **3 KPIs directeurs** et **6 KPIs de contexte/robustesse**, avec leurs garde-fous explicites :

| Rôle | KPI | Formule vérifiée | Force (RACER) | Garde-fou obligatoire |
| :--- | :--- | :--- | :--- | :--- |
| **Décision Territoire** | **K03** | `1000 × surface_foret_ha / surface_boisee_ha` | Normalise l'exposition par la taille du massif | Toujours croiser avec **K01** (nb feux) et la récurrence annuelle pour filtrer les petites surfaces boisées (ex. `77201`). |
| **Pilotage Vigilance** | **K06** | `100 × VP / (VP + FN)` (sur 2024–2025) | Mesure la couverture historique d'un seuil d'alerte | Afficher le nombre de jours observables (`240 j` communs) et ne jamais mélanger 2026 sans BDIFF 2026. |
| **Charge Théorique** | **K07** | Nombre de jours où `niveau >= seuil` | Quantifie le volume de jours d'attention | Représente des **jours de vigilance**, pas un budget en euros tant que le coût/jour SDIS n'est pas fourni. |
| **Soutien & Contexte** | **K01, K02, K05, K09, K11, K13** | Fréquence, surface parcourue/forêt, jours avec feu, part `< 1 ha` (93,21 %), concentration Top 5 (71,68 %), stabilité Top 10 | Évite les biais d'un indicateur unique | `K09` est un indicateur de gravité finale, pas une mesure directe du délai d'intervention. |

---

## Étape 7 — ROI avec Maturité

### 7.1 Pourquoi ne pas afficher un « ROI fictif en euros » ?
Avec les seules données ouvertes actuelles, **aucun chiffrage financier sérieux n'est démontrable** : nous n'avons ni le coût unitaire d'une patrouille/garde SDIS 77, ni le coût moyen d'un sinistre évité. Inventer un ROI à ce stade fragiliserait la crédibilité devant un jury ou une direction SDIS.

### 7.2 Cadre de calcul du ROI mature (prêt à être alimenté avec le SDIS 77)
Le modèle économique repose sur une équation simple à 3 variables internes :

$$\text{ROI} = \frac{\text{Dommages évités } (\Delta S_{\text{évitée}} \times C_{\text{ha}}) - \text{Coût de sur-mobilisation } (K07 \times C_{\text{jour}})}{\text{Coût dispositif data \& vigilance}}$$

- **Levier d'efficience identifié :** En ciblant les pré-positionnements sur le **Top 5–10 des communes récurrentes** (qui concentrent **71,68 %** de la surface forestière brûlée) et sur la **fenêtre horaire 13h–20h** (**65,61 %** des départs), on évite la dispersion départementale des moyens lors des **89 jours Jaune/Orange** observés en 2026.
- **Critère de bascule :** Dès que le SDIS 77 renseigne son coût marginal journalier d'alerte ($C_{\text{jour}}$) et son coût moyen d'intervention ($C_{\text{ha}}$), le simulateur budgétaire devient immédiatement chiffrable.

---

## Étape 8 — Solutions : Comparatif Progressif pour Choisir la Direction Finale

Au lieu de partir d'emblée sur une architecture lourde, voici **3 paliers de solutions** directement adossés aux étapes 1 à 7, du plus simple au plus avancé :

| Palier | Solution | Ce qu'elle fait concrètement | Données requises | Pertinence pour le rendu / soutenance |
| :--- | :--- | :--- | :--- | :--- |
| **Palier 1 — Socle Décisionnel (Dashboard & Carte 2D/3D épurée)** | Tableau de bord territorial + carte interactive sobre (noir & blanc) des 64 communes, filtres K01/K02/K03, courbes 2019–2025 & 2024–2026, et barre **Talk-to-Data** (interrogation en langage naturel des chiffres vérifiés). | Répond exactement aux 2 arbitrages de la commande sans inventer de prédiction non fondée. | **100 % couvert** par les tables Gold actuelles (`2019–2026`). | **Socle indispensable** : clair, vérifiable, zéro boîte noire. |
| **Palier 2 — Prédicteur Interprétable (White-Box)** | Modèle simple (régression / arbre interprétable) estimant un risque journalier local en combinant sécheresse fine (`SIM2`), vent, saisonnalité mars–octobre et historique communal. | Corrige la limite majeure de Météo des forêts (`K06 = 20 %` en 2024–2025 et absence de couverture mars–mai). | Nécessite **Météo-France SIM2** (ou stations horaires) + BDIFF. | Pertinent en **prototype analytique** si les variables météo locales sont intégrées. |
| **Palier 3 — Système Agentique & Simulateur Tactique** | Orchestration d'agents (veille capteurs/météo, graphe territorial DFCI/DECI, simulation de scénarios What-If et arbitrage sous contrainte budgétaire). | Permet de simuler des déploiements et arbitrages dynamiques (Human-in-the-Loop CODIS). | Nécessite **données internes SDIS 77** (CIS, engins, coûts, délais) + SIG DFCI/DECI. | **Vision cible 2027–2028** à présenter comme feuille de route évolutive, ou en démonstrateur conceptuel adossé au Palier 1. |

### Recommandation d'atterrissage
1. **Valider dès maintenant le socle (Étapes 1 à 7 + Palier 1)** : toutes les données sont réelles, auditées et versionnées sur GitHub.
2. **Pour le prototype final** : construire une **interface cartographique 2D/3D épurée (noir & blanc) centrée sur la Seine-et-Marne / Fontainebleau** avec **Talk-to-Data**, alimentée par les vraies tables Gold 2019–2026, et intégrant un **module scénarios (Palier 2/3)** clairement identifié comme simulation exploratoire.
