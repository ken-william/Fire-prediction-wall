# Croisement des incendies avec la population INSEE

Source : INSEE, populations legales 2023,
en vigueur au 1er janvier 2026.
https://www.insee.fr/fr/statistiques/8680726

## Controle qualite

- Communes enrichies : 46
- Jointures manquantes : 0
- Cle de jointure : code INSEE

## Top 10 des communes avec incendies, par population

| commune               |   code_insee |   population_municipale_2023 |   nb_incendies |   surface_foret_ha |         K03 | massif_classe_2026   |
|:----------------------|-------------:|-----------------------------:|---------------:|-------------------:|------------:|:---------------------|
| Pontault-Combault     |        77373 |                        39096 |              1 |             0.006  | 0.016005    | False                |
| Bussy-Saint-Georges   |        77058 |                        27498 |              1 |             0.0002 | 0.000438439 | False                |
| Dammarie-les-Lys      |        77152 |                        23559 |              1 |             0.02   | 0.055923    | False                |
| Montereau-Fault-Yonne |        77305 |                        22279 |              2 |             0.0002 | 0.00191165  | False                |
| Brie-Comte-Robert     |        77053 |                        19003 |              1 |             0.0001 | 0.00112467  | False                |
| Fontainebleau         |        77186 |                        15583 |             71 |            10.9389 | 0.673982    | True                 |
| Lognes                |        77258 |                        15074 |              1 |             0.001  | 0.0232107   | False                |
| Avon                  |        77014 |                        13651 |              2 |             0.0108 | 0.0915963   | False                |
| Nemours               |        77333 |                        12889 |             10 |             1.8311 | 3.69161     | True                 |
| Provins               |        77379 |                        11632 |              1 |             0.0004 | 0.0031174   | False                |

## Top 10 par nombre d'incendies

| commune                |   code_insee |   population_municipale_2023 |   nb_incendies |   surface_foret_ha |         K03 | massif_classe_2026   |
|:-----------------------|-------------:|-----------------------------:|---------------:|-------------------:|------------:|:---------------------|
| Fontainebleau          |        77186 |                        15583 |             71 |            10.9389 | 0.673982    | True                 |
| Nemours                |        77333 |                        12889 |             10 |             1.8311 | 3.69161     | True                 |
| Le Vaudoué             |        77485 |                          731 |              7 |             1.6715 | 1.67263     | True                 |
| Noisy-sur-École        |        77339 |                         1797 |              6 |             0.9601 | 0.479577    | True                 |
| Arbonne-la-Forêt       |        77006 |                         1021 |              2 |             0.2004 | 0.168098    | True                 |
| Avon                   |        77014 |                        13651 |              2 |             0.0108 | 0.0915963   | False                |
| Brou-sur-Chantereine   |        77055 |                         5196 |              2 |             0.0021 | 0.00728551  | False                |
| Larchant               |        77244 |                          730 |              2 |             0.0011 | 0.000830767 | True                 |
| Lumigny-Nesles-Ormeaux |        77264 |                         1468 |              2 |             0.05   | 0.0484814   | False                |
| Montereau-Fault-Yonne  |        77305 |                        22279 |              2 |             0.0002 | 0.00191165  | False                |

## Limites

- La population municipale ne mesure pas directement
  la population exposee a un feu de foret.
- Aucun taux de risque individuel n'est calcule.
- Les incendies couvrent 2021-2025, tandis que
  la population correspond au millesime 2023.
- La proximite habitat-foret doit encore etre etudiee.
