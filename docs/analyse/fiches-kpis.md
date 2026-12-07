
# Fiches techniques des KPIs — SDIS 77

**Auteure :** Linda MAKAMTA  
**Rôle :** Responsable Data Analytics, KPIs & BI  
**Projet :** Prévention et détection des feux de forêt en Seine-et-Marne  
**Formation :** HETIC MD5 — 2026/2027  
**Version :** 1.0 — Spécifications à valider sur données réelles  

**Documents de référence :**
- `docs/analyse/kpis.md`
- `docs/analyse/arbre-kpis.md`
- `docs/analyse/questions-analytiques.md`

---

## 1. Cadre de la décision

**Décideur :** Direction du SDIS 77.

**Horizon :** Préparation de la saison estivale 2027.

Deux arbitrages stratégiques sont étudiés :

1. Identifier les territoires prioritaires pour la prévention et la surveillance des feux de forêt.
2. Choisir le seuil de danger météorologique permettant de déclencher un dispositif renforcé.

Les scénarios envisagés sont :

- **Option A :** Déclenchement dès le niveau orange.
- **Option B :** Déclenchement dès le niveau jaune.
- **Option C :** Dispositif gradué et territorialisé, si la disponibilité des données le permet.

Trois KPIs prioritaires sont retenus :

| ID | KPI | Catégorie |
|---|---|---|
| K03 | Surface brûlée pour 1 000 ha boisés | KPI de décision |
| K06 | Sensibilité du seuil météorologique | KPI de pilotage |
| K07 | Journées de mobilisation potentielle | KPI de pilotage |

---

## 2. Fiche KPI 01 — K03 : Surface brûlée pour 1 000 hectares boisés

### 2.1 Identification

| Champ | Description |
|---|---|
| Identifiant | K03 |
| Nom | Surface brûlée pour 1 000 ha boisés |
| Type | KPI de décision |
| Responsable | Linda MAKAMTA |
| Questions associées | QA1, QA5, QA10 |
| Décideur | Direction du SDIS 77 |

### 2.2 Objectif stratégique

Identifier les communes et territoires présentant les surfaces brûlées les plus importantes relativement à leur superficie forestière.

Cet indicateur permet de contribuer à la priorisation géographique des moyens de prévention et de surveillance.

### 2.3 Définition

Le KPI mesure le nombre d'hectares brûlés pour 1 000 hectares boisés du territoire étudié.

Il permet de comparer des territoires dont les superficies forestières sont différentes.

### 2.4 Formule de calcul

```text
K03 = (Surface totale brûlée / Surface boisée) × 1000
```

**Unité :** Hectares brûlés pour 1 000 hectares boisés.

**Exemple de décomposition :**

```text
Surface totale brûlée =
Nombre de feux avec surface connue ×
Surface moyenne par feu avec surface connue
```

Cette décomposition est exacte si les deux composantes utilisent les mêmes événements.

### 2.5 Granularité et période

- **Granularité :** Commune × année.
- **Périmètre principal :** Seine-et-Marne (77).
- **Périmètre comparatif :** Île-de-France et France.
- **Période candidate :** 2021–2025, sous réserve de disponibilité et de complétude.
- **Actualisation :** Annuelle pour l'analyse historique.

### 2.6 Sources de données

**Source 1 — BDIFF**

- Producteur : Ministère chargé de l'Agriculture.
- Jeu : Base de Données sur les Incendies de Forêts en France.
- Lien : https://bdiff.agriculture.gouv.fr/incendies
- Données nécessaires : identifiant, date, commune et surface parcourue.

**Source 2 — IGN**

- Producteur : Institut national de l'information géographique et forestière.
- Jeu : BD Forêt V2.
- Lien : https://www.data.gouv.fr/datasets/bd-foret-r
- Données nécessaires : surfaces boisées et géométries forestières.

**Source 3 — INSEE**

- Jeu : Code officiel géographique.
- Lien : https://www.insee.fr/fr/information/2560452
- Utilité : Harmonisation des codes des communes.

### 2.7 Règles de qualité

- Vérifier les doublons d'incendies.
- Contrôler les surfaces manquantes.
- Harmoniser les codes INSEE.
- Vérifier les unités des surfaces.
- Contrôler les jointures entre BDIFF et IGN.
- Éviter de compter plusieurs fois la surface boisée d'une commune.
- Exclure les divisions par zéro.

### 2.8 Faisabilité

**Statut :** À vérifier sur données réelles.

Contrôles prévus :

- Années couvertes par les fichiers.
- Nombre de lignes.
- Pourcentage de valeurs renseignées.
- Nombre de codes communes non appariés.
- Superficie forestière disponible par commune.

**Valeur actuelle :** Non calculée.

### 2.9 Limites

Une surface brûlée importante n'implique pas automatiquement une probabilité élevée de futurs incendies.

Les résultats peuvent être influencés par les incendies exceptionnels, la qualité des déclarations et la délimitation des surfaces forestières.

### 2.10 Visualisation Power BI

- Carte choroplèthe des communes.
- Top 10 des communes.
- Évolution annuelle.
- Carte KPI avec valeur normalisée.
- Filtres par année et territoire.

---

## 3. Fiche KPI 02 — K06 : Sensibilité du seuil météorologique

### 3.1 Identification

| Champ | Description |
|---|---|
| Identifiant | K06 |
| Nom | Sensibilité du seuil météorologique |
| Type | KPI de pilotage |
| Responsable | Linda MAKAMTA |
| Questions associées | QA3, QA4, QA8, QA10 |

### 3.2 Objectif stratégique

Évaluer la proportion des journées avec incendie couvertes par un seuil de déclenchement basé sur la Météo des forêts.

L'objectif est de comparer plusieurs seuils pour aider le SDIS 77 à choisir une stratégie de mobilisation.

### 3.3 Définition

La sensibilité représente la proportion de journées où au moins un incendie a été enregistré et où le niveau de danger atteint ou dépasse le seuil testé.

### 3.4 Formule

```text
K06 = (VP / (VP + FN)) × 100
```

Avec :

- **VP (Vrais positifs) :** Journées avec incendie et alerte.
- **FN (Faux négatifs) :** Journées avec incendie sans alerte.
- **FP (Faux positifs opérationnels) :** Journées avec alerte mais sans incendie enregistré.
- **VN (Vrais négatifs) :** Journées sans alerte ni incendie enregistré.

**Unité :** Pourcentage.

La classification doit être effectuée uniquement sur des journées disposant de données météo exploitables.

### 3.5 Granularité et période

- **Granularité :** Département × journée de validité.
- **Périmètre :** Seine-et-Marne (77).
- **Période :** Saisons disponibles communes à BDIFF et aux archives Météo-France.
- **Échéance météo :** J+1 ou J+2, sans mélanger les deux dans un même calcul.

### 3.6 Sources

**BDIFF**

https://bdiff.agriculture.gouv.fr/incendies

**Météo-France — Archives de la Météo des forêts**

https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets

### 3.7 Contrôles de qualité

- Vérifier les dates des incendies.
- Distinguer date d'émission et date de validité météo.
- Harmoniser les départements.
- Détecter les doublons des prévisions.
- Exclure les jours sans données météo.
- Vérifier les niveaux de danger autorisés.

### 3.8 Faisabilité

**Statut :** À vérifier.

Les deux sources doivent permettre de reconstituer une observation par département et journée de validité.

**Valeur actuelle :** Non calculée.

### 3.9 Limites

La Météo des forêts mesure un danger potentiel et non la certitude qu'un incendie se déclenchera.

Une journée classée en danger élevé sans incendie ne représente pas nécessairement une mauvaise prévision.

### 3.10 Visualisation Power BI

- Matrice de confusion VP / FP / FN / VN.
- Comparaison seuil jaune / seuil orange.
- Courbe de sensibilité.
- Jours avec feu non couverts par le seuil.
- Filtres par année et saison.

---

## 4. Fiche KPI 03 — K07 : Journées de mobilisation potentielle

### 4.1 Identification

| Champ | Description |
|---|---|
| Identifiant | K07 |
| Nom | Journées de mobilisation potentielle |
| Type | KPI de pilotage |
| Responsable | Linda MAKAMTA |
| Questions associées | QA4 |

### 4.2 Objectif stratégique

Estimer le nombre de journées pendant lesquelles le SDIS 77 devrait activer un dispositif de surveillance renforcée selon le seuil météorologique choisi.

### 4.3 Définition

L'indicateur mesure le nombre de journées où le niveau de danger atteint ou dépasse le seuil retenu.

Il représente une charge de mobilisation théorique, et non le nombre de journées réellement mobilisées dans le passé.

### 4.4 Formule

```text
K07 = Nombre de dates distinctes
      où niveau_danger >= seuil
```

**Unité :** Journées par saison.

### 4.5 Granularité et période

- **Granularité :** Département × journée.
- **Périmètre :** Seine-et-Marne (77).
- **Période :** Saisons disponibles dans les archives Météo-France.
- **Actualisation :** À chaque nouvelle saison analysée.

### 4.6 Source

**Météo-France — Archives de la Météo des forêts**

https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets

Données attendues :

- Code département.
- Date de validité.
- Niveau de danger.
- Échéance de prévision.

### 4.7 Contrôles de qualité

- Vérifier les doublons département/date.
- Comparer les seuils sur des périodes identiques.
- Contrôler les journées sans prévision.
- Éviter de compter plusieurs fois une date.
- Vérifier les valeurs possibles des niveaux de danger.

### 4.8 Faisabilité

**Statut :** À vérifier après téléchargement.

**Valeur actuelle :** Non calculée.

### 4.9 Limites

Une journée d'alerte ne correspond pas nécessairement à une mobilisation réelle des pompiers.

Les moyens engagés et les coûts dépendent de décisions opérationnelles non disponibles dans les archives météo.

Aucun coût monétaire ne doit être présenté sans hypothèse budgétaire sourcée.

### 4.10 Visualisation Power BI

- Histogramme des journées mobilisées par seuil.
- Comparaison des scénarios.
- Évolution saisonnière.
- Graphique croisé K06 / K07.

---

## 5. Tableau comparatif des trois KPIs

| KPI | Objectif | Source principale | Visualisation |
|---|---|---|---|
| K03 | Priorisation territoriale | BDIFF + IGN | Carte |
| K06 | Couverture des journées avec feu | BDIFF + Météo-France | Matrice de confusion |
| K07 | Charge potentielle de mobilisation | Météo-France | Histogramme |

---

## 6. Tests de sensibilité prévus

### Pour K03

- Comparer plusieurs années.
- Calculer la médiane des valeurs annuelles.
- Identifier les années extrêmes.
- Tester une autre base de normalisation, explicitement distinguée de la surface forestière.

### Pour K06

- Comparer les seuils jaune et orange.
- Comparer différentes saisons.
- Conserver une même période d'observation.
- Tester séparément les échéances météo disponibles.

### Pour K07

- Calculer les journées mobilisées pour chaque seuil.
- Comparer la mobilisation supplémentaire à la couverture gagnée.
- Analyser les journées d'alerte sans incendie observé.

---

## 7. Travail restant à réaliser

1. Télécharger les données officielles.
2. Vérifier les colonnes et la couverture temporelle.
3. Calculer les taux de complétude.
4. Identifier les doublons et les valeurs manquantes.
5. Construire les jointures avec Mike.
6. Calculer les indicateurs réels.
7. Réaliser les tests de sensibilité.
8. Construire les mesures DAX.
9. Développer le tableau de bord Power BI.
10. Formuler les recommandations au SDIS 77.

---

## 8. Conclusion

Les trois KPIs retenus permettent de couvrir les deux principales décisions du SDIS 77.

**K03** contribue à la priorisation géographique des moyens.

**K06** mesure la couverture des journées avec incendie pour différents seuils de danger météorologique.

**K07** mesure le volume potentiel de journées de mobilisation.

Ces indicateurs seront intégrés dans un tableau de bord décisionnel Power BI afin de faciliter les arbitrages de la direction.

**Statut :** Spécifications établies. Les valeurs réelles et les tests de faisabilité restent à produire.
