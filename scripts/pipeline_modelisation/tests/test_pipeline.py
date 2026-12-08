import pandas as pd
import pytest
from pipeline.etl import incendies, foret, meteo, annual_kpis, threshold_kpis


def fixtures():
    qa = {}
    f = incendies(pd.DataFrame({
        'id_incendie': ['a', 'b', 'c'],
        'code_insee': ['77186', '77186', '77001'],
        'date_alerte': ['2024-07-01', '2024-07-01', '2024-07-03'],
        'surface_brulee_ha': ['2,5', '0,5', '3'],
        'surface_foret_ha': ['1,5', '0,2', '1'],
    }), qa)
    b = foret(pd.DataFrame({
        'code_insee': ['77186', '77001'],
        'surface_boisee_ha': ['1000', '500'],
    }), qa)
    m = meteo(pd.DataFrame({
        'code_departement': ['77'] * 4,
        'date_validite': ['2024-07-01', '2024-07-02', '2024-07-03', '2024-07-04'],
        'niveau_danger': ['orange', 'jaune', 'vert', 'vert'],
    }), qa)
    return f, b, m, qa


def test_k03_uses_forest_area_not_total_area():
    f, b, _, q = fixtures()
    a = annual_kpis(f, b, q)
    row = a[a.code_insee.eq('77186')].iloc[0]
    assert row.nb_feux == 2
    assert row.surface_brulee_ha == pytest.approx(3.0)
    assert row.surface_foret_ha == pytest.approx(1.7)
    assert row.k03_ha_pour_1000ha_boises == pytest.approx(1.7)


def test_thresholds():
    f, _, m, q = fixtures()
    days, k = threshold_kpis(f, m, q)
    orange = k[k.seuil.eq('orange')].iloc[0]
    jaune = k[k.seuil.eq('jaune')].iloc[0]
    assert (orange.vp, orange.fn, orange.fp, orange.vn) == (1, 1, 0, 2)
    assert (jaune.vp, jaune.fn, jaune.fp, jaune.vn) == (1, 1, 1, 1)
    assert orange.k06_sensibilite_pct == 50
    assert jaune.k07_jours_mobilisation == 2


def test_duplicate_meteo_rejected():
    _, _, m, _ = fixtures()
    m = m.copy()
    m.loc[1, 'date_validite'] = m.loc[0, 'date_validite']
    with pytest.raises(ValueError):
        meteo(m.assign(niveau_danger=m['niveau_danger'].astype(str)), {})


def test_duplicate_fires_rejected():
    with pytest.raises(ValueError):
        incendies(pd.DataFrame({
            'id_incendie': ['a', 'a'],
            'code_insee': ['77186', '77186'],
            'date_alerte': ['2024-07-01', '2024-07-02'],
            'surface_brulee_ha': ['1', '2'],
            'surface_foret_ha': ['0.5', '1'],
        }), {})


def test_forest_area_cannot_exceed_total_area():
    with pytest.raises(ValueError):
        incendies(pd.DataFrame({
            'id_incendie': ['a'],
            'code_insee': ['77186'],
            'date_alerte': ['2024-07-01'],
            'surface_brulee_ha': ['1'],
            'surface_foret_ha': ['2'],
        }), {})


def test_prepare_meteo_supports_semicolon_csv(tmp_path):
    from pipeline.prepare_meteo import convert

    src = tmp_path / "mdf_2026.csv"
    out = tmp_path / "meteo.csv"
    src.write_text(
        "date;num_dep;niveau_j1;niveau_j2;nom_dep\n"
        "2026-07-10T14:50:07Z;77;3;2;Seine-et-Marne\n"
        "2026-07-10T14:50:07Z;01;1;1;Ain\n",
        encoding="utf-8",
    )
    res = convert([src], out, departement="77")
    assert len(res) == 1
    assert res.iloc[0]["date_validite"] == "2026-07-11"
    assert res.iloc[0]["niveau_danger"] == 3
