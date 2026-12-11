# Spécifications des Formules DAX — Modèle Power BI (SDIS 77)

**Auteure :** Linda MAKAMTA (Responsable Data Analytics, KPIs & BI)  
**Modèle relationnel sous-jacent :** Étoile (Star Schema) alimentée par la couche Gold Parquet de Mike (`fact_incendie`, `fact_meteo`, `dim_commune`, `dim_massif`, `dim_date`).

---

## 1. Mesures Volumétriques de Base

### 1.1 Nombre Total de Feux
```dax
Total_Feux = 
COUNTROWS( fact_incendie )
```

### 1.2 Surface Brûlée Totale (en Hectares)
```dax
Surface_Brulee_Totale_ha = 
SUM( fact_incendie[surface_parcourue_ha] )
```

### 1.3 Surface Boisée du Territoire (en Milliers d'Hectares)
```dax
Surface_Boisee_IGN_1000ha = 
SUM( dim_commune[surface_boisee_ha] ) / 1000
```

---

## 2. Indicateurs Clés de Performance (KPIs)

### 2.1 KPI de Décision — Surface Brûlée pour 1 000 ha Boisés
```dax
KPI_Surface_Brulee_p1000ha = 
DIVIDE(
    [Surface_Brulee_Totale_ha],
    [Surface_Boisee_IGN_1000ha],
    BLANK()
)
```

### 2.2 Médiane Quinquennale du KPI (Estimateur Robuste hors Aléa Extrême)
```dax
Mediane_KPI_Quinquennale = 
MEDIANX(
    VALUES( dim_date[annee] ),
    [KPI_Surface_Brulee_p1000ha]
)
```

### 2.3 Part des Feux Contenus sous 1 Hectare (Proxy Efficacité Attaque Initiale)
```dax
Part_Feux_Inf_1ha = 
VAR Nb_Feux_Petits = 
    CALCULATE(
        [Total_Feux],
        fact_incendie[surface_parcourue_ha] < 1.0
    )
RETURN
DIVIDE(
    Nb_Feux_Petits,
    [Total_Feux],
    0
)
```

---

## 3. Mesures d'Arbitrage des Seuils de Vigilance (Météo des Forêts)

> **Note relationnelle :** `fact_incendie` et `fact_meteo` sont liées à `dim_date` en cardinalité `N:1` sur la date de validité (`J+1` pour `fact_meteo`, `date_alerte` pour `fact_incendie`). Les mesures ci-dessous alignent explicitement numérateur et dénominateur via `INTERSECT`, `EXCEPT` et `COUNTROWS` afin d'éviter toute erreur de contexte ou appel `RELATED()` invalide sur une relation `1:N`.

### 3.1 Taux de Couverture au Seuil Jaune (K06 — Niveau >= 2)
```dax
Taux_Couverture_Seuil_Jaune = 
VAR Dates_Feu = 
    VALUES( fact_incendie[date_alerte] )
VAR Dates_Meteo_Disponibles = 
    VALUES( fact_meteo[date] )
VAR Dates_Seuil_Jaune = 
    CALCULATETABLE(
        VALUES( fact_meteo[date] ),
        fact_meteo[niveau_danger_num] >= 2
    )
VAR Jours_Feu_Couverts = 
    COUNTROWS( INTERSECT( Dates_Feu, Dates_Seuil_Jaune ) )
VAR Total_Jours_Feu_En_Campagne = 
    COUNTROWS( INTERSECT( Dates_Feu, Dates_Meteo_Disponibles ) )
RETURN
DIVIDE( Jours_Feu_Couverts, Total_Jours_Feu_En_Campagne, 0 )
```
*Lecture de référence (2024–2025) : `6 / 30 = 20,00 %` en campagne MDF (`6 / 56 = 10,71 %` sur l'année complète en remplaçant le dénominateur par `COUNTROWS( Dates_Feu )`).*

### 3.2 Taux de Couverture au Seuil Orange (K06 — Niveau >= 3)
```dax
Taux_Couverture_Seuil_Orange = 
VAR Dates_Feu = 
    VALUES( fact_incendie[date_alerte] )
VAR Dates_Meteo_Disponibles = 
    VALUES( fact_meteo[date] )
VAR Dates_Seuil_Orange = 
    CALCULATETABLE(
        VALUES( fact_meteo[date] ),
        fact_meteo[niveau_danger_num] >= 3
    )
VAR Jours_Feu_Couverts = 
    COUNTROWS( INTERSECT( Dates_Feu, Dates_Seuil_Orange ) )
VAR Total_Jours_Feu_En_Campagne = 
    COUNTROWS( INTERSECT( Dates_Feu, Dates_Meteo_Disponibles ) )
RETURN
DIVIDE( Jours_Feu_Couverts, Total_Jours_Feu_En_Campagne, 0 )
```
*Lecture de référence (2024–2025) : `0 / 30 = 0,00 %` en campagne (`0 / 56 = 0,00 %` annuel).*

### 3.3 Journées de Mobilisation Totales et Sans Feu (VP + FP et Faux Positifs)
```dax
Jours_Mobilises_Total = 
VAR Seuil_Selectionne = SELECTEDVALUE( Param_Seuil[Valeur], 2 ) -- 2 = Jaune par défaut
VAR Dates_Mobilisees = 
    CALCULATETABLE(
        VALUES( fact_meteo[date] ),
        fact_meteo[niveau_danger_num] >= Seuil_Selectionne
    )
RETURN
COUNTROWS( Dates_Mobilisees )
```

```dax
Jours_Mobilises_Sans_Feu = 
VAR Seuil_Selectionne = SELECTEDVALUE( Param_Seuil[Valeur], 2 ) -- 2 = Jaune par défaut
VAR Dates_Mobilisees = 
    CALCULATETABLE(
        VALUES( fact_meteo[date] ),
        fact_meteo[niveau_danger_num] >= Seuil_Selectionne
    )
VAR Dates_Avec_Feu = 
    VALUES( fact_incendie[date_alerte] )
RETURN
COUNTROWS( EXCEPT( Dates_Mobilisees, Dates_Avec_Feu ) )
```

### 3.4 Simulation du Coût Budgétaire d'Astreinte (en k€)
```dax
Cout_Simulation_Astreinte_kEUR = 
-- Facture TOUTES les journées mobilisées (VP + FP via [Jours_Mobilises_Total])
-- Barème Arrêté SPV du 29/09/2026 + soutien CCF/CODIS : 187,5 à 250 €/GIFF-h (médian 0.21875 k€/GIFF-h),
-- soit 9 à 12 k€/j 24h pour 2 GIFF (4,5–6 k€/GIFF/24h).
VAR Nb_GIFF = SELECTEDVALUE( Param_Dispositif[Nb_GIFF], 2 )
VAR Duree_Heures = SELECTEDVALUE( Param_Dispositif[Duree_Heures], 24 ) -- 24h (Option A/B) ou 8h (Option C 12h-20h)
VAR Cout_Horaire_GIFF_kEUR = 0.21875
RETURN
[Jours_Mobilises_Total] * Nb_GIFF * Duree_Heures * Cout_Horaire_GIFF_kEUR
```
