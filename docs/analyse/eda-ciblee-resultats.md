# EDA ciblee — Priorisation territoriale SDIS 77

**Statut :** diagnostic descriptif sur donnees ouvertes ; pas une prediction ni un plan d'engagement des moyens.
**Periode incendies :** 2021-2025. **Meteo :** saisons observees seulement.
**Source :** tables Gold locales du pipeline, calculees depuis BDIFF, IGN BD Foret et Meteo-France.

## 1. Questions de decision
Quelles communes enregistrent des feux recurrents ? Les communes avec le plus de feux sont-elles celles avec le plus de surface forestiere touchee ? Les classements changent-ils apres normalisation par la surface boisee ?

## 2. Bilan general
- Incendies : **147** ; communes avec au moins un feu : **46**.
- Surface totale parcourue : **24.9238 ha**.
- Surface classee « foret » dans BDIFF : **18.7792 ha**.
- Communes dans le referentiel forestier : **507** ; superficie boisee estimee : **151045.65 ha**.
- Communes avec feu sans surface boisee : **0** ; lignes avec surface foret > surface totale : **0**.

## 3. Evolution annuelle
| annee | nb_feux | surface_totale_ha | surface_foret_ha |
| --- | --- | --- | --- |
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
| 3 | 5 | 0.3045 |
| 4 | 31 | 5.2739 |
| 5 | 14 | 3.2470 |
| 6 | 23 | 2.0251 |
| 7 | 31 | 3.9110 |
| 8 | 26 | 1.1361 |
| 9 | 7 | 2.7002 |
| 10 | 3 | 0.0003 |
| 11 | 2 | 0.0003 |
| 12 | 1 | 0.0001 |

## 5. Top 10 des communes par nombre de feux
| code_insee | nb_feux | annees_avec_feu | surface_foret_ha |
| --- | --- | --- | --- |
| 77186 | 71 | 5 | 10.9389 |
| 77333 | 10 | 4 | 1.8311 |
| 77485 | 7 | 4 | 1.6715 |
| 77339 | 6 | 2 | 0.9601 |
| 77490 | 2 | 2 | 2.0001 |
| 77006 | 2 | 1 | 0.2004 |
| 77264 | 2 | 2 | 0.0500 |
| 77312 | 2 | 2 | 0.0500 |
| 77014 | 2 | 2 | 0.0108 |
| 77520 | 2 | 1 | 0.0101 |

## 6. Top 10 des communes par surface forestiere touchee
| code_insee | nb_feux | surface_foret_ha | surface_boisee_ha |
| --- | --- | --- | --- |
| 77186 | 71 | 10.9389 | 16230.2665 |
| 77490 | 2 | 2.0001 | 526.8488 |
| 77333 | 10 | 1.8311 | 496.0163 |
| 77485 | 7 | 1.6715 | 999.3273 |
| 77339 | 6 | 0.9601 | 2001.9727 |
| 77050 | 1 | 0.4200 | 287.5920 |
| 77006 | 2 | 0.2004 | 1192.1608 |
| 77159 | 1 | 0.2000 | 382.9633 |
| 77224 | 1 | 0.2000 | 511.9977 |
| 77264 | 2 | 0.0500 | 1031.3241 |

## 7. Top 10 des communes par K03 cumule sur la periode
**Formule :** 1000 × somme des hectares classes foret parcourus / hectares boises IGN (denominateur fixe).
**Attention :** K03 cumule est descriptif sur cinq ans, pas un taux annuel ni une probabilite.
| code_insee | nb_feux | surface_foret_ha | surface_boisee_ha | k03_2021_2025 |
| --- | --- | --- | --- | --- |
| 77490 | 2 | 2.0001 | 526.8488 | 3.7963 |
| 77333 | 10 | 1.8311 | 496.0163 | 3.6916 |
| 77485 | 7 | 1.6715 | 999.3273 | 1.6726 |
| 77050 | 1 | 0.4200 | 287.5920 | 1.4604 |
| 77186 | 71 | 10.9389 | 16230.2665 | 0.6740 |
| 77159 | 1 | 0.2000 | 382.9633 | 0.5222 |
| 77339 | 6 | 0.9601 | 2001.9727 | 0.4796 |
| 77224 | 1 | 0.2000 | 511.9977 | 0.3906 |
| 77489 | 1 | 0.0500 | 228.4105 | 0.2189 |
| 77006 | 2 | 0.2004 | 1192.1608 | 0.1681 |

## 8. Concentration territoriale
- Part de la surface forestiere dans les cinq communes aux surfaces les plus elevees : **92.66 %**.

## 9. Couverture meteo et indicateurs exploratoires
| annee | jours_meteo |
| --- | --- |
| 2024 | 120 |
| 2025 | 120 |

| seuil | vp | fp | fn | vn | k06_sensibilite_pct | k07_jours_mobilisation | jours_meteo_observables |
| --- | --- | --- | --- | --- | --- | --- | --- |
| jaune | 6 | 16 | 24 | 194 | 20.0000 | 22 | 240 |
| orange | 0 | 1 | 30 | 209 | 0.0000 | 1 | 240 |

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
