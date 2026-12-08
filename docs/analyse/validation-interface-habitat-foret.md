# Validation exploratoire - Interface habitat-foret SDIS 77

## Perimetre
- Sous-etude quinquennale `2021-2025` portant sur **46 communes avec incendies historiques sur 147 feux BDIFF**, complementaire au bilan departemental consolide `2019-2025` (**64 communes sur 221 feux BDIFF**, `52,9133 ha`).
- 129470 batiments attribues aux communes
- 65832 batiments classes residentiels
- IGN BD TOPO 2026, projection EPSG:2154
- IGN BD Foret V2

## Methode
Attribution des batiments par point interieur aux limites
communales de la BD TOPO.

Calcul de proximite entre les empreintes des batiments
et les formations forestieres a 50, 100 et 200 metres.

## Sensibilite aux distances
La hierarchie des cinq communes initialement etudiees
reste identique entre 50, 100 et 200 metres.

Les proportions augmentent avec la distance.

## Sensibilite a la nomenclature forestiere
- 2689 formations vegetales initialement chargees
- 2438 formations retenues apres filtrage
- 46 communes comparees
- 41 communes sans variation du taux a 100 m
- 5 communes avec variation
- Ecart maximal : 3.24 points a Nemours

Les landes et les formations sans couvert arbore
ont ete exclues de l'indicateur principal.

## Precautions methodologiques
- Les distances sont exploratoires et non reglementaires.
- La proximite ne mesure pas une probabilite d'incendie.
- Les batiments residentiels ne representent pas
  directement le nombre de logements occupes.
- Les donnees de batiments 2026 et d'incendies 2021-2025
  ne portent pas sur le meme millesime.
- Le perimetre forestier retenu doit etre valide
  au regard des besoins metier.
- Les indicateurs ne justifient pas seuls
  une allocation de moyens operationnels.

## Conclusion
L'analyse combine historique des incendies,
recurrence, surface forestiere touchee,
population communale, statut reglementaire
et proximite des batiments avec la foret.

Ces dimensions doivent rester distinctes dans
le dashboard tant qu'aucune methode de
priorisation multicritere n'a ete validee
par le SDIS 77.
