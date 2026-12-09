"""SDIS 77 — FireWatcher · Centre de Commandement Géospatial & Observatoire (V4).

Lancer depuis la racine du dépôt :
  streamlit run scripts/app_sdis77.py

Alimenté dynamiquement par le pipeline Gold de Linda (fact_incendies.csv avec
date_heure_alerte, dim_commune_foret.csv, fact_meteo_danger.csv, kpi_seuils.csv)
et enrichi par les données complémentaires (INSEE 2023, Arrêté 2026, BD TOPO WUI,
Mégafeu juillet 2026, Pyronear 77-91-78, barème SPV sept. 2026).
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "scripts/pipeline_modelisation/data/processed/gold"
RAW = ROOT / "scripts/pipeline_modelisation/data/raw"
DOCS = ROOT / "docs/analyse"

SOURCES = {
    "incendies": GOLD / "fact_incendies.csv",
    "foret": GOLD / "dim_commune_foret.csv",
    "meteo": GOLD / "fact_meteo_danger.csv",
    "seuils": GOLD / "kpi_seuils.csv",
    "insee": DOCS / "classement-communes-insee.csv",
    "wui": DOCS / "interface-habitat-foret-communes.csv",
}

FONT_MASSIF_12 = {
    "77186", "77333", "77339", "77485", "77244", "77006",
    "77312", "77520", "77386", "77014", "77001", "77442",
}

STRATEGIC_POINTS = pd.DataFrame([
    {"nom": "Trois-Pignons / Faisanderie (Mégafeu Juil. 2026 · 1 960 ha)", "lat": 48.374, "lon": 2.556, "type": "Rupture 2026", "taille": 26},
    {"nom": "Tour Pyronear — Fontainebleau (détection avril 2026 -20 min)", "lat": 48.409, "lon": 2.695, "type": "Capteur Pyronear", "taille": 15},
    {"nom": "Tour Pyronear projetée — Massif de Crécy (Vague 1 S3)", "lat": 48.842, "lon": 2.912, "type": "Extension Vague 1", "taille": 13},
    {"nom": "Tour Pyronear projetée — Massif de Villefermoy (Vague 1 S3)", "lat": 48.555, "lon": 2.968, "type": "Extension Vague 1", "taille": 13},
    {"nom": "Pacte Moissons Sûres — Plaine de la Brie (S4)", "lat": 48.635, "lon": 3.120, "type": "Bassin Agricole", "taille": 14},
])

MONTHS = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin",
    7: "Juillet", 8: "Août", 9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre",
}
SEASONS = {
    12: "Hiver", 1: "Hiver", 2: "Hiver",
    3: "Printemps", 4: "Printemps", 5: "Printemps",
    6: "Été", 7: "Été", 8: "Été",
    9: "Automne", 10: "Automne", 11: "Automne",
}
SEASON_ORDER = ["Hiver", "Printemps", "Été", "Automne"]

# Dark Geospatial Command Center Palette
BG_DARK = "#070B12"
CARD_BG = "#0F172A"
BORDER_COLOR = "#1E293B"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT_CYAN = "#06B6D4"
ACCENT_EMERALD = "#10B981"
ACCENT_AMBER = "#F59E0B"
ACCENT_RED = "#EF4444"
HEAT_SCALE = ["#0F172A", "#1E3A5F", "#0284C7", "#F59E0B", "#EF4444", "#B91C1C"]

st.set_page_config(
    page_title="FireWatcher · SDIS 77 Command Center",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(f"""
<style>
  .stApp {{
    background: {BG_DARK};
    color: {TEXT_PRIMARY};
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  }}
  section[data-testid="stSidebar"] {{
    background: #0A0F1A;
    border-right: 1px solid {BORDER_COLOR};
  }}
  section[data-testid="stSidebar"] * {{
    color: {TEXT_PRIMARY};
  }}
  h1, h2, h3, h4 {{
    color: {TEXT_PRIMARY} !important;
    letter-spacing: -0.02em;
  }}
  .block-container {{
    padding-top: 1.4rem;
    padding-bottom: 2rem;
    max-width: 1540px;
  }}
  .topbar {{
    background: linear-gradient(90deg, #0F172A 0%, #111C33 100%);
    border: 1px solid {BORDER_COLOR};
    border-radius: 14px;
    padding: 16px 22px;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
  }}
  .topbar-title {{
    font-size: 1.35rem;
    font-weight: 700;
    color: {TEXT_PRIMARY};
    margin: 0;
  }}
  .topbar-sub {{
    font-size: 0.84rem;
    color: {TEXT_MUTED};
    margin: 2px 0 0 0;
  }}
  .badge-pill {{
    display: inline-block;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    border: 1px solid {BORDER_COLOR};
    background: #09101D;
    color: {ACCENT_CYAN};
    margin-left: 6px;
  }}
  .kpi-card {{
    background: {CARD_BG};
    border: 1px solid {BORDER_COLOR};
    border-radius: 12px;
    padding: 14px 16px;
    height: 100%;
  }}
  .kpi-label {{
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: {TEXT_MUTED};
    margin-bottom: 6px;
  }}
  .kpi-val {{
    font-size: 1.65rem;
    font-weight: 700;
    color: {TEXT_PRIMARY};
    line-height: 1.15;
  }}
  .kpi-delta {{
    font-size: 0.78rem;
    margin-top: 6px;
    font-weight: 500;
  }}
  .panel-card {{
    background: {CARD_BG};
    border: 1px solid {BORDER_COLOR};
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 12px;
  }}
  .alert-item {{
    border-left: 3px solid {ACCENT_RED};
    background: #131C2E;
    padding: 10px 12px;
    border-radius: 0 8px 8px 0;
    margin-bottom: 8px;
    font-size: 0.84rem;
  }}
  .alert-item.amber {{ border-left-color: {ACCENT_AMBER}; }}
  .alert-item.cyan {{ border-left-color: {ACCENT_CYAN}; }}
  .alert-item.emerald {{ border-left-color: {ACCENT_EMERALD}; }}
  [data-testid="stMetric"] {{
    background: {CARD_BG};
    border: 1px solid {BORDER_COLOR};
    border-radius: 12px;
    padding: 14px 16px;
  }}
  [data-testid="stMetricLabel"] {{ color: {TEXT_MUTED} !important; }}
  [data-testid="stMetricValue"] {{ color: {TEXT_PRIMARY} !important; }}
  .stDataFrame {{ border: 1px solid {BORDER_COLOR}; border-radius: 10px; }}
</style>
""", unsafe_allow_html=True)


def fail(message: str) -> None:
    st.error(message)
    st.stop()


@st.cache_data(show_spinner=False)
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig", dtype={"code_insee": "string"})


@st.cache_data(show_spinner=False)
def map_geojson(path: str) -> dict:
    import geopandas as gpd
    gdf = gpd.read_file(path)
    key = "code_insee" if "code_insee" in gdf else "code"
    gdf["code_insee"] = gdf[key].astype("string").str.zfill(5)
    gdf = gdf[gdf["code_insee"].str.startswith("77", na=False)].to_crs(4326)
    gdf["geometry"] = gdf.geometry.simplify(0.0007, preserve_topology=True)
    return json.loads(gdf[["code_insee", "geometry"]].to_json())


def dark_graph(fig: go.Figure, key: str, height: int = 340) -> None:
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=46, b=42),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Arial, sans-serif", size=12, color=TEXT_PRIMARY),
        title_font=dict(size=15, color=TEXT_PRIMARY),
        hoverlabel=dict(bgcolor="#0F172A", font_color=TEXT_PRIMARY, bordercolor=BORDER_COLOR),
        legend=dict(orientation="h", yanchor="top", y=-0.12, x=0, font=dict(color=TEXT_MUTED)),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, color=TEXT_MUTED)
    fig.update_yaxes(gridcolor="#1E293B", zeroline=False, color=TEXT_MUTED)
    st.plotly_chart(fig, use_container_width=True, key=key, config={"displaylogo": False})


def numcol(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    for c in columns:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def kpi_card(title: str, value: str, delta: str, color: str = ACCENT_CYAN) -> str:
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{title}</div>'
        f'<div class="kpi-val">{value}</div>'
        f'<div class="kpi-delta" style="color:{color};">{delta}</div>'
        f'</div>'
    )


# ---------------------------------------------------------------------------
# 1. Chargement des données Gold (Pipeline Linda) + Enrichissements
# ---------------------------------------------------------------------------
for req_key in ["incendies", "foret"]:
    if not SOURCES[req_key].exists():
        fail(
            f"Table Gold absente : `{SOURCES[req_key].relative_to(ROOT)}`. "
            "Exécutez d'abord le pipeline dans `scripts/pipeline_modelisation`."
        )

fires = load_csv(SOURCES["incendies"]).copy()
forests = load_csv(SOURCES["foret"]).copy()
meteo = load_csv(SOURCES["meteo"]).copy() if SOURCES["meteo"].exists() else None
seuils = load_csv(SOURCES["seuils"]).copy() if SOURCES["seuils"].exists() else None
insee_df = load_csv(SOURCES["insee"]).copy() if SOURCES["insee"].exists() else pd.DataFrame()
wui_df = load_csv(SOURCES["wui"]).copy() if SOURCES["wui"].exists() else pd.DataFrame()

fires["code_insee"] = fires["code_insee"].astype("string").str.zfill(5)
fires["date_alerte"] = pd.to_datetime(fires["date_alerte"], errors="coerce")
if fires["date_alerte"].isna().any():
    fail("Dates invalides dans fact_incendies.csv.")
fires = numcol(fires, ["surface_brulee_ha", "surface_foret_ha"])
fires["annee"] = fires["date_alerte"].dt.year.astype(int)
fires["mois"] = fires["date_alerte"].dt.month.astype(int)
fires["saison"] = fires["mois"].map(SEASONS)
fires["jour_semaine"] = fires["date_alerte"].dt.dayofweek
fires["zone_77"] = np.where(fires["code_insee"].isin(FONT_MASSIF_12), "Massif Fontainebleau (12)", "Reste du 77")

if "date_heure_alerte" in fires.columns:
    fires["date_heure_alerte"] = pd.to_datetime(fires["date_heure_alerte"], errors="coerce")
    fires["heure"] = fires["date_heure_alerte"].dt.hour
else:
    fires["heure"] = np.nan

# Socle territorial unifié sur les 507 communes forestières + INSEE + WUI
forests["code_insee"] = forests["code_insee"].astype("string").str.zfill(5)
forests = numcol(forests, ["surface_boisee_ha"]).drop_duplicates("code_insee")
territories = forests[["code_insee", "surface_boisee_ha"]].copy()

if not insee_df.empty:
    insee_df["code_insee"] = insee_df["code_insee"].astype("string").str.zfill(5)
    insee_cols = [c for c in ["code_insee", "commune", "population_municipale_2023", "massif_classe_2026"] if c in insee_df.columns]
    territories = territories.merge(insee_df[insee_cols].drop_duplicates("code_insee"), on="code_insee", how="left")

if not wui_df.empty:
    wui_df["code_insee"] = wui_df["code_insee"].astype("string").str.zfill(5)
    wui_cols = ["code_insee", "nom_officiel", "nb_residentiels", "nb_batiments"] + [
        c for c in wui_df.columns if c.startswith("nb_residentiels_proches_") or c.startswith("part_residentiels_")
    ]
    wui_cols = [c for c in wui_cols if c in wui_df.columns]
    territories = territories.merge(wui_df[wui_cols].drop_duplicates("code_insee"), on="code_insee", how="left")

if "nom_officiel" not in territories.columns:
    territories["nom_officiel"] = territories.get("commune", territories["code_insee"])
else:
    territories["nom_officiel"] = territories["nom_officiel"].fillna(territories.get("commune", territories["code_insee"]))
territories["nom_officiel"] = territories["nom_officiel"].fillna(territories["code_insee"]).astype(str)
if "massif_classe_2026" not in territories.columns:
    territories["massif_classe_2026"] = False
territories["massif_classe_2026"] = territories["massif_classe_2026"].astype(str).str.lower().eq("true")
territories = numcol(
    territories,
    ["population_municipale_2023", "nb_residentiels", "nb_batiments"]
    + [f"nb_residentiels_proches_{d}m" for d in [50, 100, 200]]
    + [f"part_residentiels_{d}m_pct" for d in [50, 100, 200]],
)

years = sorted(fires["annee"].unique().tolist())
min_date = fires["date_alerte"].min().date()
max_date = fires["date_alerte"].max().date()

# ---------------------------------------------------------------------------
# 2. Sidebar Navigation & Filtres Globaux
# ---------------------------------------------------------------------------
def reset_filters() -> None:
    st.session_state["filter_communes"] = []
    st.session_state["filter_years"] = years[:]
    st.session_state["filter_months"] = []
    st.session_state["filter_seasons"] = []
    st.session_state["filter_dates"] = (min_date, max_date)
    st.session_state["filter_distance"] = 100


with st.sidebar:
    st.markdown("### 🔥 FIREWATCHER · SDIS 77")
    st.caption("Commandement Géospatial · Saison Feux 2027")
    page = st.radio(
        "Navigation",
        [
            "Vue d'ensemble",
            "Carte interactive & WUI",
            "Météo, Seuils & Option C",
            "Données de base vs Enrichissements",
            "ROI CASDIS & Solutions",
        ],
        index=0,
    )
    st.divider()
    st.markdown("#### Filtres globaux")
    fire_communes = sorted(
        territories.loc[territories["code_insee"].isin(fires["code_insee"].unique()), "nom_officiel"].unique().tolist()
    )
    selected_communes = st.multiselect("Communes (64 incendiées)", fire_communes, default=[], placeholder="Toutes les communes", key="filter_communes")
    selected_years = st.multiselect("Années BDIFF", years, default=years, key="filter_years")
    selected_months = st.multiselect("Mois", list(MONTHS), default=[], format_func=lambda x: MONTHS[x], placeholder="Tous les mois", key="filter_months")
    selected_seasons = st.multiselect("Saisons", SEASON_ORDER, default=[], placeholder="Toutes les saisons", key="filter_seasons")
    date_range = st.date_input("Plage de dates", value=(min_date, max_date), min_value=min_date, max_value=max_date, format="DD/MM/YYYY", key="filter_dates")
    distance = st.select_slider("Distance WUI (BD TOPO)", options=[50, 100, 200], value=100, format_func=lambda x: f"{x} m", key="filter_distance")
    st.button("Réinitialiser les filtres", use_container_width=True, on_click=reset_filters)
    st.divider()
    st.caption("Pipeline Gold : BDIFF 2019–2025 · BD Forêt V2 · Météo 2024–2026 · INSEE 2023")

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start, end = date_range
elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
    start, end = date_range[0], max_date
else:
    start, end = min_date, max_date
if start > end:
    fail("La date de début doit précéder la date de fin.")

codes = set(
    territories["code_insee"]
    if not selected_communes
    else territories.loc[territories["nom_officiel"].isin(selected_communes), "code_insee"]
)
filtered = fires.loc[
    fires["code_insee"].isin(codes)
    & fires["annee"].isin(selected_years)
    & fires["date_alerte"].dt.date.ge(start)
    & fires["date_alerte"].dt.date.le(end)
].copy()
if selected_months:
    filtered = filtered[filtered["mois"].isin(selected_months)]
if selected_seasons:
    filtered = filtered[filtered["saison"].isin(selected_seasons)]

by_commune = filtered.groupby("code_insee", as_index=False).agg(
    nb_feux=("id_incendie", "nunique"),
    surface_totale_ha=("surface_brulee_ha", "sum"),
    surface_foret_ha=("surface_foret_ha", "sum"),
    annees_actives=("annee", "nunique"),
)
view_terr = territories.loc[territories["code_insee"].isin(codes)].merge(by_commune, on="code_insee", how="left")
for c in ["nb_feux", "surface_totale_ha", "surface_foret_ha", "annees_actives"]:
    view_terr[c] = view_terr[c].fillna(0)
view_terr["k03_filtre"] = np.where(view_terr["surface_boisee_ha"].gt(0), 1000.0 * view_terr["surface_foret_ha"] / view_terr["surface_boisee_ha"], np.nan)
view_terr["pct_residentiel"] = view_terr.get(f"part_residentiels_{distance}m_pct", pd.Series(np.nan, index=view_terr.index))
view_terr["nb_residentiel_proche"] = view_terr.get(f"nb_residentiels_proches_{distance}m", pd.Series(np.nan, index=view_terr.index))

# ---------------------------------------------------------------------------
# 3. Top Header Bar
# ---------------------------------------------------------------------------
n_feux = int(filtered["id_incendie"].nunique())
n_comm = int(filtered["code_insee"].nunique())
surf_tot = float(filtered["surface_brulee_ha"].sum())
surf_for = float(filtered["surface_foret_ha"].sum())
k09_pct = 100.0 * float((filtered["surface_brulee_ha"] < 1.0).mean()) if n_feux else 0.0
h12_20_pct = 100.0 * float(((filtered["heure"] >= 12) & (filtered["heure"] <= 19)).mean()) if filtered["heure"].notna().any() else 0.0

st.markdown(f"""
<div class="topbar">
  <div>
    <div class="topbar-title">🔥 FIREWATCHER · Observatoire Géospatial & Décisionnel SDIS 77</div>
    <div class="topbar-sub">Seine-et-Marne (507 communes · >140 000 ha boisés) · Pipeline Gold Linda + Enrichissements Groupe 8</div>
  </div>
  <div>
    <span class="badge-pill">BDIFF 2019–2025 ({len(fires)} feux)</span>
    <span class="badge-pill">Météo 2024–2026 ({len(meteo) if meteo is not None else 0} j)</span>
    <span class="badge-pill" style="color:{ACCENT_EMERALD};">Option C · 150–250 k€/saison</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# VUE 1 : VUE D'ENSEMBLE (Style Command Center)
# ---------------------------------------------------------------------------
if page == "Vue d'ensemble":
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.markdown(kpi_card("Incendies (filtrés)", f"{n_feux}", f"{n_comm} communes touchées", ACCENT_CYAN), unsafe_allow_html=True)
    c2.markdown(kpi_card("Surface parcourue", f"{surf_tot:.2f} ha", f"dont {surf_for:.2f} ha forêt", ACCENT_AMBER), unsafe_allow_html=True)
    c3.markdown(kpi_card("K09 (< 1 ha)", f"{k09_pct:.1f} %", "Cible 2027 : ≥ 95 % (TCI_10 ≥ 85 %)", ACCENT_EMERALD), unsafe_allow_html=True)
    c4.markdown(kpi_card("Fenêtre 12h–20h", f"{h12_20_pct:.1f} %", "90,25 % des surfaces sur 2019–2025", ACCENT_CYAN), unsafe_allow_html=True)
    c5.markdown(kpi_card("Rupture Juil. 2026", "1 960 ha", "37× les 7 ans BDIFF (Trois-Pignons)", ACCENT_RED), unsafe_allow_html=True)
    c6.markdown(kpi_card("Arbitrage Option C", "150–250 k€", "-79 à -83 % heures-GIFF vs Option B", ACCENT_EMERALD), unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    col_map, col_alerts = st.columns([2.1, 1], gap="medium")

    with col_map:
        paths = list(RAW.rglob("communes-50m.geojson"))
        if paths:
            geojson = map_geojson(str(paths[0]))
            fig_map = px.choropleth_map(
                view_terr,
                geojson=geojson,
                locations="code_insee",
                featureidkey="properties.code_insee",
                color="nb_feux",
                hover_name="nom_officiel",
                hover_data={"code_insee": True, "nb_feux": True, "surface_foret_ha": ":.3f", "k03_filtre": ":.3f"},
                color_continuous_scale=HEAT_SCALE,
                map_style="carto-darkmatter",
                center={"lat": 48.56, "lon": 2.79},
                zoom=8.1,
                opacity=0.82,
                title="Carte tactique des incendies BDIFF & points stratégiques (77)",
            )
            fig_map.add_trace(
                go.Scattermap(
                    lat=STRATEGIC_POINTS["lat"],
                    lon=STRATEGIC_POINTS["lon"],
                    mode="markers",
                    marker=dict(size=STRATEGIC_POINTS["taille"], color=[ACCENT_RED, ACCENT_EMERALD, ACCENT_CYAN, ACCENT_CYAN, ACCENT_AMBER]),
                    text=STRATEGIC_POINTS["nom"],
                    hoverinfo="text",
                    name="Points stratégiques 2026–2027",
                )
            )
            fig_map.update_traces(marker_line_color="#334155", marker_line_width=0.6, selector=dict(type="choroplethmap"))
            fig_map.update_layout(coloraxis_colorbar=dict(title="Feux", len=0.65, thickness=12))
            dark_graph(fig_map, "overview-map", height=470)
        else:
            st.warning("GeoJSON `communes-50m.geojson` introuvable dans `scripts/pipeline_modelisation/data/raw/`.")

    with col_alerts:
        st.markdown('<div class="panel-card"><h4 style="margin:0 0 10px 0;">⚡ Signaux & Ruptures Clés</h4>', unsafe_allow_html=True)
        st.markdown("""
        <div class="alert-item"><strong>12–13 Juillet 2026 · Trois-Pignons / Faisanderie</strong><br>1 960 ha détruits (~10 % du massif), 11 j Orange consécutifs, 1 000 pompiers, 104 agriculteurs, 48 j feu de tourbe.</div>
        <div class="alert-item amber"><strong>Angle mort Printemps (Avril)</strong><br>38 feux en avril (17,19 % des feux BDIFF) avant l'ouverture de Météo des Forêts (juin–sept.).</div>
        <div class="alert-item cyan"><strong>Preuve Pyronear · Avril 2026</strong><br>Détection optique IA à Fontainebleau <strong>20 min avant le premier appel au 18</strong> (open-source, 0 € licence).</div>
        <div class="alert-item emerald"><strong>Dualité Territoriale</strong><br>Fontainebleau (12 comm.) = 71,95 % des feux · Reste 77 = +64,83 % de surface moyenne/feu (6/10 plus grands feux).</div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    b1, b2, b3 = st.columns([1.2, 1.1, 0.9], gap="medium")
    with b1:
        if filtered["heure"].notna().any():
            hourly = pd.DataFrame({"heure": range(24)}).merge(
                filtered.groupby("heure").agg(feux=("id_incendie", "nunique"), surface=("surface_brulee_ha", "sum")).reset_index(),
                on="heure", how="left",
            ).fillna(0)
            hourly["fenetre"] = np.where((hourly["heure"] >= 12) & (hourly["heure"] <= 19), "12h–20h (Option C)", "Hors fenêtre")
            fig_h = px.bar(
                hourly, x="heure", y="feux", color="fenetre",
                color_discrete_map={"12h–20h (Option C)": ACCENT_CYAN, "Hors fenêtre": "#334155"},
                title="Profil horaire (12h–20h = 66,97 % feux / 90,25 % ha)",
                labels={"heure": "Heure", "feux": "Incendies"},
            )
            fig_h.update_xaxes(dtick=2)
            dark_graph(fig_h, "overview-hour", height=320)
    with b2:
        top10 = view_terr.nlargest(10, "nb_feux").sort_values("nb_feux")
        fig_t = px.bar(
            top10, x="nb_feux", y="nom_officiel", orientation="h",
            color="nb_feux", color_continuous_scale=HEAT_SCALE,
            title="Top 10 communes par fréquence",
            labels={"nb_feux": "Incendies", "nom_officiel": ""},
        )
        fig_t.update_layout(coloraxis_showscale=False)
        dark_graph(fig_t, "overview-top10", height=320)
    with b3:
        dual = filtered.groupby("zone_77", as_index=False).agg(feux=("id_incendie", "nunique"), surface=("surface_brulee_ha", "sum"))
        fig_d = px.pie(
            dual, values="feux", names="zone_77", hole=0.62,
            title="Dualité Fontainebleau vs Reste 77",
            color="zone_77",
            color_discrete_map={"Massif Fontainebleau (12)": ACCENT_RED, "Reste du 77": ACCENT_CYAN},
        )
        dark_graph(fig_d, "overview-dual", height=320)

# ---------------------------------------------------------------------------
# VUE 2 : CARTE INTERACTIVE & INTERFACE HABITAT-FORÊT (WUI)
# ---------------------------------------------------------------------------
elif page == "Carte interactive & WUI":
    st.subheader("Cartographie territoriale & Exposition Habitat-Forêt (WUI)")
    options = {
        "Nombre d'incendies (Gold)": "nb_feux",
        "Surface forestière touchée (ha)": "surface_foret_ha",
        "K03 filtré (ha / 1 000 ha boisés)": "k03_filtre",
        f"Part résidentiels ≤ {distance} m (BD TOPO %)": "pct_residentiel",
        "Population municipale INSEE 2023": "population_municipale_2023",
    }
    metric_label = st.selectbox("Couche cartographiée", list(options))
    metric = options[metric_label]

    col_m, col_s = st.columns([1.6, 1], gap="medium")
    with col_m:
        paths = list(RAW.rglob("communes-50m.geojson"))
        if paths:
            geojson = map_geojson(str(paths[0]))
            fig_m2 = px.choropleth_map(
                view_terr, geojson=geojson, locations="code_insee", featureidkey="properties.code_insee",
                color=metric, hover_name="nom_officiel",
                hover_data={"code_insee": True, "nb_feux": True, "surface_foret_ha": ":.3f", "k03_filtre": ":.3f", "massif_classe_2026": True},
                color_continuous_scale=HEAT_SCALE, map_style="carto-darkmatter",
                center={"lat": 48.56, "lon": 2.79}, zoom=8.1, opacity=0.84, title=metric_label,
            )
            fig_m2.update_traces(marker_line_color="#334155", marker_line_width=0.6, selector=dict(type="choroplethmap"))
            dark_graph(fig_m2, "wui-map", height=520)
    with col_s:
        wui_sub = view_terr.dropna(subset=["pct_residentiel"])
        if not wui_sub.empty:
            fig_sc = px.scatter(
                wui_sub, x="nb_feux", y="pct_residentiel", size="nb_residentiels",
                color="massif_classe_2026", hover_name="nom_officiel", size_max=32,
                title=f"Incendies vs Proximité résidentielle ≤ {distance} m",
                color_discrete_map={True: ACCENT_RED, False: ACCENT_CYAN},
                labels={"nb_feux": "Incendies (filtrés)", "pct_residentiel": f"Résidentiels ≤ {distance} m (%)", "massif_classe_2026": "Arrêté 2026"},
            )
            dark_graph(fig_sc, "wui-scatter", height=520)

    cols_show = ["nom_officiel", "code_insee", "nb_feux", "surface_foret_ha", "k03_filtre", "annees_actives", "massif_classe_2026", "population_municipale_2023", "pct_residentiel"]
    st.dataframe(
        view_terr[view_terr["nb_feux"] > 0][cols_show].sort_values("nb_feux", ascending=False),
        hide_index=True, use_container_width=True,
    )

# ---------------------------------------------------------------------------
# VUE 3 : MÉTÉO, SEUILS & OPTION C
# ---------------------------------------------------------------------------
elif page == "Météo, Seuils & Option C":
    st.subheader("Volatilité Météo des Forêts (2024–2026) & Preuve de l'Option C")
    c1, c2, c3 = st.columns(3)
    c1.markdown(kpi_card("2024 (120 j publiés)", "0 j Jaune+", "120 Vert · été humide", ACCENT_EMERALD), unsafe_allow_html=True)
    c2.markdown(kpi_card("2025 (120 j publiés)", "22 j Jaune+", "21 Jaune · 1 Orange (K06=20%)", ACCENT_AMBER), unsafe_allow_html=True)
    c3.markdown(kpi_card("2026 (131 j publiés)", "89 j Jaune+", "62 Jaune · 27 Orange (×4,05)", ACCENT_RED), unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    m1, m2 = st.columns(2, gap="medium")
    with m1:
        if meteo is not None and not meteo.empty:
            m_df = meteo.copy()
            m_df["date_validite"] = pd.to_datetime(m_df["date_validite"], errors="coerce")
            m_df["annee"] = m_df["date_validite"].dt.year.astype(str)
            m_df["niveau"] = m_df["niveau_danger"].map({1: "1-Vert", 2: "2-Jaune", 3: "3-Orange", 4: "4-Rouge"})
            agg_m = m_df.groupby(["annee", "niveau"]).size().reset_index(name="jours")
            fig_m = px.bar(
                agg_m, x="annee", y="jours", color="niveau", barmode="stack",
                title="Répartition Météo des Forêts 77 (2024–2026)",
                color_discrete_map={"1-Vert": ACCENT_EMERALD, "2-Jaune": ACCENT_AMBER, "3-Orange": ACCENT_RED, "4-Rouge": "#991B1B"},
            )
            dark_graph(fig_m, "meteo-stack", height=360)
    with m2:
        monthly = pd.DataFrame({"mois": range(1, 13)}).merge(
            filtered.groupby("mois")["id_incendie"].nunique().reset_index(name="feux"), on="mois", how="left",
        ).fillna(0)
        monthly["nom_mois"] = monthly["mois"].map(MONTHS)
        monthly["campagne"] = np.where(monthly["mois"].isin([6, 7, 8, 9]), "En campagne MDF (juin–sept.)", "Hors-saison MDF (34,39 %)")
        fig_mo = px.bar(
            monthly, x="nom_mois", y="feux", color="campagne",
            color_discrete_map={"En campagne MDF (juin–sept.)": ACCENT_CYAN, "Hors-saison MDF (34,39 %)": ACCENT_RED},
            title="Saisonnalité BDIFF : le pic d'avril hors-campagne (38 feux)",
            labels={"nom_mois": "", "feux": "Incendies"},
        )
        dark_graph(fig_mo, "meteo-months", height=360)

    if meteo is not None and not meteo.empty:
        st.markdown("#### Matrice réelle Météo × Feux (2024–2025 — période commune BDIFF/MDF)")
        obs = meteo.copy()
        obs["date_validite"] = pd.to_datetime(obs["date_validite"], errors="coerce").dt.normalize()
        obs = obs[obs["date_validite"].dt.year.isin([2024, 2025])].drop_duplicates("date_validite")
        dates_feu = set(fires["date_alerte"].dt.normalize())
        obs["jour_avec_feu"] = obs["date_validite"].isin(dates_feu)
        rows = []
        for thr, label in [(2, "Jaune ou plus (≥ 2)"), (3, "Orange ou plus (≥ 3)")]:
            sig = obs["niveau_danger"] >= thr
            f_col = obs["jour_avec_feu"]
            vp, fp, fn, vn = int((sig & f_col).sum()), int((sig & ~f_col).sum()), int((~sig & f_col).sum()), int((~sig & ~f_col).sum())
            rows.append({"Seuil": label, "Jours observés": len(obs), "VP": vp, "FP": fp, "FN": fn, "VN": vn, "K06 Sensibilité saison (%)": round(100 * vp / (vp + fn), 2) if (vp + fn) else 0.0, "K07 Jours signal": vp + fp})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

# ---------------------------------------------------------------------------
# VUE 4 : DONNÉES DE BASE VS ENRICHISSEMENTS SUPPLÉMENTAIRES
# ---------------------------------------------------------------------------
elif page == "Données de base vs Enrichissements":
    st.subheader("Traçabilité : Données de base vs Données supplémentaires ajoutées")
    st.caption("Comment l'ajout progressif de sources externes a transformé un simple constat historique en plan d'action chiffré et géolocalisé.")

    col_base, col_sup = st.columns(2, gap="medium")
    with col_base:
        st.markdown("""
        <div class="panel-card">
          <h4>1 · Socle initial (Données de base)</h4>
          <ul>
            <li><strong>BDIFF 77 (2019–2025)</strong> : 221 incendies, 52,91 ha parcourus (45,72 ha forêt), 64 communes, heures d'alerte (12h–20h = 66,97 % feux / 90,25 % ha).</li>
            <li><strong>IGN BD Forêt V2 + Contours 50 m</strong> : 507 communes, 151 045,65 ha boisés calculés (dénominateur K03).</li>
            <li><strong>Météo des Forêts (2024–2026)</strong> : 371 jours départementaux (0 j J+O en 2024 → 22 en 2025 → 89 en 2026).</li>
          </ul>
          <p style="color:#F59E0B;margin-bottom:0;"><strong>Limite du socle seul :</strong> aucune exposition humaine (bâti), aucun enjeu financier, et angle mort mars–mai (34,39 % des feux).</p>
        </div>
        """, unsafe_allow_html=True)
    with col_sup:
        st.markdown("""
        <div class="panel-card">
          <h4>2 · Données supplémentaires ajoutées (Étude ouverte)</h4>
          <ul>
            <li><strong>INSEE Populations 2023</strong> : 64/64 communes incendiées enrichies (démographie périurbaine vs villages forestiers).</li>
            <li><strong>Arrêté du 13 avril 2026</strong> : 11 communes classées en annexe 1 (dont le Top 6 en fréquence).</li>
            <li><strong>IGN BD TOPO (WUI 50/100/200 m)</strong> : exposition réelle des bâtiments résidentiels aux lisières (analyse Linda).</li>
            <li><strong>Bilan Mégafeu Juillet 2026 + Pyronear + Arrêté SPV</strong> : 1 960 ha à Trois-Pignons, preuve Pyronear (-20 min en avril 2026) et barèmes CASDIS réels (8,77–13,21 €/h SPV ; 50 € HT/h agriculteurs).</li>
          </ul>
          <p style="color:#10B981;margin-bottom:0;"><strong>Apport décisif :</strong> débloque le calcul du ROI (×10 à ×20), l'arbitrage Option C (150–250 k€) et le Top 10 des solutions (S1–S10).</p>
        </div>
        """, unsafe_allow_html=True)

    lineage = pd.DataFrame([
        {"Source": "BDIFF 77 (2019–2025)", "Catégorie": "Donnée de base", "Granularité": "Événement × Commune", "Indicateur / Décision débloquée": "K01, K02, K03, K09 (93,21 %), profil 12h–20h & avril"},
        {"Source": "IGN BD Forêt V2 (D077)", "Catégorie": "Donnée de base", "Granularité": "Commune (EPSG:2154)", "Indicateur / Décision débloquée": "Dénominateur K03 (151 046 ha / >140 000 ha boisés)"},
        {"Source": "Météo des Forêts (2024–2026)", "Catégorie": "Donnée de base", "Granularité": "Département × Jour (J+1)", "Indicateur / Décision débloquée": "K06 (20 % saison), K07 (89 j en 2026) & limite du seuil"},
        {"Source": "INSEE Populations 2023", "Catégorie": "Enrichissement ajouté", "Granularité": "Commune (64/64)", "Indicateur / Décision débloquée": "Contextualisation démographique des communes touchées"},
        {"Source": "Arrêté du 13 avril 2026", "Catégorie": "Enrichissement ajouté", "Granularité": "Commune (Annexe 1)", "Indicateur / Décision débloquée": "Validation réglementaire (Top 6 fréquence classé)"},
        {"Source": "IGN BD TOPO WUI (50/100/200 m)", "Catégorie": "Enrichissement ajouté", "Granularité": "Bâtiment × Lisière", "Indicateur / Décision débloquée": "Exposition résidentielle réelle (Loi OLD 50 m, Solution S6)"},
        {"Source": "Mégafeu Juil. 2026 + Pyronear + SPV", "Catégorie": "Enrichissement ajouté", "Granularité": "Sinistre / Barème CASDIS", "Indicateur / Décision débloquée": "ROI CASDIS ×10–×20, Option C (150–250 k€) & Vague 1 (S1–S4)"},
    ])
    st.dataframe(lineage, hide_index=True, use_container_width=True)

# ---------------------------------------------------------------------------
# VUE 5 : ROI CASDIS & SOLUTIONS (S1–S10)
# ---------------------------------------------------------------------------
elif page == "ROI CASDIS & Solutions":
    st.subheader("Simulateur Budgétaire CASDIS (Option A / B / C) & Solutions (S1–S10)")
    col_sim, col_res = st.columns([1, 1.4], gap="medium")
    with col_sim:
        st.markdown('<div class="panel-card"><h4>Paramètres de simulation saisonnière</h4>', unsafe_allow_html=True)
        jours_jo = st.slider("Jours Jaune + Orange (été sec type 2026 = 89 j)", 10, 120, 89)
        jours_orange = st.slider("Dont jours Orange", 0, jours_jo, min(27, jours_jo))
        cout_giff_h = st.slider("Coût complet GIFF (€/heure · barème SPV 2026)", 180, 260, 220)
        st.markdown("</div>", unsafe_allow_html=True)

    giff_h_a = jours_orange * 2 * 24
    giff_h_b = jours_jo * 2 * 24
    giff_h_c = int(round((jours_jo - jours_orange) * 0.65 * 8 + jours_orange * 2 * 8 + 150))
    cost_a = giff_h_a * cout_giff_h / 1000.0
    cost_b = giff_h_b * cout_giff_h / 1000.0
    cost_c = (giff_h_c * cout_giff_h + 20000) / 1000.0

    with col_res:
        sim_df = pd.DataFrame([
            {"Option": "Option A — Statu quo (Orange 24h)", "Heures-GIFF": giff_h_a, "Coût saison (k€)": round(cost_a, 1), "Couverture K06": "0 % en 2024–25 & printemps"},
            {"Option": "Option B — Uniforme (Jaune 24h)", "Heures-GIFF": giff_h_b, "Coût saison (k€)": round(cost_b, 1), "Couverture K06": "Insoutenable RH & budget"},
            {"Option": "Option C — Retenue (12h–20h + IDOT-77)", "Heures-GIFF": giff_h_c, "Coût saison (k€)": round(cost_c, 1), "Couverture K06": "> 80 % cible (mars–octobre)"},
        ])
        fig_roi = px.bar(
            sim_df, x="Option", y="Coût saison (k€)", color="Option", text="Coût saison (k€)",
            color_discrete_map={
                "Option A — Statu quo (Orange 24h)": "#64748B",
                "Option B — Uniforme (Jaune 24h)": ACCENT_RED,
                "Option C — Retenue (12h–20h + IDOT-77)": ACCENT_EMERALD,
            },
            title=f"Comparatif CASDIS ({jours_jo} j Jaune+Orange) — Économie Option C vs B : {cost_b - cost_c:.0f} k€",
        )
        fig_roi.update_layout(showlegend=False)
        dark_graph(fig_roi, "roi-bar", height=320)

    st.markdown("#### Portefeuille des 10 solutions scorées (S1–S10)")
    solutions = pd.DataFrame([
        {"Rang": 1, "Code": "S2", "Solution": "Dispositif gradué 3 paliers (Option C 12h–20h) + BI CASDIS", "Score (/100)": 92, "Vague": "Vague 1 (2027)"},
        {"Rang": 2, "Code": "S3", "Solution": "Maillage optique IA frugal 77–91–78 (Extension Pyronear)", "Score (/100)": 90, "Vague": "Vague 1 (2027)"},
        {"Rang": 3, "Code": "S1", "Solution": "Indice composite explicable IDOT-77 / Bio-FWI (mars–octobre)", "Score (/100)": 90, "Vague": "Vague 1 (2027)"},
        {"Rang": 4, "Code": "S4", "Solution": "Pacte agricole Moissons Sûres en Brie & alerte chaumes", "Score (/100)": 88, "Vague": "Vague 1 (2027)"},
        {"Rang": 5, "Code": "S5", "Solution": "Pré-positionnement isochrone (< 10 min) & Plan DECI Forestier", "Score (/100)": 82, "Vague": "Vague 2 (2027–28)"},
        {"Rang": 6, "Code": "S7", "Solution": "Dissuasion comportementale (PMV A4/A5/A6, patrouilles, FR-Alert)", "Score (/100)": 81, "Vague": "Vague 1–2 (2027)"},
        {"Rang": 7, "Code": "S8", "Solution": "Socle Data 1st-Party anonymisé & contre-audit NASA FIRMS / EFFIS", "Score (/100)": 79, "Vague": "Vague 2 (2027–28)"},
        {"Rang": 8, "Code": "S6", "Solution": "Programme Lisières & Villages Sûrs 77 (OLD Loi 2023)", "Score (/100)": 76, "Vague": "Vague 2 (2027–28)"},
        {"Rang": 9, "Code": "S9", "Solution": "Capteurs IoT gaz sous-canopée & drones thermiques (SEVESO/UNESCO)", "Score (/100)": 66, "Vague": "Vague 2–3 (2028)"},
        {"Rang": 10, "Code": "S10", "Solution": "Gouvernance intégrée RACI (AGIF-like) + Jumeau Numérique 4D", "Score (/100)": 66, "Vague": "Vague 3 (2028–30)"},
    ])
    st.dataframe(solutions, hide_index=True, use_container_width=True)
