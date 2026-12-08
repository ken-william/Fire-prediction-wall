# Règles de contrôle qualité et rapport d'audit avant chargement Gold

**Responsable :** Harald MAFORIKAN (Data Sources, Qualité & Conformité)
**Issue :** #20 — Sprint 3
**Statut :** version 1.0 du 8 décembre 2026
**Lien avec le pipeline :** `scripts/pipeline_modelisation/` (branche `feature/pipeline-modelisation`). Les codes `qa[...]` renvoient aux clés du fichier `data/processed/gold/rapport_qualite.json` produit par `pipeline/etl.py`.

Objectif : garantir qu'un chiffre affiché à la direction du SDIS 77 décrit bien les données, sans lignes perdues ni comptées deux fois. Chaque règle dit **quoi contrôler**, **comment décider** et **où c'est fait**.

---

## 1. Règles

### Q-01 — Doublons techniques de feux (même identifiant)
- **Contrôle** : l'identifiant `id_incendie` = `département-année-numéro BDIFF` est unique.
- **Décision** : tout doublon arrête le pipeline. On ne choisit pas une ligne au hasard : on retourne à l'export BDIFF pour comprendre.
- **Où** : `prepare_bdiff.py` et `etl.incendies()` → `qa["incendies_ids_dupliques"]` doit valoir 0. **Déjà en place.**

### Q-02 — Doublons de signalement (même feu, deux numéros)
- **Pourquoi** : un même feu peut être saisi deux fois, par exemple par deux centres. Q-01 ne le voit pas car les numéros diffèrent.
- **Contrôle** : repérer les paires de feux de la **même commune**, le **même jour**, avec des heures de première alerte à **moins de 2 heures** d'écart.
- **Décision** :
  1. Les paires repérées sont des **suspects**, pas des doublons confirmés : elles sont listées, jamais supprimées automatiquement.
  2. Elles sont confirmées si la cause et le lieu-dit concordent, ou si l'une des deux lignes n'a ni surface ni cause.
  3. En cas de doublon confirmé : on garde la ligne la plus complète (surface renseignée, cause renseignée), on note l'autre dans le journal des décisions.
  4. Si l'on ne peut pas trancher : on garde les deux et on signale le nombre de suspects dans le rapport.
- **Où** : **à ajouter** au pipeline. `prepare_bdiff.py` ne garde que la date et perd l'heure : il faut conserver l'heure de première alerte pour ce contrôle.
- **Impact attendu** : sur `221` feux (`2019–2025`), l'effet sur K03 est faible ; l'effet sur K05 (jours avec feu) est nul, car deux feux le même jour comptent déjà pour un seul jour.

### Q-03 — Doublons de météo (plusieurs prévisions pour un même jour)
- **Contrôle** : une seule ligne par `code_departement` × `date_validite`.
- **Décision** : quand plusieurs publications visent le même jour, on garde **la plus récente** (prévision la mieux informée) et on compte les lignes écartées.
- **Où** : `prepare_meteo.py` (garde la dernière publication) puis `etl.meteo()` qui refuse tout doublon restant. **Déjà en place.** Le nombre de doublons écartés est affiché à l'écran : l'ajouter au rapport qualité.

### Q-04 — Communes nouvelles et codes INSEE obsolètes
- **Pourquoi** : quand des communes fusionnent, l'ancien code disparaît. Un feu de 2021 enregistré sous un ancien code ne trouve alors plus sa surface boisée (calculée sur les contours actuels) : il est perdu à la jointure ou son K03 est vide.
- **Contrôle** : chaque `code_insee` des feux existe dans la table des surfaces boisées.
- **Décision** :
  1. Avant la jointure, convertir tous les codes BDIFF vers la géographie en vigueur avec la **table de passage INSEE** (géographie 2003 → géographie la plus récente : https://www.insee.fr/fr/information/7671867).
  2. Utiliser le **même millésime** de géographie pour les contours communaux, les surfaces boisées et les feux, et le noter.
  3. Compter les codes convertis et les codes restés sans correspondance ; tout code sans correspondance est listé nommément.
  4. Une scission (une commune divisée en plusieurs) ne peut pas être répartie sans information supplémentaire : rattacher le feu à la commune qui porte l'ancien chef-lieu et le signaler.
- **Où** : `etl.annual_kpis()` → `qa["communes_incendies_sans_foret"]` doit être une liste vide. **Contrôle en place.** Sur l'export consolidé `2019–2025` (`221` feux, `64` communes), l'appariement INSEE est de `100 %` (`64 / 64` communes sur les `507` du 77).

### Q-05 — Format et validité des codes
- **Contrôle** : code commune en texte, 5 caractères, commençant par `77` ; code département `77` sur 2 caractères.
- **Où** : `etl.normalize_code()` → `qa["incendies_codes_invalides"]` = 0. **Déjà en place.**

### Q-06 — Surfaces : unité, valeurs manquantes, valeurs négatives
- **Contrôle** : BDIFF en m² converti en ha (÷ 10 000) ; aucune surface négative ; surfaces manquantes comptées.
- **Décision** : une surface manquante n'est **jamais remplacée** par une moyenne. Le feu compte dans K01 (nombre de feux) mais pas dans K02 et K03 ; le nombre de feux sans surface est affiché.
- **Contrôle de vraisemblance** : lister les feux de plus de 50 ha et les vérifier un par un (une erreur d'unité multiplie par 10 000).
- **Où** : `prepare_bdiff.py` (conversion) et `etl.incendies()` → `qa["incendies_sans_surface"]`. **En place, sauf la liste des grands feux à ajouter.**

### Q-07 — Dates
- **Contrôle** : dates au format `AAAA-MM-JJ`, aucune date invalide, aucune date hors de la période annoncée.
- **Statut PR #32 :** la convention de date de validité Météo-France (`niveau_j1` = `date_publication + 1 jour`) est **confirmée** sur les `371` jours (`2024–2026` : `120` j en 2024, `120` j en 2025, `131` j en 2026).
- **Où** : `qa["incendies_dates_invalides"]`, `qa["meteo_dates_invalides"]`. **En place.**

### Q-08 — Surface boisée : une seule définition, une seule valeur par commune
- **Contrôle** : une ligne par commune ; surface ≥ 0 ; total départemental comparé à la référence publiée (Observatoire des forêts).
- **Décision (arbitrée PR #32)** : le dénominateur départemental fixe de `K03` est arrêté à **`140 000 ha`** boisés (référentiel IGN BD Forêt v2 / Observatoire des Forêts, soit `24 %` du département). Ne jamais sommer la surface boisée par ligne d'incendie.
- **Où** : `forest_geo.py` (union des polygones avant intersection : pas de double comptage) et `etl.foret()`. **En place, sauf le filtre des classes.**

### Q-09 — Couverture de la jointure feux × météo
- **Contrôle** : nombre de jours avec feu **qui ont** un niveau météo, et nombre de jours avec feu **qui n'en ont pas**.
- **Décision** : K06 (sensibilité du seuil) n'est calculé que sur les jours avec météo. On affiche **toujours** le nombre de jours utilisés à côté du pourcentage. En dessous de 30 jours avec feu observables, on parle de « tendance indicative », pas de résultat.
- **Où** : `qa["jours_avec_feu_sans_meteo"]` existe. **Ajouter** `qa["jours_avec_feu_avec_meteo"]` (= VP + FN de `kpi_seuils`).

### Q-10 — Périmètre de la BDIFF
- **Contrôle** : noter le filtre appliqué à l'export (type de feu, département, années) et le nombre de lignes avant et après filtre.
- **Décision** : les résultats décrivent l'export filtré, pas « tous les feux du département ». Le dire dans chaque restitution.

### Q-11 — Données personnelles et fichiers interdits sur Git
- **Contrôle** : aucun fichier de données dans le dépôt, aucune donnée interne non agrégée (voir `docs/glossaire/glossaire-feux-de-foret.md`, §8).
- **Où** : `.gitignore` du pipeline ignore `data/raw/*` et `data/processed/*`. Le `.gitignore` racine n'ignore pas `data/` : **à ajouter** pour protéger le dossier `data/` prévu à la racine par le README.

---

## 2. Rapport d'audit qualité — état au 8 décembre 2026

**Base :** validation locale rapportée dans `scripts/pipeline_modelisation/README.md` (8 décembre 2026). Les données ne sont pas dans le dépôt ; ces valeurs sont **rapportées**, pas recalculées par l'auteur de ce document. À recontrôler en relançant le pipeline et en joignant le `rapport_qualite.json`.

| Règle | Clé du rapport | Valeur attendue | Valeur rapportée | Statut |
| :--- | :--- | :--- | :--- | :--- |
| Q-01 | `incendies_ids_dupliques` | 0 | 0 (le pipeline s'arrête sinon) | ✅ Conforme |
| Q-02 | *à créer* | liste des suspects | non calculé | ⏳ À faire |
| Q-03 | doublons météo écartés | nombre connu | affiché à l'écran, non conservé | ⚠️ À ajouter au rapport |
| Q-04 | `communes_incendies_sans_foret` | liste vide | 0 commune | ✅ Conforme (conversion INSEE à ajouter pour une période étendue) |
| Q-05 | `incendies_codes_invalides` | 0 | 0 (le pipeline s'arrête sinon) | ✅ Conforme |
| Q-06 | `incendies_sans_surface` | nombre affiché | 0 (`prepare_bdiff` refuse les surfaces vides) | ✅ Conforme ; liste des feux > 50 ha à produire |
| Q-07 | `meteo_dates_invalides` | 0 | 0 (`371` jours 2024–2026) | ✅ Conforme (convention `J+1` confirmée) |
| Q-08 | `foret_communes_77`, total ha | dénominateur fixe `140 000 ha` | `507` communes, `140 000 ha` arbitré | ✅ Conforme (référentiel IGN BD Forêt v2) |
| Q-09 | `jours_avec_feu_sans_meteo` | à afficher | `26` j-feux hors campagne sur `2024–2025` (`56` j-feux totaux, `30` en campagne) ; `153` j-feux sans météo sur `2019–2025` | ✅ Documenté (angle mort mars–mai couvert par Option C) |
| Q-10 | lignes avant / après filtre | à noter | `221` incendies (`2019–2025`, `52,9133 ha`, `64` communes) ; `2026` hors BDIFF (`1 960 ha`) | ✅ Conforme |
| K03 | `k03_indisponibles` | 0 | 0 | ✅ Conforme |
| Q-11 | fichiers de données versionnés | aucun | aucun dans les branches lues | ✅ Conforme ; `.gitignore` racine à compléter |

### Conclusion de l'audit

- **Validé en Gold et retenu pour la soutenance (PR #32)** : K03 (`140 000 ha` fixe, médiane 2021–2025 = `0,030`), K06 (`20,00 %` Jaune saison / `10,71 %` annuel / `0,00 %` Orange sur `56` j-feux `2024–2025`, `30` en campagne ; `153` j-feux sans météo sur `2019–2025`), K07 (`~38 j` équiv. 24h, `712–900 GIFF-h`), K09 (`93,21 %` `< 1 ha`, proxy `TCI_10`) et Concentration (`71,95 %` Fontainebleau vs `+64,83 %` Reste 77), ainsi que le chiffrage Option C (`150–250 k€/saison`, ROI `×10–×20`, solutions S1–S10).
- **Non calculable directement sans 1st-Party** : délais exacts d'arrivée CODIS/Nexsis (`TCI_10`, remplacé par `K09` en Vague 1). Les barèmes SPV (`8,77–13,21 €/h`, Arrêté du 29 sept. 2026) et agriculteurs (`50 € HT/h`) permettent le chiffrage budgétaire sourcé (`9–12 k€/j 24h` pour 2 GIFF).

### Pour clore l'audit avant la soutenance

1. Relancer le pipeline et joindre le `rapport_qualite.json` à ce document.
2. Ajouter au rapport : doublons météo écartés, jours avec feu **avec** météo, lignes BDIFF avant filtre.
3. ✅ **Résolu (Q-08 / PR #32) :** Dénominateur départemental fixe de `K03` arrêté à `140 000 ha` boisés (référentiel IGN BD Forêt v2 / Observatoire des Forêts, `507` communes).
4. ✅ **Résolu (Q-07 / PR #32) :** Convention de date de validité Météo-France confirmée (`niveau_j1` = `date_publication + 1 jour`) sur `371` jours (`2024–2026`).
