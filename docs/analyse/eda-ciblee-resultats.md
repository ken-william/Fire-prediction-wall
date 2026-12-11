# EDA ciblee — Priorisation territoriale SDIS 77

**Statut :** diagnostic descriptif sur donnees ouvertes ; pas une prediction ni un plan d'engagement des moyens.
**Periode incendies :** 2019-2025. **Meteo :** saisons observees seulement.
**Source :** tables Gold locales du pipeline, calculees depuis BDIFF, IGN BD Foret et Meteo-France.

## 1. Questions de decision
Quelles communes enregistrent des feux recurrents ? Les communes avec le plus de feux sont-elles celles avec le plus de surface forestiere touchee ? Les classements changent-ils apres normalisation par la surface boisee ?

## 2. Bilan general
- Incendies : **221** ; communes avec au moins un feu : **64**.
- Surface totale parcourue : **52.9133 ha**.
- Surface classee « foret » dans BDIFF : **45.7175 ha**.
- Communes dans le referentiel forestier : **507** ; superficie boisee estimee : **151045.65 ha**.
- Communes avec feu sans surface boisee : **0** ; lignes avec surface foret > surface totale : **0**.

## 3. Evolution annuelle
| annee | nb_feux | surface_totale_ha | surface_foret_ha |
| --- | --- | --- | --- |
| 2019 | 12 | 3.8777 | 3.8777 |
| 2020 | 62 | 24.1118 | 23.0606 |
| 2021 | 29 | 5.7140 | 5.7120 |
| 2022 | 35 | 10.9841 | 4.8516 |
| 2023 | 18 | 4.2300 | 4.2200 |
| 2024 | 10 | 0.2519 | 0.2519 |
| 2025 | 55 | 3.7438 | 3.7437 |

## 4. Saisonnalite brute (non normalisee par le nombre de jours observables)
| mois | nb_feux | surface_foret_ha |
| --- | --- | --- |
| 1 | 2 | 0.0006 |
| 2 | 2 | 0.1801 |
| 3 | 9 | 5.9172 |
| 4 | 38 | 6.0985 |
| 5 | 17 | 3.2482 |
| 6 | 32 | 2.4301 |
| 7 | 44 | 5.8915 |
| 8 | 45 | 14.2597 |
| 9 | 24 | 7.6904 |
| 10 | 5 | 0.0008 |
| 11 | 2 | 0.0003 |
| 12 | 1 | 0.0001 |

## 5. Top 10 des communes par nombre de feux
| code_insee | nb_feux | annees_avec_feu | surface_foret_ha |
| --- | --- | --- | --- |
| 77186 | 107 | 7 | 21.1591 |
| 77333 | 12 | 6 | 2.2512 |
| 77339 | 10 | 4 | 2.3928 |
| 77485 | 7 | 4 | 1.6715 |
| 77006 | 5 | 3 | 0.7305 |
| 77244 | 5 | 3 | 0.0066 |
| 77312 | 4 | 3 | 0.1190 |
| 77159 | 3 | 2 | 2.7100 |
| 77520 | 3 | 2 | 0.2101 |
| 77264 | 3 | 3 | 0.0500 |

## 6. Top 10 des communes par surface forestiere touchee
| code_insee | nb_feux | surface_foret_ha | surface_boisee_ha |
| --- | --- | --- | --- |
| 77186 | 107 | 21.1591 | 16230.2665 |
| 77386 | 2 | 3.4010 | 408.4491 |
| 77194 | 1 | 3.0000 | 606.7955 |
| 77159 | 3 | 2.7100 | 382.9633 |
| 77175 | 1 | 2.5000 | 270.9736 |
| 77339 | 10 | 2.3928 | 2001.9727 |
| 77333 | 12 | 2.2512 | 496.0163 |
| 77490 | 2 | 2.0001 | 526.8488 |
| 77485 | 7 | 1.6715 | 999.3273 |
| 77329 | 1 | 1.0000 | 767.2250 |

## 7. Top 10 des communes par K03 cumule sur la periode
**Formule :** 1000 × somme des hectares classes foret parcourus / hectares boises IGN (denominateur fixe).
**Attention :** K03 cumule est descriptif sur cinq ans, pas un taux annuel ni une probabilite.
| code_insee | nb_feux | surface_foret_ha | surface_boisee_ha | k03_2021_2025 |
| --- | --- | --- | --- | --- |
| 77201 | 1 | 0.8000 | 19.4679 | 41.0933 |
| 77310 | 1 | 0.0500 | 3.4245 | 14.6006 |
| 77175 | 1 | 2.5000 | 270.9736 | 9.2260 |
| 77386 | 2 | 3.4010 | 408.4491 | 8.3266 |
| 77159 | 3 | 2.7100 | 382.9633 | 7.0764 |
| 77194 | 1 | 3.0000 | 606.7955 | 4.9440 |
| 77333 | 12 | 2.2512 | 496.0163 | 4.5386 |
| 77490 | 2 | 2.0001 | 526.8488 | 3.7963 |
| 77093 | 1 | 0.5000 | 281.7734 | 1.7745 |
| 77485 | 7 | 1.6715 | 999.3273 | 1.6726 |

## 8. Concentration territoriale
- Part de la surface forestiere dans les cinq communes aux surfaces les plus elevees : **71.68 %**.

## 9. Couverture meteo et indicateurs exploratoires
| annee | jours_meteo |
| --- | --- |
| 2024 | 120 |
| 2025 | 120 |
| 2026 | 131 |

| seuil | vp | fp | fn | vn | k06_sensibilite_pct | k07_jours_mobilisation | jours_meteo_observables |
| --- | --- | --- | --- | --- | --- | --- | --- |
| jaune | 6 | 105 | 24 | 236 | 20.0000 | 111 | 371 |
| orange | 0 | 28 | 30 | 313 | 0.0000 | 28 | 371 |

Les KPI K06 et K07 reposent uniquement sur les jours de meteo observes. Une alerte sans feu n'est pas une « mauvaise prevision ».
La meteo des forets est un indice departemental et ne permet pas de classer les communes par risque meteorologique local.

## 10. Prudences methodologiques et decisions
- BDIFF localise les evenements par commune : sans perimetre incendie, ne pas presenter le point ou la forme precise de la zone brulee.
- La colonne « surface foret » est distincte de la surface totale parcourue. Les deux doivent rester visibles dans les graphiques.
- Les donnees IGN (millesime et nomenclature) et les limites communales generalisees ne representent pas la superficie forestiere exacte de chaque annee.
- Une commune avec un K03 eleve mais un seul petit incendie peut etre instable : confronter le taux avec le nombre d'evenements et la recurrence.
- Les scores composites, le ROI et l'allocation des moyens ne peuvent pas etre valides sans etude metier et donnees operationnelles supplementaires.
- Verifier le sens des niveaux Meteo des forets, l'echeance J+1 et la couverture temporelle dans la documentation de la source.
- Ce rapport documente une priorisation de territoires a examiner, et non une attribution automatique de moyens.

## 11. Suite de l'etude
Verifier et enrichir les noms des communes, documenter des sources externes (enjeux humains, acces, interface habitat-foret), soumettre les indicateurs a la validation metier, puis realiser Streamlit.
