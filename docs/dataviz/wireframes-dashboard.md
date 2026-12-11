# Wireframes & Maquettes Ergonomiques — Rapport Power BI (SDIS 77)

**Auteure :** Linda MAKAMTA (Responsable Data Analytics, KPIs & BI)  
**Palette Graphique :** Charte sécurité civile & incendie (Bleu nuit `#1B365D`, Rouge alerte `#D9381E`, Orange vigilance `#E67E22`, Vert calme `#27AE60`, Fond gris clair `#F8F9FA`).

---

## 1. Vue d'Ensemble des Écrans (Architecture de Navigation)

```mermaid
flowchart TD
    Accueil["Accueil & Synthèse Exécutive SDIS 77"]
    Accueil --> Ecran1["Écran 1 : Diagnostic Territorial & Cartographie (Q1/Q5)"]
    Accueil --> Ecran2["Écran 2 : Simulateur d'Arbitrage des Seuils (Q2/T3)"]
    Accueil --> Ecran3["Écran 3 : Robustesse 5 ans & Benchmark IDF (Q4)"]
```

---

## 2. Wireframe Écran 1 — Cartographie Stratégique & Diagnostic Territorial

```text
+----------------------------------------------------------------------------------------------------+
|  SDIS 77 - PRÉVENTION FEUX DE FORÊT 2027           [Filtre Période: 2019–2025 v] [Massif: Tous v]  |
+----------------------------------------------------------------------------------------------------+
| [ KPI 1: DÉPARTS DE FEU ]  [ KPI 2: SURFACE BRÛLÉE ]  [ KPI DÉCISION: K03 ]    [ PROXY ATTAQUE K09]|
|        221 feux                   52,9133 ha          0,030 ha / 1 000 ha      93,21 % < 1 ha      |
|                                                       (Médiane 2021–2025)      (206 / 221 feux)    |
+---------------------------------------------------+------------------------------------------------+
|  CARTE CHOROPLÈTHE DE SEINE-ET-MARNE              |  TOP 5 COMMUNES EN SURFACE BRÛLÉE (2019–2025)  |
|  (Rapportée à 140 000 ha boisés IGN)              |                                                |
|                                                   |  Fontainebleau (FB)  ██████████████████ 21,41 ha|
|         .---.                                     |  Donnemarie-D. (R77) ████ 4,71 ha              |
|        /     \   (Massifs Brie : Crécy/Villef.)   |  Cerneux (R77)       ███ 4,02 ha               |
|       |  77   |                                   |  Recloses (FB)       ███ 3,40 ha               |
|        \     /   (Massif de Fontainebleau)        |  Forges (R77)        ██ 3,00 ha                |
|         '---'    * 71,95 % des départs (159/221)* |  -> 6 des 10 plus grands feux hors Fontainebleau|
|                                                   |                                                |
|  [Légende: Vert <0,03 | Jaune 0,03-0,1 | Rge >0,1]|  [64 communes touchées / 507 communes du 77]  |
+---------------------------------------------------+------------------------------------------------+
|  DUALITÉ TERRITORIALE : [ Massif Fontainebleau : 71,95 % feux / 60,87 % ha ]                       |
|                         [ Reste du 77          : 28,05 % feux / +64,83 % surface moyenne/feu ]     |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Wireframe Écran 2 — Simulateur d'Arbitrage des Seuils de Vigilance

```text
+----------------------------------------------------------------------------------------------------+
|  SIMULATEUR DE SEUIL DE DÉCLENCHEMENT - SAISON 2027               [Scénario Actif: OPTION C (Ciblé)]|
+----------------------------------------------------------------------------------------------------+
|  SÉLECTEUR DE SCÉNARIO :                                                                           |
|  ( ) Option A : Seuil Orange 24h         ( ) Option B : Seuil Jaune 24h        (*) Option C (12h-20h)|
+---------------------------------------------------+------------------------------------------------+
|  MATRICE DE CONFUSION RÉELLE MDF (2024–2025)      |  IMPACT BUDGÉTAIRE ET OPÉRATIONNEL (ÉTÉ SEC 2026)|
|  [56 j-feux totaux : 30 en campagne, 26 hors]     |                                                |
|  Option B (Jaune) :                               |  Taux de Couverture des Feux Réels (K06) :     |
|               Feu Réel        Aucun Feu           |  * Option B (Jaune)  : 20,0 % saison / 10,71 % an|
|  Mobilisé :    6 jours (VP)   16 jours (FP)       |  * Option A (Orange) :  0,0 % (0 VP / 1 FP)    |
|  Non Mob. :   24 j saison     194 jours (VN)      |  * Cible Option C    : > 80 % (mars–oct. 12h-20h)|
|               (50 FN annuel)                      |                                                |
|                                                   |  Coût Référence 2 GIFF (Arrêté SPV 29/09/2026) :|
|  * Option A (Orange) : 0 VP / 1 FP (0,0 %)        |  9–12 k€/j 24h (187,5–250 €/GIFF-h)            |
|  * Bilan Option C (12h-20h + IDOT-77 mars-oct.) : |  * Option B (89 j)   : 800 k€ – 1,07 M€ / saison |
|    Économie de 550–820 k€ vs Option B ;           |  * Option C (retenue): 150 – 250 k€ / saison     |
|    ROI ×10 à ×20 vs coût mégafeu (2 à 5+ M€).     |    (~38 j équiv. 24h / 712–900 GIFF-h, -79/-83 %) |
+---------------------------------------------------+------------------------------------------------+
```

---

## 4. Wireframe Écran 3 — Robustesse Temporelle & Benchmark IDF

```text
+----------------------------------------------------------------------------------------------------+
|  ÉVALUATION DE LA ROBUSTESSE ET RUPTURE 2026                [2019–2025 | Médiane 2021–2025]        |
+----------------------------------------------------------------------------------------------------+
|  HISTORIQUE K03 (ha / 1 000 ha boisés, dénominateur fixe 140 000 ha IGN) & RUPTURE JUILLET 2026    |
|                                                                                                    |
|  14,0 |                                                                           [2026 HORS BDIFF]|
|       |                                                                           [14,000 = 1960ha]|
|  0,20 |       [2020: 0,172 pic]                                                   ███              |
|  0,10 |       ███                     [2022: 0,078]                               ███              |
|  0,05 | 0,028 ███   0,041 ███   0,030 ███   0,002       0,027                     ███              |
|  0,00 +--+-----+-----+-----+-----+-----+-----+-------------------------------------+---------------+
|         2019  2020  2021  2022  2023  2024  2025                                 2026 (12-13 juil.)|
|         === Médiane 2021–2025 retenue : K03 = 0,030 ha / 1 000 ha (4,2300 ha / 140) ===            |
+---------------------------------------------------+------------------------------------------------+
|  ROBUSTESSE & CONCENTRATION (2019–2025)           |  TEST DE SENSIBILITÉ DES BASES                 |
|                                                   |                                                |
|  Médiane 21–25 (K03)  0,030 ha / 1 000 ha         |  Base Surface Boisée IGN (140 000 ha) : 0,030 ha |
|  Rupture 2026 (×463)  14,000 (1 960 ha, 48 j)     |  Base Surface Totale INSEE (592 250 ha)        |
|  Top 5 communes (K11) 69,06 % des surfaces        |  Périmètre Massif FB (12 vs 11 communes) :     |
|  Pic saisonnier       34,39 % hors juin–sept.     |  -> Conclusion : écart Reste 77 (+64,83 % vs   |
|                       (dont 38 feux en avril)     |     +61,20 %), hiérarchie 100 % stable.        |
+----------------------------------------------------------------------------------------------------+
```
