from __future__ import annotations
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

COLS = {
    'incendies': ['id_incendie','code_insee','date_alerte','surface_brulee_ha'],
    'foret': ['code_insee','surface_boisee_ha'],
    'meteo': ['code_departement','date_validite','niveau_danger'],
}
LEVELS = {'vert':1,'jaune':2,'orange':3,'rouge':4,'1':1,'2':2,'3':3,'4':4}

def read_csv(path: Path, kind: str) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"{kind} : fichier absent : {path}")
    # auto-détecte virgule/point-virgule; UTF-8 BOM ou Windows latin-1
    try:
        d = pd.read_csv(path, sep=None, engine='python', dtype=str, encoding='utf-8-sig')
    except UnicodeDecodeError:
        d = pd.read_csv(path, sep=None, engine='python', dtype=str, encoding='cp1252')
    d.columns = d.columns.str.strip()
    missing = set(COLS[kind])-set(d.columns)
    if missing:
        raise ValueError(f"{kind}: colonnes absentes {sorted(missing)} ; colonnes lues : {list(d.columns)}. Voir config/colonnes.md")
    return d

def number(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype('string').str.strip().str.replace(' ', '', regex=False).str.replace(',', '.', regex=False), errors='coerce')

def normalize_code(s: pd.Series) -> pd.Series:
    x = s.astype('string').str.strip().str.replace(r'\.0$', '', regex=True).str.zfill(5)
    return x.where(x.str.fullmatch(r'\d{5}', na=False))

def incendies(raw: pd.DataFrame, qa: dict) -> pd.DataFrame:
    d = raw.copy()
    qa['incendies_brut'] = len(d)
    d['code_insee'] = normalize_code(d['code_insee'])
    d['date_alerte'] = pd.to_datetime(d['date_alerte'], errors='coerce', dayfirst=True).dt.normalize()
    d['surface_brulee_ha'] = number(d['surface_brulee_ha'])
    d['id_incendie'] = d['id_incendie'].astype('string').str.strip()
    d.loc[d['surface_brulee_ha'] < 0, 'surface_brulee_ha'] = float('nan')
    qa['incendies_ids_vides'] = int(d['id_incendie'].isna().sum() + d['id_incendie'].eq('').sum())
    qa['incendies_ids_dupliques'] = int(d['id_incendie'].duplicated(keep=False).sum())
    qa['incendies_sans_surface'] = int(d['surface_brulee_ha'].isna().sum())
    qa['incendies_dates_invalides'] = int(d['date_alerte'].isna().sum())
    qa['incendies_codes_invalides'] = int(d['code_insee'].isna().sum())
    if qa['incendies_ids_dupliques'] or qa['incendies_ids_vides']:
        raise ValueError('Identifiants incendie dupliqués/vides : correction en amont requise, aucune suppression arbitraire.')
    if qa['incendies_dates_invalides'] or qa['incendies_codes_invalides']:
        raise ValueError('Dates ou codes INSEE invalides : corriger les sources.')
    d = d[d['code_insee'].str.startswith('77')].copy()
    d['annee'] = d['date_alerte'].dt.year
    qa['incendies_77'] = len(d)
    return d

def foret(raw: pd.DataFrame, qa: dict) -> pd.DataFrame:
    d = raw.copy()
    qa['foret_brut'] = len(d)
    d['code_insee'] = normalize_code(d['code_insee'])
    d['surface_boisee_ha'] = number(d['surface_boisee_ha'])
    if d['code_insee'].isna().any() or d['code_insee'].duplicated().any():
        raise ValueError('Forêt : codes communes manquants ou dupliqués; attendu une ligne par commune.')
    if d['surface_boisee_ha'].isna().any() or (d['surface_boisee_ha'] < 0).any():
        raise ValueError('Forêt : surfaces absentes/négatives; fournir une superficie mesurée par commune.')
    d = d[d['code_insee'].str.startswith('77')].copy()
    qa['foret_communes_77'] = len(d)
    return d

def meteo(raw: pd.DataFrame, qa: dict) -> pd.DataFrame:
    d = raw.copy()
    qa['meteo_brut'] = len(d)
    d['code_departement'] = d['code_departement'].astype('string').str.strip().str.zfill(2)
    d['date_validite'] = pd.to_datetime(d['date_validite'], errors='coerce', dayfirst=True).dt.normalize()
    d['niveau_danger'] = d['niveau_danger'].astype('string').str.lower().str.strip().map(LEVELS).astype('Int64')
    d = d[d['code_departement'] == '77'].copy()
    qa['meteo_jours_77'] = len(d)
    if d['date_validite'].isna().any() or d['niveau_danger'].isna().any():
        raise ValueError('Météo : date ou niveau invalide dans le périmètre 77.')
    if d.duplicated(['code_departement','date_validite']).any():
        raise ValueError('Météo : plusieurs prévisions pour une même journée. Choisir et documenter une seule échéance J+1 ou J+2 en amont.')
    return d

def annual_kpis(fires: pd.DataFrame, forest: pd.DataFrame, qa: dict) -> pd.DataFrame:
    missing = sorted(set(fires['code_insee']) - set(forest['code_insee']))
    qa['communes_incendies_sans_foret'] = missing
    # ne jamais prétendre qu'un dénominateur manquant est zéro
    agg = fires.groupby(['annee','code_insee'], as_index=False).agg(
        nb_feux=('id_incendie','nunique'), surface_brulee_ha=('surface_brulee_ha','sum'),
        nb_surfaces_connues=('surface_brulee_ha','count'))
    agg.loc[agg['nb_surfaces_connues'].eq(0),'surface_brulee_ha'] = float('nan')
    agg = agg.merge(forest[['code_insee','surface_boisee_ha']], on='code_insee', how='left', validate='many_to_one')
    agg['k03_ha_pour_1000ha_boises'] = (agg['surface_brulee_ha'] / agg['surface_boisee_ha'].where(agg['surface_boisee_ha'].gt(0))) * 1000
    qa['k03_indisponibles'] = int(agg['k03_ha_pour_1000ha_boises'].isna().sum())
    return agg

def threshold_kpis(fires: pd.DataFrame, met: pd.DataFrame, qa: dict) -> tuple[pd.DataFrame,pd.DataFrame]:
    fire_days = fires[['date_alerte']].drop_duplicates().assign(feu=True)
    # LEFT depuis les jours météo : ne pas considérer absence météo comme absence de danger
    daily = met[['date_validite','niveau_danger']].merge(fire_days, left_on='date_validite',right_on='date_alerte',how='left',validate='one_to_one')
    daily['feu'] = daily['feu'].eq(True)
    daily = daily.drop(columns='date_alerte').sort_values('date_validite')
    qa['jours_avec_feu_sans_meteo'] = int((~fire_days['date_alerte'].isin(met['date_validite'])).sum())
    rows=[]
    for threshold,label in [(2,'jaune'),(3,'orange')]:
        alert = daily['niveau_danger'].ge(threshold)
        fire = daily['feu']
        vp = int((alert & fire).sum()); fn = int((~alert & fire).sum())
        fp = int((alert & ~fire).sum()); vn = int((~alert & ~fire).sum())
        rows.append({'seuil':label,'vp':vp,'fp':fp,'fn':fn,'vn':vn,
                     'k06_sensibilite_pct': round(vp/(vp+fn)*100,2) if vp+fn else None,
                     'k07_jours_mobilisation':int(alert.sum()),'jours_meteo_observables':len(daily)})
    return daily,pd.DataFrame(rows)

def save(d: pd.DataFrame, root: Path, name: str) -> None:
    (root/'gold').mkdir(parents=True,exist_ok=True)
    try:
        d.to_parquet(root/'gold'/f'{name}.parquet',index=False)
    except ImportError:
        # CSV reste exporté ; installer pyarrow pour activer Parquet.
        print(f'AVERTISSEMENT : pyarrow absent, export Parquet ignoré pour {name}.')
    d.to_csv(root/'gold'/f'{name}.csv', index=False, encoding='utf-8-sig')

def run(root: Path, fires_file: Path, forest_file: Path, weather_file: Path) -> dict:
    qa={'timestamp_utc': datetime.now(timezone.utc).isoformat(), 'input_files':{'incendies':str(fires_file),'foret':str(forest_file),'meteo':str(weather_file)}}
    raw={x:read_csv(path,x) for x,path in [('incendies',fires_file),('foret',forest_file),('meteo',weather_file)]}
    fires=incendies(raw['incendies'],qa)
    forest=foret(raw['foret'],qa)
    weather=meteo(raw['meteo'],qa)
    annual=annual_kpis(fires,forest,qa)
    daily,threshold=threshold_kpis(fires,weather,qa)
    # Export atomique au sens métier : écrit uniquement une fois les validations majeures passées
    for name,d in [('fact_incendies',fires),('dim_commune_foret',forest),('fact_meteo_danger',weather),('kpi_commune_annee',annual),('jointure_meteo_feu_jour',daily),('kpi_seuils',threshold)]:
        save(d,root,name)
    (root/'gold'/'rapport_qualite.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
    return qa

def main():
    p=argparse.ArgumentParser(description='Construire les tables Gold SDIS77, à partir de trois CSV harmonisés')
    p.add_argument('--incendies', type=Path,required=True)
    p.add_argument('--foret',type=Path,required=True)
    p.add_argument('--meteo',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path('data/processed'))
    a=p.parse_args()
    result=run(a.output,a.incendies,a.foret,a.meteo)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
