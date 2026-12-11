"""Calcul optionnel des surfaces boisées par commune (IGN BD Forêt + contours communes).
Les entrées doivent être des fichiers géographiques téléchargés avec licence vérifiée.
"""
from __future__ import annotations
import argparse
from pathlib import Path

def compute(forest_path:Path, communes_path:Path, output:Path, commune_col:str='code_insee'):
    try:
        import geopandas as gpd
    except ImportError as exc:
        raise RuntimeError('Installer la dépendance optionnelle : pip install geopandas pyogrio') from exc
    forest=gpd.read_file(forest_path)
    communes=gpd.read_file(communes_path)
    if commune_col not in communes.columns:
        raise ValueError(f'Colonne {commune_col} absente des communes : {list(communes.columns)}')
    if forest.crs is None or communes.crs is None:
        raise ValueError('CRS source absent : la surface ne peut pas être calculée de façon fiable.')
    forest=forest.to_crs('EPSG:2154')
    communes=communes.to_crs('EPSG:2154')
    communes[commune_col]=communes[commune_col].astype('string').str.strip().str.zfill(5)
    communes=communes[communes[commune_col].str.startswith('77')]
    if communes[commune_col].duplicated().any():
        raise ValueError('Codes INSEE dupliqués : dissoudre les géométries avant intersection.')
    forest=forest[forest.geometry.notna() & ~forest.geometry.is_empty]
    communes=communes[communes.geometry.notna() & ~communes.geometry.is_empty]
    if communes.empty or forest.empty: raise ValueError('Une couche géographique est vide.')
    # Union préalable évite le double comptage si les polygones forêt se chevauchent
    union=forest.geometry.union_all()
    clipped=communes[[commune_col,'geometry']].copy()
    clipped['surface_boisee_ha'] = clipped.geometry.intersection(union).area / 10000
    out=clipped[[commune_col,'surface_boisee_ha']].rename(columns={commune_col:'code_insee'})
    output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output,index=False,encoding='utf-8-sig')
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--foret-geo',type=Path,required=True)
    p.add_argument('--communes-geo',type=Path,required=True)
    p.add_argument('--code-col',default='code_insee')
    p.add_argument('--output',type=Path,default=Path('data/raw/foret_communes.csv'))
    a=p.parse_args()
    result=compute(a.foret_geo,a.communes_geo,a.output,a.code_col)
    print(f'{len(result)} communes, fichier : {a.output}')
if __name__=='__main__':main()
