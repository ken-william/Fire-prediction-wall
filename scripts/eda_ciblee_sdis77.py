"""EDA ciblee SDIS 77, a executer depuis la racine du depot.

Usage Windows : .\\.venv\\Scripts\\python.exe scripts\\eda_ciblee_sdis77.py
Lit uniquement les tables Gold locales et produit un compte rendu Markdown.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / 'scripts/pipeline_modelisation/data/processed/gold'
OUTPUT = ROOT / 'docs/analyse/eda-ciblee-resultats.md'


def load(name):
    p = GOLD / (name + '.csv')
    if not p.exists():
        raise FileNotFoundError(f"Table absente : {p}. Verifier le calcul Gold local.")
    return pd.read_csv(p, encoding='utf-8-sig', dtype={'code_insee': 'string'})


def md_table(data, cols=None):
    if cols is not None:
        data = data.loc[:, cols]
    if data.empty:
        return '_Aucune ligne._'
    data = data.copy().fillna('ND')
    for c in data.columns:
        if pd.api.types.is_float_dtype(data[c]):
            data[c] = data[c].map(lambda v: f'{v:.4f}' if isinstance(v, (int, float)) else str(v))
    headings = list(data.columns)
    lines = ['| ' + ' | '.join(headings) + ' |', '| ' + ' | '.join(['---'] * len(headings)) + ' |']
    for _, row in data.iterrows():
        lines.append('| ' + ' | '.join(str(v).replace('|', '/') for v in row.tolist()) + ' |')
    return '\n'.join(lines)


def main():
    fires = load('fact_incendies')
    forest = load('dim_commune_foret')
    annual = load('kpi_commune_annee')
    met = load('fact_meteo_danger')
    thresholds = load('kpi_seuils')
    quality = GOLD / 'rapport_qualite.json'
    if 'surface_foret_ha' not in fires.columns or 'surface_foret_ha' not in annual.columns:
        raise ValueError('Tables Gold non corrigees : relancer le pipeline K03 sur la branche pipeline-modelisation.')
    expected = {'code_insee', 'date_alerte', 'surface_brulee_ha', 'surface_foret_ha'}
    if not expected.issubset(fires.columns):
        raise ValueError(f'Colonnes manquantes : {expected - set(fires.columns)}')

    fires['date_alerte'] = pd.to_datetime(fires['date_alerte'], errors='coerce')
    if fires['date_alerte'].isna().any():
        raise ValueError('Dates incendie invalides')
    fires['annee'] = fires['date_alerte'].dt.year
    fires['mois'] = fires['date_alerte'].dt.month
    for col in ['surface_brulee_ha', 'surface_foret_ha']:
        fires[col] = pd.to_numeric(fires[col], errors='coerce')
    forest['surface_boisee_ha'] = pd.to_numeric(forest['surface_boisee_ha'], errors='coerce')

    yearly = fires.groupby('annee', as_index=False).agg(
        nb_feux=('id_incendie', 'nunique'), surface_totale_ha=('surface_brulee_ha', 'sum'),
        surface_foret_ha=('surface_foret_ha', 'sum')).sort_values('annee')
    per_month = fires.groupby('mois', as_index=False).agg(
        nb_feux=('id_incendie', 'nunique'), surface_foret_ha=('surface_foret_ha','sum')).sort_values('mois')
    territory = fires.groupby('code_insee', as_index=False).agg(
        nb_feux=('id_incendie', 'nunique'),
        surface_totale_ha=('surface_brulee_ha', 'sum'), surface_foret_ha=('surface_foret_ha', 'sum'),
        annees_avec_feu=('annee', 'nunique'))
    territory = territory.merge(forest[['code_insee', 'surface_boisee_ha']], on='code_insee', how='left', validate='one_to_one')
    territory['k03_2021_2025'] = 1000 * territory['surface_foret_ha'] / territory['surface_boisee_ha'].where(territory['surface_boisee_ha'] > 0)

    count_top = territory.sort_values(['nb_feux','surface_foret_ha'], ascending=False).head(10)
    impact_top = territory.sort_values(['surface_foret_ha','nb_feux'], ascending=False).head(10)
    k03_top = territory.sort_values('k03_2021_2025', ascending=False).head(10)
    top5_area = impact_top.head(5)['surface_foret_ha'].sum()
    total_forest_hit = fires['surface_foret_ha'].sum()
    share_top5 = 100 * top5_area / total_forest_hit if total_forest_hit > 0 else None
    missing_forest = territory['surface_boisee_ha'].isna().sum()
    forest_too_large = (fires['surface_foret_ha'] > fires['surface_brulee_ha'] + 1e-10).sum()
    year_range = f"{yearly['annee'].min()}-{yearly['annee'].max()}"
    met['date_validite'] = pd.to_datetime(met['date_validite'], errors='coerce')
    coverage_by_year = met.groupby(met['date_validite'].dt.year, dropna=False).size().reset_index(name='jours_meteo')
    coverage_by_year.columns = ['annee', 'jours_meteo']

    lines = [
        '# EDA ciblee — Priorisation territoriale SDIS 77', '',
        '**Statut :** diagnostic descriptif sur donnees ouvertes ; pas une prediction ni un plan d\'engagement des moyens.',
        f'**Periode incendies :** {year_range}. **Meteo :** saisons observees seulement.',
        '**Source :** tables Gold locales du pipeline, calculees depuis BDIFF, IGN BD Foret et Meteo-France.', '',
        '## 1. Questions de decision',
        'Quelles communes enregistrent des feux recurrents ? Les communes avec le plus de feux sont-elles celles avec le plus de surface forestiere touchee ? Les classements changent-ils apres normalisation par la surface boisee ?', '',
        '## 2. Bilan general',
        f'- Incendies : **{fires["id_incendie"].nunique()}** ; communes avec au moins un feu : **{territory.shape[0]}**.',
        f'- Surface totale parcourue : **{fires["surface_brulee_ha"].sum():.4f} ha**.',
        f'- Surface classee « foret » dans BDIFF : **{total_forest_hit:.4f} ha**.',
        f'- Communes dans le referentiel forestier : **{len(forest)}** ; superficie boisee estimee : **{forest["surface_boisee_ha"].sum():.2f} ha**.',
        f'- Communes avec feu sans surface boisee : **{missing_forest}** ; lignes avec surface foret > surface totale : **{forest_too_large}**.', '',
        '## 3. Evolution annuelle', md_table(yearly), '',
        '## 4. Saisonnalite brute (non normalisee par le nombre de jours observables)', md_table(per_month), '',
        '## 5. Top 10 des communes par nombre de feux',
        md_table(count_top, ['code_insee','nb_feux','annees_avec_feu','surface_foret_ha']), '',
        '## 6. Top 10 des communes par surface forestiere touchee',
        md_table(impact_top, ['code_insee','nb_feux','surface_foret_ha','surface_boisee_ha']), '',
        '## 7. Top 10 des communes par K03 cumule sur la periode',
        '**Formule :** 1000 × somme des hectares classes foret parcourus / hectares boises IGN (denominateur fixe).',
        '**Attention :** K03 cumule est descriptif sur cinq ans, pas un taux annuel ni une probabilite.',
        md_table(k03_top, ['code_insee','nb_feux','surface_foret_ha','surface_boisee_ha','k03_2021_2025']), '',
        '## 8. Concentration territoriale',
        f'- Part de la surface forestiere dans les cinq communes aux surfaces les plus elevees : **{share_top5:.2f} %**.' if share_top5 is not None else '- Part top 5 : non calculable.', '',
        '## 9. Couverture meteo et indicateurs exploratoires',
        md_table(coverage_by_year), '', md_table(thresholds), '',
        'Les KPI K06 et K07 reposent uniquement sur les jours de meteo observes. Une alerte sans feu n\'est pas une « mauvaise prevision ».',
        'La meteo des forets est un indice departemental et ne permet pas de classer les communes par risque meteorologique local.', '',
        '## 10. Prudences methodologiques et decisions',
        '- BDIFF localise les evenements par commune : sans perimetre incendie, ne pas presenter le point ou la forme precise de la zone brulee.',
        '- La colonne « surface foret » est distincte de la surface totale parcourue. Les deux doivent rester visibles dans les graphiques.',
        '- Les donnees IGN (millesime et nomenclature) et les limites communales generalisees ne representent pas la superficie forestiere exacte de chaque annee.',
        '- Une commune avec un K03 eleve mais un seul petit incendie peut etre instable : confronter le taux avec le nombre d\'evenements et la recurrence.',
        '- Les scores composites, le ROI et l\'allocation des moyens ne peuvent pas etre valides sans etude metier et donnees operationnelles supplementaires.',
        '- Verifier le sens des niveaux Meteo des forets, l\'echeance J+1 et la couverture temporelle dans la documentation de la source.',
        '- Ce rapport documente une priorisation de territoires a examiner, et non une attribution automatique de moyens.', '',
        '## 11. Suite de l\'etude',
        'Verifier et enrichir les noms des communes, documenter des sources externes (enjeux humains, acces, interface habitat-foret), soumettre les indicateurs a la validation metier, puis realiser Streamlit.', ''
    ]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text('\n'.join(lines), encoding='utf-8')
    print('EDA generee :', OUTPUT.relative_to(ROOT))
    print('Communes avec feux :', territory.shape[0])
    print('K03 (top) :', k03_top[['code_insee','k03_2021_2025']].head(3).to_string(index=False))
    print('Part forestiere top 5 :', f'{share_top5:.2f} %' if share_top5 is not None else 'ND')


if __name__ == '__main__':
    main()
