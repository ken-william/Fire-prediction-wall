# Contrat d'entrée — après normalisation des exports officiels

Le pipeline ne suppose **pas** que les noms de colonnes des fichiers officiels correspondent à ces noms. Ouvrir les exports, documenter le mapping et produire les trois CSV homologués.

## `incendies.csv`
- `id_incendie` : clé unique de l'événement ; aucun doublon
- `code_insee` : chaîne à cinq caractères ; commune du 77
- `date_alerte` : date calendrier ; exemple `2024-07-01`
- `surface_brulee_ha` : hectares, valeurs manquantes possibles, jamais négatives

## `foret_communes.csv`
- `code_insee` : identifiant commune unique
- `surface_boisee_ha` : hectares **calculés** avec IGN et contours communaux, pas la superficie totale administrative

## `meteo.csv`
- `code_departement` : `77`
- `date_validite` : date visée par la prévision (pas émission)
- `niveau_danger` : `vert`, `jaune`, `orange`, `rouge` ou `1..4`
- **Une seule échéance** (J+1 ou J+2) par jour et département, documentée

Les trois tables sont nécessaires à ce lancement complet. Si une source est absente, le pipeline s'arrête explicitement ; il ne remplace jamais les données manquantes par des statistiques inventées.
