# Arbre de KPIs décisionnels — SDIS 77

**Auteure :** Linda MAKAMTA  
**Projet :** Prévention des feux de forêt — Seine-et-Marne (77)  
**Objectif :** Aider la direction à répartir les moyens et à choisir un seuil de vigilance pour l'été 2027.

## 1. Objectif stratégique

Réduire l'exposition du territoire aux feux de forêt en ciblant les secteurs prioritaires et en adaptant les mobilisations au danger météorologique.

## 2. KPI de décision

**Surface brûlée pour 1 000 hectares boisés**

Formule :

`KPI = (Surface brûlée en ha / Surface boisée en ha) × 1000`

Cet indicateur permet de comparer des territoires de tailles forestières différentes.

L'utilisation d'une superficie boisée fixe et représentative de la période doit être explicitée.

## 3. KPIs de pilotage

### KPI P1 — Nombre de départs de feu

`P1 = COUNT(id_incendie)`

Objectif : identifier les communes concentrant les départs de feu.

### KPI P2 — Surface brûlée totale

`P2 = SUM(surface_brulee_ha)`

Objectif : mesurer l'importance des surfaces affectées et suivre l'évolution annuelle.

### KPI P3 — Sensibilité du seuil météorologique

`P3 = (Jours avec feu et alerte / Jours avec feu) × 100`

Objectif : mesurer la proportion de journées avec incendie couvertes par un seuil de danger.

### KPI P4 — Journées de mobilisation renforcée

`P4 = Nombre de journées dont le danger météo atteint ou dépasse le seuil`

Objectif : comparer la charge de mobilisation des scénarios jaune, orange et gradué.

## 4. Indicateurs opérationnels

Pour les KPI P1 et P2 :
- Identifiant d'incendie
- Date d'incendie
- Code INSEE de la commune
- Surface brûlée en hectares
- Surface forestière de référence

Pour les KPI P3 et P4 :
- Date de validité de la prévision
- Code département
- Niveau de danger météorologique
- Présence ou absence d'incendie durant la journée

## 5. Équations de décomposition

**Relation exacte pour le KPI territorial :**

`Surface brûlée pour 1 000 ha boisés = (Nombre de feux × Surface moyenne brûlée par feu / Surface boisée) × 1000`

Cette équation est exacte lorsque les mêmes événements et le même périmètre territorial sont utilisés dans les deux composantes.

**Relation exacte pour la sensibilité du seuil :**

`Jours avec feu = Jours avec feu et alerte + Jours avec feu sans alerte`

Cette décomposition suppose une classification exhaustive et unique de chaque journée observable.


## 5.1 Diagramme de l'arbre des KPIs

```mermaid
flowchart TD
    A["Objectif stratégique : prévention des feux 2027"]
    A --> B["Prioriser les territoires"]
    A --> C["Adapter les seuils météo"]

    B --> D["KPI : surface brûlée pour 1000 ha boisés"]
    D --> E["Nombre de feux"]
    D --> F["Surface moyenne brûlée par feu"]
    D --> G["Surface boisée"]

    C --> H["Sensibilité du seuil"]
    C --> I["Journées de mobilisation"]
    H --> J["Jours avec feu et alerte"]
    H --> K["Total des jours avec feu"]
    I --> L["Jours au-dessus du seuil"]
    I --> M["Jours d'alerte sans feu"]
```

## 6. Arbre et options de décision

**Option A — Déclenchement dès le niveau orange :**
agit principalement sur P3 et P4, en limitant potentiellement les journées mobilisées.

**Option B — Déclenchement dès le niveau jaune :**
agit sur P3 et P4, avec une couverture potentiellement plus élevée mais davantage de journées mobilisées.

**Option C — Déclenchement gradué selon les secteurs :**
agit sur les branches territoriales et météorologiques. Cette option suppose de disposer de données spatiales suffisamment fines.

Les effets de ces options sur les surfaces brûlées ne peuvent pas être déterminés directement par une simple corrélation historique.

## 7. Indicateurs de contexte

- Superficie boisée du territoire
- Saisonnalité et conditions climatiques
- Répartition géographique des massifs
- Disponibilité des moyens opérationnels
- Complétude des déclarations d'incendie

Ces indicateurs aident à interpréter les résultats mais ne démontrent pas à eux seuls l'efficacité des interventions.


## 8. Sources de données

### Source 1 — BDIFF : Incendies de forêt
- Producteur : Ministère chargé de l'Agriculture
- Jeu de données : Base de Données sur les Incendies de Forêts en France (BDIFF)
- Lien : https://bdiff.agriculture.gouv.fr/incendies
- Format : CSV
- Données nécessaires : date d'incendie, commune, département, surface parcourue
- KPIs concernés : P1, P2, surface brûlée normalisée
- Contrôles : doublons, surfaces manquantes, période couverte

### Source 2 — Météo-France
- Producteur : Météo-France
- Jeu de données : Archives de la Météo des forêts
- Lien : https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets
- Format : archives compressées de données
- Données nécessaires : date de validité, département, niveau de danger
- KPIs concernés : P3, P4
- Contrôles : dates de validité, couverture saisonnière, niveaux manquants

### Source 3 — IGN
- Producteur : Institut national de l'information géographique et forestière
- Jeu de données : BD Forêt V2
- Lien : https://www.data.gouv.fr/datasets/bd-foret-r
- Format : données géographiques
- Données nécessaires : géométrie des espaces forestiers, superficie boisée
- KPI concerné : surface brûlée pour 1 000 ha boisés
- Contrôles : cohérence des surfaces, projection cartographique, communes

### Source 4 — INSEE
- Producteur : INSEE
- Données : référentiel géographique des communes et codes INSEE
- Lien : https://www.insee.fr/fr/information/2560452
- Utilité : harmoniser les identifiants géographiques
- Contrôles : codes INSEE, évolutions communales, jointures


## 9. Contrôles et limites

- Ne pas comparer des périodes météorologiques de couverture différente sans le signaler.
- Vérifier les doublons d'événements BDIFF.
- Ne pas considérer automatiquement une journée sans feu comme une erreur de prévision.
- Éviter les divisions par zéro pour les surfaces forestières absentes.
- Contrôler que les agrégations temporelles et géographiques sont cohérentes.
- Aucun chiffre de résultat ne sera présenté sans calcul reproductible sur des données réelles.

**Statut :** Arbre de KPIs proposé.