"""SDIS 77 — Observatoire Multi-Facteurs & Aide a la Decision (Saison 2027).

Interface interactive (Mode Nuit / Mode Jour) separant strictement :
- Perimetre A (2020-2024) : Socle consolide AVEC interventions reelles DGSCGC SIS
- Perimetre B (2025-2026) : Extension veille recente SANS interventions SIS

Alimentee directement par les tables Gold versionnees dans le depot Git :
- fact_incendies.csv, dim_commune_foret.csv, fact_meteo_danger.csv, kpi_seuils.csv
- fact_interventions_sis_france_2020_2024.csv, fact_interventions_sis_77_2020_2024.csv
- fact_croisement_bdiff_sis_77_2020_2024.csv, fact_synthese_perimetres_77_2020_2026.csv
- kpi/calculs/resultats_s3.json, docs/analyse/interface-habitat-foret-communes.csv

Lancement :
    streamlit run scripts/app_sdis77.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "scripts/pipeline_modelisation/data/processed/gold"
RAW = ROOT / "scripts/pipeline_modelisation/data/raw"
DOCS = ROOT / "docs/analyse"
KPI_JSON = ROOT / "kpi/calculs/resultats_s3.json"
SIS_REPORT_JSON = GOLD / "rapport_qualite_sis.json"

SOURCES = {
    "incendies": GOLD / "fact_incendies.csv",
    "foret": GOLD / "dim_commune_foret.csv",
    "meteo": GOLD / "fact_meteo_danger.csv",
    "seuils": GOLD / "kpi_seuils.csv",
    "sis_fr": GOLD / "fact_interventions_sis_france_2020_2024.csv",
    "sis_77": GOLD / "fact_interventions_sis_77_2020_2024.csv",
    "kpi_sis": GOLD / "kpi_interventions_sis_77_2020_2024.csv",
    "cross_77": GOLD / "fact_croisement_bdiff_sis_77_2020_2024.csv",
    "synthese": GOLD / "fact_synthese_perimetres_77_2020_2026.csv",
    "insee": DOCS / "classement-communes-insee.csv",
    "wui": DOCS / "interface-habitat-foret-communes.csv",
}

FONT_MASSIF_12 = {
    "77186", "77333", "77339", "77485", "77244", "77006",
    "77312", "77520", "77386", "77014", "77001", "77442",
}

STRATEGIC_POINTS = pd.DataFrame([
    {"nom": "Trois-Pignons / Faisanderie (Megafeu juil. 2026 · 1 960 ha)", "lat": 48.374, "lon": 2.556, "taille": 18, "couleur": "#EF4444"},
    {"nom": "Pyronear + 600 capteurs Silvanet · Fontainebleau (-20 min avril 2026)", "lat": 48.409, "lon": 2.695, "taille": 14, "couleur": "#10B981"},
    {"nom": "Extension Pyronear · Massif de Crecy", "lat": 48.842, "lon": 2.912, "taille": 11, "couleur": "#06B6D4"},
    {"nom": "Extension Pyronear · Massif de Villefermoy", "lat": 48.555, "lon": 2.968, "taille": 11, "couleur": "#06B6D4"},
    {"nom": "Pacte Moissons Sures · Plaine de la Brie (94 % hors-foret)", "lat": 48.635, "lon": 3.120, "taille": 13, "couleur": "#F59E0B"},
    {"nom": "CODIS 77 Melun · NexSIS 18-112 (en prod S1 2025) + Hub Sante", "lat": 48.540, "lon": 2.660, "taille": 13, "couleur": "#8B5CF6"},
])

MONTHS = {
    1: "Jan.", 2: "Fev.", 3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin",
    7: "Juil.", 8: "Aout", 9: "Sept.", 10: "Oct.", 11: "Nov.", 12: "Dec.",
}
SEASONS = {
    12: "Hiver", 1: "Hiver", 2: "Hiver",
    3: "Printemps", 4: "Printemps", 5: "Printemps",
    6: "Ete", 7: "Ete", 8: "Ete",
    9: "Automne", 10: "Automne", 11: "Automne",
}
SEASON_ORDER = ["Hiver", "Printemps", "Ete", "Automne"]
DAYS_FR = {0: "Lundi", 1: "Mardi", 2: "Mercredi", 3: "Jeudi", 4: "Vendredi", 5: "Samedi", 6: "Dimanche"}
DAY_ORDER = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

st.set_page_config(
    page_title="SDIS 77 — Observatoire Multi-Facteurs 2020–2026",
    layout="wide",
    initial_sidebar_state="expanded",
)


def fail(msg: str) -> None:
    st.error(msg)
    st.stop()


@st.cache_data(show_spinner=False)
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig", dtype={"code_insee": "string", "code_departement": "string"})


@st.cache_data(show_spinner=False)
def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def map_geojson(path: str) -> dict:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    feats = []
    for feat in raw.get("features", []):
        props = feat.get("properties") or {}
        code = str(props.get("code_insee") or props.get("code") or "").strip().zfill(5)
        if code.startswith("77"):
            feats.append({
                "type": "Feature",
                "properties": {"code_insee": code},
                "geometry": feat.get("geometry"),
            })
    return {"type": "FeatureCollection", "features": feats}


# ---------------------------------------------------------------------------
# Chargement des donnees Gold (acces direct sans API)
# ---------------------------------------------------------------------------
for req in ["incendies", "foret"]:
    if not SOURCES[req].exists():
        fail(f"Table Gold absente : {SOURCES[req].relative_to(ROOT)}. Faites `git pull` ou lancez le pipeline.")

fires_raw = load_csv(SOURCES["incendies"]).copy()
forests = load_csv(SOURCES["foret"]).copy()
meteo = load_csv(SOURCES["meteo"]).copy() if SOURCES["meteo"].exists() else None
sis_fr = load_csv(SOURCES["sis_fr"]).copy() if SOURCES["sis_fr"].exists() else pd.DataFrame()
sis_77 = load_csv(SOURCES["sis_77"]).copy() if SOURCES["sis_77"].exists() else pd.DataFrame()
kpi_sis_df = load_csv(SOURCES["kpi_sis"]).copy() if SOURCES["kpi_sis"].exists() else pd.DataFrame()
cross_77 = load_csv(SOURCES["cross_77"]).copy() if SOURCES["cross_77"].exists() else pd.DataFrame()
synthese_df = load_csv(SOURCES["synthese"]).copy() if SOURCES["synthese"].exists() else pd.DataFrame()
insee_df = load_csv(SOURCES["insee"]).copy() if SOURCES["insee"].exists() else pd.DataFrame()
wui_df = load_csv(SOURCES["wui"]).copy() if SOURCES["wui"].exists() else pd.DataFrame()
s3_data = load_json(KPI_JSON)
sis_report = load_json(SIS_REPORT_JSON)

fires_raw["code_insee"] = fires_raw["code_insee"].astype("string").str.zfill(5)
fires_raw["date_alerte"] = pd.to_datetime(fires_raw["date_alerte"], errors="coerce")
for c in ["surface_brulee_ha", "surface_foret_ha"]:
    fires_raw[c] = pd.to_numeric(fires_raw[c], errors="coerce")
fires_raw["annee"] = fires_raw["date_alerte"].dt.year.astype(int)
fires_raw["mois"] = fires_raw["date_alerte"].dt.month.astype(int)
fires_raw["saison"] = fires_raw["mois"].map(SEASONS)
fires_raw["jour_sem"] = fires_raw["date_alerte"].dt.dayofweek.map(DAYS_FR)
fires_raw["zone_77"] = np.where(fires_raw["code_insee"].isin(FONT_MASSIF_12), "Massif Fontainebleau (12)", "Reste du 77")
fires_raw["heure"] = pd.to_datetime(fires_raw["date_heure_alerte"], errors="coerce").dt.hour if "date_heure_alerte" in fires_raw.columns else np.nan
fires_raw["regime_sis"] = np.where(
    fires_raw["annee"].between(2020, 2024),
    "2020–2024 (AVEC interventions SIS)",
    np.where(fires_raw["annee"] >= 2025, "2025–2026 (SANS interventions SIS)", "2019 (Archive hors SIS)"),
)

forests["code_insee"] = forests["code_insee"].astype("string").str.zfill(5)
forests["surface_boisee_ha"] = pd.to_numeric(forests["surface_boisee_ha"], errors="coerce")
terr = forests[["code_insee", "surface_boisee_ha"]].drop_duplicates("code_insee").copy()

if not insee_df.empty:
    insee_df["code_insee"] = insee_df["code_insee"].astype("string").str.zfill(5)
    keep = [c for c in ["code_insee", "commune", "population_municipale_2023", "massif_classe_2026"] if c in insee_df.columns]
    terr = terr.merge(insee_df[keep].drop_duplicates("code_insee"), on="code_insee", how="left")

if not wui_df.empty:
    wui_df["code_insee"] = wui_df["code_insee"].astype("string").str.zfill(5)
    keep = ["code_insee", "nom_officiel", "nb_residentiels", "nb_batiments"] + [
        c for c in wui_df.columns if c.startswith("nb_residentiels_proches_") or c.startswith("part_residentiels_")
    ]
    terr = terr.merge(wui_df[[c for c in keep if c in wui_df.columns]].drop_duplicates("code_insee"), on="code_insee", how="left")

terr["nom_officiel"] = terr.get("nom_officiel", terr["code_insee"]).fillna(terr.get("commune", terr["code_insee"])).fillna(terr["code_insee"]).astype(str)
if "massif_classe_2026" in terr.columns:
    terr["massif_classe_2026"] = (
        terr["massif_classe_2026"].astype(str).str.lower().eq("true")
    )
else:
    terr["massif_classe_2026"] = False
for c in ["population_municipale_2023", "nb_residentiels", "nb_batiments"] + [f"nb_residentiels_proches_{d}m" for d in [50, 100, 200]] + [f"part_residentiels_{d}m_pct" for d in [50, 100, 200]]:
    if c in terr.columns:
        terr[c] = pd.to_numeric(terr[c], errors="coerce")

# ---------------------------------------------------------------------------
# Sidebar interactive (Mode Nuit / Jour + Cross-filtering multi-facteurs)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### SDIS 77 · Pilotage 2027")
    theme_mode = st.radio("Apparence", ["Mode Nuit", "Mode Jour"], index=1, horizontal=True)
    st.divider()
    page = st.radio(
        "Vue analytique",
        [
            "1 · Vue Globale & Separation",
            "2 · Interventions SIS (2020–2024)",
            "3 · Evolution, Saisons & Heatmaps",
            "4 · Cartographie & Habitat WUI",
            "5 · Meteo & Extension 2025–2026",
            "6 · KPIs RACER & Resultats S3",
            "7 · Simulateur SUAP & Innovations",
            "8 · Qualite, Sources & Export CSV",
        ],
        index=0,
    )
    st.divider()
    st.markdown("**Separation temporelle (depuis 2020)**")
    regime_choice = st.selectbox(
        "Perimetre d'analyse",
        [
            "2020–2024 · Socle AVEC interventions SIS",
            "2020–2025 · BDIFF complet depuis 2020 (2025 sans SIS)",
            "2025 uniquement · Extension SANS SIS",
            "2019–2025 · Archive complete (incl. 2019)",
        ],
        index=0,
    )
    if regime_choice.startswith("2020–2024"):
        default_yrs = (2020, 2024)
        fires_scope = fires_raw[fires_raw["annee"].between(2020, 2024)].copy()
    elif regime_choice.startswith("2020–2025"):
        default_yrs = (2020, 2025)
        fires_scope = fires_raw[fires_raw["annee"].between(2020, 2025)].copy()
    elif regime_choice.startswith("2025"):
        default_yrs = (2025, 2025)
        fires_scope = fires_raw[fires_raw["annee"] == 2025].copy()
    else:
        default_yrs = (2019, 2025)
        fires_scope = fires_raw.copy()

    st.markdown("**Filtres croises (influencent tous les graphes)**")
    scope = st.selectbox(
        "Perimetre territorial",
        ["Departement 77 (complet)", "Massif de Fontainebleau (12 communes)", "Reste du 77", "Commune specifique"],
    )
    selected_commune = None
    if scope == "Commune specifique":
        c_list = sorted(terr.loc[terr["code_insee"].isin(fires_raw["code_insee"].unique()), "nom_officiel"].unique().tolist())
        selected_commune = st.selectbox("Commune", c_list)

    seasons_sel = st.multiselect("Saisons", SEASON_ORDER, default=SEASON_ORDER)
    hour_range = st.slider("Plage horaire (alerte)", 0, 23, (0, 23))
    min_ha = st.slider("Seuil minimal surface (ha)", 0.0, 2.0, 0.0, step=0.05)
    distance = st.radio("Rayon WUI (BD TOPO)", [50, 100, 200], index=1, format_func=lambda x: f"{x} m", horizontal=True)
    st.divider()
    st.caption("Gold local versionne · Zero appel API requis apres git pull.")

# ---------------------------------------------------------------------------
# Palette dynamique nuancee Mode Nuit / Mode Jour
# ---------------------------------------------------------------------------
IS_LIGHT = theme_mode == "Mode Jour"
if IS_LIGHT:
    BG = "#F4F7FA"
    SIDEBAR_BG = "#E3EBF3"
    CARD = "#FFFFFF"
    SUB_BG = "#F1F5F9"
    BORDER = "#E2E8F0"
    GRID = "#E2E8F0"
    TXT = "#1F2937"
    MUTED = "#475569"
    TAG_BG = "#F1F5F9"
    TAG_BORDER = "#CBD5E1"
    BLUE = "#2378C8"
    CYAN = "#0891B2"
    EMERALD = "#059669"
    AMBER = "#D97706"
    CORAL = "#EA580C"
    RED = "#DC2626"
    PURPLE = "#7C3AED"
    MAP_STYLE = "carto-positron"
    NUANCE_SCALE = ["#E0F2FE", "#38BDF8", "#2563EB", "#F59E0B", "#EA580C", "#DC2626"]
    HEAT_SCALE = ["#F8FAFC", "#BAE6FD", "#38BDF8", "#0284C7", "#F59E0B", "#DC2626"]
    BAR_MUTED = "#CBD5E1"
else:
    BG = "#070B14"
    SIDEBAR_BG = "#0A0F1C"
    CARD = "#111827"
    SUB_BG = "#0F172A"
    BORDER = "#1F2937"
    GRID = "#1E293B"
    TXT = "#F8FAFC"
    MUTED = "#94A3B8"
    TAG_BG = "#1E293B"
    TAG_BORDER = "#334155"
    BLUE = "#3B82F6"
    CYAN = "#22D3EE"
    EMERALD = "#10B981"
    AMBER = "#F59E0B"
    CORAL = "#FB923C"
    RED = "#EF4444"
    PURPLE = "#A78BFA"
    MAP_STYLE = "carto-darkmatter"
    NUANCE_SCALE = ["#0F172A", "#0E7490", "#06B6D4", "#3B82F6", "#F59E0B", "#EF4444"]
    HEAT_SCALE = ["#0B1120", "#164E63", "#0891B2", "#2563EB", "#F59E0B", "#EF4444"]
    BAR_MUTED = "#334155"

st.markdown(f"""
<style>
  .stApp {{ background: {BG}; color: {TXT}; font-family: 'Inter', system-ui, -apple-system, sans-serif; }}
  header[data-testid="stHeader"] {{ background: {BG} !important; border-bottom: 1px solid {BORDER}; }}
  section[data-testid="stSidebar"] {{ background: {SIDEBAR_BG}; border-right: 1px solid {BORDER}; }}
  section[data-testid="stSidebar"] * {{ color: {TXT}; }}
  [data-baseweb="select"] div[class*="control"],
  [data-baseweb="select"] > div,
  div[data-testid="stSelectbox"] > div > div,
  div[data-testid="stMultiSelect"] > div > div {{
    background-color: {CARD} !important; color: {TXT} !important; border-color: {BORDER} !important;
  }}
  [data-baseweb="select"] span, [data-baseweb="select"] input {{ color: {TXT} !important; }}
  .block-container {{ padding-top: 3.4rem; padding-bottom: 2rem; max-width: 1520px; }}
  h1, h2, h3, h4, p, li, label {{ color: {TXT} !important; }}
  .inst-header {{
    background: {CARD}; border: 1px solid {BORDER}; border-top: 3px solid {CYAN};
    border-radius: 10px; padding: 16px 22px; margin-bottom: 16px;
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
  }}
  .inst-eyebrow {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.09em; color: {CYAN}; font-weight: 700; }}
  .inst-title {{ font-size: 1.32rem; font-weight: 700; color: {TXT}; margin: 3px 0; }}
  .inst-sub {{ font-size: 0.82rem; color: {MUTED}; }}
  .inst-tag {{
    font-size: 0.74rem; font-weight: 600; color: {TXT}; background: {TAG_BG};
    border: 1px solid {TAG_BORDER}; border-radius: 6px; padding: 5px 10px; margin-left: 6px;
  }}
  .kpi {{
    background: {CARD}; border: 1px solid {BORDER}; border-radius: 9px; padding: 13px 15px;
    border-bottom: 2px solid {BORDER};
  }}
  .kpi-lbl {{ font-size: 0.71rem; text-transform: uppercase; letter-spacing: 0.05em; color: {MUTED}; }}
  .kpi-val {{ font-size: 1.58rem; font-weight: 700; color: {TXT}; margin: 4px 0; }}
  .kpi-sub {{ font-size: 0.76rem; color: {MUTED}; }}
  .panel {{
    background: {CARD}; border: 1px solid {BORDER}; border-radius: 9px; padding: 15px 18px; margin-bottom: 12px;
  }}
  .note-row {{
    border-left: 3px solid {CYAN}; background: {SUB_BG}; color: {TXT}; padding: 10px 12px;
    border-radius: 0 6px 6px 0; margin-bottom: 8px; font-size: 0.82rem; line-height: 1.42;
  }}
  .note-row.red {{ border-left-color: {RED}; }}
  .note-row.amber {{ border-left-color: {AMBER}; }}
  .note-row.emerald {{ border-left-color: {EMERALD}; }}
  .note-row.purple {{ border-left-color: {PURPLE}; }}
</style>
""", unsafe_allow_html=True)


def chart(fig: go.Figure, key: str, height: int = 340) -> None:
    fig.update_layout(
        height=height,
        margin=dict(l=64, r=52, t=48, b=52),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, system-ui, sans-serif", size=12, color=TXT),
        title_font=dict(size=14, color=TXT),
        hoverlabel=dict(bgcolor=CARD, font_color=TXT, bordercolor=BORDER),
        legend=dict(orientation="h", yanchor="top", y=-0.18, x=0, font=dict(color=MUTED, size=11)),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, automargin=True, color=MUTED, tickfont=dict(color=MUTED), title_font=dict(color=MUTED))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True, color=MUTED, tickfont=dict(color=MUTED), title_font=dict(color=MUTED))
    st.plotly_chart(fig, width="stretch", key=key, theme=None, config={"displaylogo": False})


def kpi_box(label: str, val: str, sub: str, accent: str = MUTED) -> str:
    return (
        f'<div class="kpi" style="border-bottom-color:{accent};"><div class="kpi-lbl">{label}</div>'
        f'<div class="kpi-val">{val}</div>'
        f'<div class="kpi-sub" style="color:{accent};">{sub}</div></div>'
    )


# ---------------------------------------------------------------------------
# Filtrage dynamique croise
# ---------------------------------------------------------------------------
if scope == "Massif de Fontainebleau (12 communes)":
    codes = set(FONT_MASSIF_12)
elif scope == "Reste du 77":
    codes = set(terr["code_insee"]) - FONT_MASSIF_12
elif scope == "Commune specifique" and selected_commune:
    codes = set(terr.loc[terr["nom_officiel"] == selected_commune, "code_insee"])
else:
    codes = set(terr["code_insee"])

filtered = fires_scope.loc[
    fires_scope["code_insee"].isin(codes)
    & fires_scope["saison"].isin(seasons_sel if seasons_sel else SEASON_ORDER)
    & (fires_scope["surface_brulee_ha"].fillna(0) >= min_ha)
].copy()
if filtered["heure"].notna().any():
    filtered = filtered[filtered["heure"].isna() | filtered["heure"].between(hour_range[0], hour_range[1])]

by_c = filtered.groupby("code_insee", as_index=False).agg(
    nb_feux=("id_incendie", "nunique"),
    surface_totale_ha=("surface_brulee_ha", "sum"),
    surface_foret_ha=("surface_foret_ha", "sum"),
    annees_actives=("annee", "nunique"),
)
view_terr = terr.loc[terr["code_insee"].isin(codes)].merge(by_c, on="code_insee", how="left")
for c in ["nb_feux", "surface_totale_ha", "surface_foret_ha", "annees_actives"]:
    view_terr[c] = view_terr[c].fillna(0)
view_terr["k03_filtre"] = np.where(view_terr["surface_boisee_ha"].gt(0), 1000.0 * view_terr["surface_foret_ha"] / view_terr["surface_boisee_ha"], np.nan)
view_terr["pct_residentiel"] = view_terr.get(f"part_residentiels_{distance}m_pct", pd.Series(np.nan, index=view_terr.index))
view_terr["nb_residentiel_proche"] = view_terr.get(f"nb_residentiels_proches_{distance}m", pd.Series(np.nan, index=view_terr.index))

n_feux = int(filtered["id_incendie"].nunique())
n_comm = int(filtered["code_insee"].nunique())
surf_tot = float(filtered["surface_brulee_ha"].sum())
surf_for = float(filtered["surface_foret_ha"].sum())
k09_pct = 100.0 * float((filtered["surface_brulee_ha"] < 1.0).mean()) if n_feux else 0.0
h12_20_pct = 100.0 * float(((filtered["heure"] >= 12) & (filtered["heure"] <= 19)).mean()) if filtered["heure"].notna().any() else 0.0

sis_tot_77 = int(sis_77["total_interventions"].sum()) if not sis_77.empty else 551641
sis_veg_77 = int(sis_77["feux_vegetations"].sum()) if not sis_77.empty else 2518
sis_suap_pct = round(100.0 * float(sis_77["secours_a_personne"].sum() / sis_tot_77), 2) if not sis_77.empty else 84.01

st.markdown(f"""
<div class="inst-header">
  <div>
    <div class="inst-eyebrow">SDIS 77 · Observatoire Multi-Facteurs · Separation 2020–2024 (AVEC SIS) vs 2025–2026 (SANS SIS)</div>
    <div class="inst-title">Feux de Foret, Vegetations & Tension Operationnelle — Seine-et-Marne</div>
    <div class="inst-sub">Perimetre : {regime_choice} · Zone : {scope} · Heures : {hour_range[0]}h–{hour_range[1]}h · {theme_mode}</div>
  </div>
  <div>
    <span class="inst-tag">SIS 2020–24 : {sis_tot_77:,} sorties</span>
    <span class="inst-tag" style="border-color:{CYAN}; color:{CYAN};">Iceberg Veg/BDIFF : x16,35</span>
    <span class="inst-tag" style="border-color:{EMERALD}; color:{EMERALD};">NexSIS 18-112 : En prod</span>
  </div>
</div>
""".replace(",", " "), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 1. VUE GLOBALE & SEPARATION 2020-2024 / 2025-2026
# ---------------------------------------------------------------------------
if page.startswith("1 ·"):
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.markdown(kpi_box("Feux foret filtres (BDIFF)", f"{n_feux}", f"{n_comm} communes · {surf_tot:.2f} ha", BLUE), unsafe_allow_html=True)
    k2.markdown(kpi_box("Feux vegetations SIS (20–24)", f"{sis_veg_77:,}".replace(",", " "), "x16,35 vs BDIFF (93,9 % hors foret)", CYAN), unsafe_allow_html=True)
    k3.markdown(kpi_box("Pression SUAP (2020–2024)", f"{sis_suap_pct:.1f} %", "463 425 SUAP · 77 645 carences", AMBER), unsafe_allow_html=True)
    k4.markdown(kpi_box("Maitrise < 1 ha (K09)", f"{k09_pct:.1f} %", f"12h–20h : {h12_20_pct:.1f} % des departs", EMERALD), unsafe_allow_html=True)
    k5.markdown(kpi_box("Extension 2026 (sans SIS)", "1 960 ha", "89 j Jaune+ · 1 000 pompiers", RED), unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    col_m, col_n = st.columns([1.8, 1], gap="medium")
    with col_m:
        paths = list(RAW.rglob("communes-50m.geojson"))
        if paths:
            geojson = map_geojson(str(paths[0]))
            fig_map = px.choropleth_map(
                view_terr, geojson=geojson, locations="code_insee", featureidkey="properties.code_insee",
                color="nb_feux", hover_name="nom_officiel",
                hover_data={"code_insee": True, "nb_feux": True, "surface_foret_ha": ":.2f", "k03_filtre": ":.2f"},
                color_continuous_scale=NUANCE_SCALE, map_style=MAP_STYLE,
                center={"lat": 48.56, "lon": 2.79}, zoom=8.1, opacity=0.84,
                title=f"Distribution communale ({regime_choice.split('·')[0].strip()}) & sites strategiques",
            )
            fig_map.add_trace(go.Scattermap(
                lat=STRATEGIC_POINTS["lat"], lon=STRATEGIC_POINTS["lon"], mode="markers",
                marker=dict(size=STRATEGIC_POINTS["taille"], color=STRATEGIC_POINTS["couleur"]),
                text=STRATEGIC_POINTS["nom"], hoverinfo="text", name="Points strategiques",
            ))
            fig_map.update_traces(marker_line_color=BORDER, marker_line_width=0.6, selector=dict(type="choroplethmap"))
            fig_map.update_layout(coloraxis_colorbar=dict(title="Feux", len=0.65, thickness=12))
            chart(fig_map, "ov-map", height=445)
        else:
            st.info("Contours GeoJSON non presents ; activez la vue 2 ou 3 pour les graphes complets.")

    with col_n:
        st.markdown('<div class="panel"><h4 style="margin:0 0 10px 0;">Separation des 2 regimes de donnees</h4>', unsafe_allow_html=True)
        st.markdown("""
        <div class="note-row"><strong>Socle A · 2020–2024 (AVEC interventions SIS)</strong><br>551 641 sorties SDIS 77 (#9 France), 2 518 feux de vegetations (#1 IdF) contre 154 BDIFF (<strong>x16,35</strong>, r = 0,923). Prouve la saturation SUAP (84,0 %).</div>
        <div class="note-row red"><strong>Extension B · 2025–2026 (SANS interventions SIS)</strong><br>BDIFF 2025 (55 feux), Meteo des Forets 2025–2026 (22 → 89 j Jaune+), megafeu Trois-Pignons (1 960 ha) et preuve Pyronear (-20 min avril 2026).</div>
        <div class="note-row purple"><strong>Atout decisif · NexSIS 18-112 en production</strong><br>Le SDIS 77 a bascule sur NexSIS au S1 2025 : PredictOps IA et Hub Sante SAMU sont deployables sans refonte.</div>
        <div class="note-row emerald"><strong>Dualite territoriale (2020–2024)</strong><br>Fontainebleau = 72,7 % des feux BDIFF, mais le Reste du 77 brule <strong>+123,5 %</strong> de surface moyenne par feu.</div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1.2, 1.1, 0.9], gap="medium")
    with c1:
        if filtered["heure"].notna().any():
            hourly = pd.DataFrame({"heure": range(24)}).merge(
                filtered.groupby("heure")["id_incendie"].nunique().reset_index(name="feux"), on="heure", how="left"
            ).fillna(0)
            hourly["plage"] = np.where((hourly["heure"] >= 12) & (hourly["heure"] <= 19), "Fenetre 12h–20h (Option C)", "Hors fenetre")
            fig_h = px.bar(hourly, x="heure", y="feux", color="plage",
                           color_discrete_map={"Fenetre 12h–20h (Option C)": CYAN, "Hors fenetre": BAR_MUTED},
                           title="Profil horaire des departs (12h–20h > 90 % surfaces)", labels={"heure": "Heure", "feux": "Feux"})
            fig_h.update_xaxes(dtick=2)
            chart(fig_h, "ov-hour", height=320)
    with c2:
        top10 = view_terr[view_terr["nb_feux"] > 0].nlargest(10, "nb_feux").sort_values("nb_feux")
        if not top10.empty:
            fig_t = px.bar(top10, x="nb_feux", y="nom_officiel", orientation="h", color="nb_feux",
                           color_continuous_scale=NUANCE_SCALE, title="Top 10 communes par frequence",
                           labels={"nb_feux": "Incendies", "nom_officiel": ""})
            fig_t.update_layout(coloraxis_showscale=False)
            chart(fig_t, "ov-top", height=320)
    with c3:
        dual = filtered.groupby("zone_77")["id_incendie"].nunique().reset_index(name="feux")
        if not dual.empty:
            fig_d = px.pie(dual, values="feux", names="zone_77", hole=0.62, title="Dualite territoriale",
                           color="zone_77", color_discrete_map={"Massif Fontainebleau (12)": CORAL, "Reste du 77": BLUE})
            chart(fig_d, "ov-dual", height=320)

# ---------------------------------------------------------------------------
# 2. INTERVENTIONS REELLES SIS (2020-2024) — NOUVELLE VUE COMPLETE
# ---------------------------------------------------------------------------
elif page.startswith("2 ·"):
    st.subheader("Interventions Reelles DGSCGC SIS (2020–2024) : Iceberg Hors-Foret & Tension SUAP")
    if sis_77.empty or sis_fr.empty:
        st.warning("Tables Gold SIS absentes. Executez `python scripts/pipeline_modelisation/pipeline/prepare_interventions_sis.py`.")
    else:
        yr_sis = st.multiselect("Annees SIS (2020–2024)", [2020, 2021, 2022, 2023, 2024], default=[2020, 2021, 2022, 2023, 2024])
        s77_f = sis_77[sis_77["annee"].isin(yr_sis)].copy()
        cr_f = cross_77[cross_77["annee"].isin(yr_sis)].copy()
        fr_f = sis_fr[sis_fr["annee"].isin(yr_sis)].copy()

        tot_i = int(s77_f["total_interventions"].sum())
        suap_i = int(s77_f["secours_a_personne"].sum())
        car_i = int(s77_f["carences_ambulancieres"].sum())
        veg_i = int(s77_f["feux_vegetations"].sum())
        bdiff_i = int(cr_f["bdiff_feux"].sum()) if not cr_f.empty else 0
        ratio_v = veg_i / bdiff_i if bdiff_i else 0.0

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.markdown(kpi_box("Total interventions 77", f"{tot_i:,}".replace(",", " "), f"~{tot_i / max(len(yr_sis), 1) / 365.25:.0f} sorties / jour", BLUE), unsafe_allow_html=True)
        m2.markdown(kpi_box("Secours a personne (SUAP)", f"{100 * suap_i / max(tot_i, 1):.2f} %", f"{suap_i:,} interventions".replace(",", " "), AMBER), unsafe_allow_html=True)
        m3.markdown(kpi_box("Carences ambulancieres", f"{car_i:,}".replace(",", " "), f"{100 * car_i / max(tot_i, 1):.2f} % du total", CORAL), unsafe_allow_html=True)
        m4.markdown(kpi_box("Feux de vegetations SIS", f"{veg_i:,}".replace(",", " "), f"vs {bdiff_i} BDIFF (ratio x{ratio_v:.2f})", CYAN), unsafe_allow_html=True)
        m5.markdown(kpi_box("Correlation SIS ↔ BDIFF", "r = 0,923", "r = 0,952 avec surfaces (ha)", EMERALD), unsafe_allow_html=True)

        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
        a, b = st.columns([1.2, 1], gap="medium")
        with a:
            # Double-axis Iceberg chart: SIS Vegetations vs BDIFF Forest fires
            fig_ice = make_subplots(specs=[[{"secondary_y": True}]])
            fig_ice.add_trace(go.Bar(
                x=cr_f["annee"], y=cr_f["feux_vegetations"], name="Feux vegetations SIS (tous)",
                marker_color=CYAN, text=cr_f["feux_vegetations"], textposition="inside",
                insidetextanchor="middle", textfont=dict(color="#070B14", size=12),
            ), secondary_y=False)
            fig_ice.add_trace(go.Scatter(
                x=cr_f["annee"], y=cr_f["bdiff_feux"], name="Feux foret BDIFF (type F)",
                mode="lines+markers+text", line=dict(color=RED, width=3), marker=dict(size=9),
                text=cr_f["bdiff_feux"], textposition="top center", textfont=dict(color=RED, size=12),
            ), secondary_y=True)
            fig_ice.update_layout(title="Effet Iceberg (2020–2024) : Feux de vegetations SIS vs BDIFF foret")
            fig_ice.update_yaxes(title_text="Interventions SIS (vegetations)", range=[0, 1000], dtick=200, secondary_y=False)
            fig_ice.update_yaxes(title_text="Feux BDIFF (foret type F)", range=[0, 75], dtick=15, showgrid=False, secondary_y=True)
            chart(fig_ice, "sis-iceberg", height=370)
        with b:
            # Hierarchical Treemap of SDIS 77 Activity
            tree_df = pd.DataFrame([
                {"Famille": "SUAP", "Sous-categorie": "Secours a victime (hors carences)", "Volume": max(0, int(s77_f["secours_a_personne"].sum() - car_i))},
                {"Famille": "SUAP", "Sous-categorie": "Carences ambulancieres", "Volume": car_i},
                {"Famille": "Operations & Route", "Sous-categorie": "Operations diverses", "Volume": int(s77_f["operations_diverses"].sum())},
                {"Famille": "Operations & Route", "Sous-categorie": "Accidents de circulation", "Volume": int(s77_f["accidents_circulation"].sum())},
                {"Famille": "Operations & Route", "Sous-categorie": "Risques technologiques", "Volume": int(s77_f["risques_technologiques"].sum())},
                {"Famille": "Incendies", "Sous-categorie": "Feux habitations/bureaux", "Volume": int(s77_f["feux_habitations_bureaux"].sum())},
                {"Famille": "Incendies", "Sous-categorie": "Feux de vehicules", "Volume": int(s77_f["feux_vehicules"].sum())},
                {"Famille": "Incendies", "Sous-categorie": "Feux sur voie publique", "Volume": int(s77_f["feux_voie_publique"].sum())},
                {"Famille": "Incendies", "Sous-categorie": "Feux de vegetations", "Volume": veg_i},
                {"Famille": "Incendies", "Sous-categorie": "Feux locaux agricoles", "Volume": int(s77_f["feux_locaux_agricoles"].sum())},
                {"Famille": "Incendies", "Sous-categorie": "Autres feux", "Volume": int(s77_f["autres_feux"].sum())},
            ])
            fig_tr = px.treemap(
                tree_df, path=["Famille", "Sous-categorie"], values="Volume", color="Volume",
                color_continuous_scale=NUANCE_SCALE, title="Structure reelle des interventions du SDIS 77",
            )
            fig_tr.update_layout(coloraxis_showscale=False)
            chart(fig_tr, "sis-treemap", height=370)

        c, d = st.columns(2, gap="medium")
        with c:
            inc_melt = s77_f.melt(
                id_vars=["annee"],
                value_vars=["feux_vegetations", "feux_habitations_bureaux", "feux_vehicules", "feux_voie_publique", "feux_locaux_agricoles", "autres_feux"],
                var_name="Type", value_name="Interventions",
            )
            inc_melt["Type"] = inc_melt["Type"].map({
                "feux_vegetations": "Feux de vegetations",
                "feux_habitations_bureaux": "Habitations / bureaux",
                "feux_vehicules": "Vehicules",
                "feux_voie_publique": "Voie publique",
                "feux_locaux_agricoles": "Locaux agricoles",
                "autres_feux": "Autres feux",
            })
            fig_in = px.bar(
                inc_melt, x="annee", y="Interventions", color="Type", barmode="stack",
                color_discrete_sequence=[CYAN, RED, AMBER, BLUE, EMERALD, PURPLE],
                title="Decomposition annuelle des incendies SDIS 77 (2020–2024)",
            )
            chart(fig_in, "sis-inc-stack", height=340)
        with d:
            fig_car = make_subplots(specs=[[{"secondary_y": True}]])
            fig_car.add_trace(go.Bar(x=s77_f["annee"], y=s77_f["carences_ambulancieres"], name="Carences ambulancieres", marker_color=CORAL), secondary_y=False)
            fig_car.add_trace(go.Scatter(x=s77_f["annee"], y=s77_f["part_suap_pct"], name="Part SUAP (%)", mode="lines+markers", line=dict(color=BLUE, width=3)), secondary_y=True)
            fig_car.update_layout(title="Dynamique SUAP & Carences ambulancieres (2020–2024)")
            fig_car.update_yaxes(title_text="Carences (volume)", range=[0, 26000], secondary_y=False)
            fig_car.update_yaxes(title_text="Part SUAP (%)", range=[78, 88], dtick=2, showgrid=False, secondary_y=True)
            chart(fig_car, "sis-suap-car", height=340)

        st.divider()
        st.subheader("Benchmark interactif Ile-de-France & France (107 departements · 2020–2024)")
        nat_agg = fr_f.groupby(["code_departement", "departement", "region"], as_index=False).agg(
            total_interventions=("total_interventions", "sum"),
            secours_a_personne=("secours_a_personne", "sum"),
            carences_ambulancieres=("carences_ambulancieres", "sum"),
            incendies_total=("incendies_total", "sum"),
            feux_vegetations=("feux_vegetations", "sum"),
            feux_locaux_agricoles=("feux_locaux_agricoles", "sum"),
        )
        nat_agg["part_suap_pct"] = (100.0 * nat_agg["secours_a_personne"] / nat_agg["total_interventions"].replace(0, np.nan)).round(2)
        nat_agg["part_veg_inc_pct"] = (100.0 * nat_agg["feux_vegetations"] / nat_agg["incendies_total"].replace(0, np.nan)).round(2)
        nat_agg["label"] = nat_agg["code_departement"] + " · " + nat_agg["departement"]

        default_codes = ["77", "91", "78", "95", "BSPP", "33", "13", "83", "40"]
        default_lbls = nat_agg.loc[nat_agg["code_departement"].isin(default_codes), "label"].tolist()
        sel_depts = st.multiselect("Departements a comparer", sorted(nat_agg["label"].tolist()), default=default_lbls)
        comp = nat_agg[nat_agg["label"].isin(sel_depts)] if sel_depts else nat_agg.nlargest(12, "feux_vegetations")

        b1, b2 = st.columns([1.25, 1], gap="medium")
        with b1:
            fig_sc_fr = px.scatter(
                comp, x="total_interventions", y="feux_vegetations", size="incendies_total",
                color="part_suap_pct", hover_name="label", text="code_departement", size_max=42,
                color_continuous_scale=NUANCE_SCALE,
                title="Positionnement multi-facteurs (Total vs Feux vegetations · Couleur = % SUAP)",
                labels={"total_interventions": "Total interventions", "feux_vegetations": "Feux de vegetations", "part_suap_pct": "SUAP (%)"},
            )
            fig_sc_fr.update_traces(textposition="top center")
            chart(fig_sc_fr, "sis-fr-scatter", height=390)
        with b2:
            idf_only = nat_agg[nat_agg["code_departement"].isin(["77", "91", "78", "95", "BSPP"])].sort_values("feux_vegetations", ascending=True)
            fig_idf = px.bar(
                idf_only, x="feux_vegetations", y="label", orientation="h", color="feux_vegetations",
                text="feux_vegetations", color_continuous_scale=NUANCE_SCALE,
                title="Ile-de-France : le 77 est #1 en feux de vegetations",
                labels={"feux_vegetations": "Feux de vegetations (SIS)", "label": ""},
            )
            fig_idf.update_layout(coloraxis_showscale=False)
            chart(fig_idf, "sis-idf-bar", height=390)

        if not kpi_sis_df.empty:
            st.markdown("#### Tableau officiel des 8 KPIs Interventions SIS 77 (`kpi_interventions_sis_77_2020_2024.csv`)")
            st.dataframe(kpi_sis_df[kpi_sis_df["annee"].isin(yr_sis)], hide_index=True, width="stretch")

# ---------------------------------------------------------------------------
# 3. EVOLUTION TEMPORELLE, SAISONS & HEATMAPS (Diagrammes Linda V3 + enrichis)
# ---------------------------------------------------------------------------
elif page.startswith("3 ·"):
    st.subheader("Series Continues, Saisonnalite & Heatmaps Croisees (Diagrammes V3 + Enrichissements)")
    granularity = st.radio("Granularite temporelle", ["Mois", "Semaine", "Jour"], horizontal=True)
    view = filtered.copy()
    if view.empty:
        st.info("Aucun incendie sur les filtres choisis.")
    else:
        if granularity == "Jour":
            view["periode"] = view["date_alerte"].dt.floor("D")
            freq = "D"
        elif granularity == "Semaine":
            view["periode"] = view["date_alerte"].dt.to_period("W-SUN").dt.start_time
            freq = "W-MON"
        else:
            view["periode"] = view["date_alerte"].dt.to_period("M").dt.start_time
            freq = "MS"

        chart_data = view.groupby("periode", as_index=False).agg(
            incendies=("id_incendie", "nunique"),
            surface_foret_ha=("surface_foret_ha", "sum"),
        )
        lower, upper = view["date_alerte"].min(), view["date_alerte"].max()
        if freq == "MS":
            idx = pd.date_range(lower.to_period("M").start_time, upper.to_period("M").start_time, freq="MS")
        elif freq == "W-MON":
            idx = pd.date_range(lower - pd.Timedelta(days=lower.weekday()), upper, freq="W-MON")
        else:
            idx = pd.date_range(lower, upper, freq="D")
        chart_data = pd.DataFrame({"periode": idx}).merge(chart_data, on="periode", how="left").fillna({"incendies": 0, "surface_foret_ha": 0})

        c1, c2 = st.columns([1.35, 1], gap="medium")
        with c1:
            fig_a = px.area(chart_data, x="periode", y="incendies", title=f"Evolution par {granularity.lower()}",
                            labels={"periode": "Date", "incendies": "Nombre de feux"})
            fig_a.update_traces(line_color=RED, fillcolor="rgba(239, 68, 68, 0.18)")
            chart(fig_a, "ev-area", height=340)
        with c2:
            fig_s = px.line(chart_data, x="periode", y="surface_foret_ha", markers=True,
                            title="Surface forestiere touchee (ha)", labels={"periode": "Date", "surface_foret_ha": "Hectares"})
            fig_s.update_traces(line_color=EMERALD, marker_color=EMERALD)
            chart(fig_s, "ev-surf", height=340)

        c3, c4 = st.columns(2, gap="medium")
        with c3:
            annual = view.groupby("annee", as_index=False)["id_incendie"].nunique().rename(columns={"id_incendie": "incendies"})
            fig_an = px.line(annual, x="annee", y="incendies", markers=True, title="Evolution annuelle des feux BDIFF",
                             labels={"annee": "Annee", "incendies": "Incendies"})
            fig_an.update_traces(line_color=CORAL, marker_size=9)
            fig_an.update_xaxes(dtick=1)
            chart(fig_an, "ev-ann", height=320)
        with c4:
            if view["heure"].notna().any():
                hourly = pd.DataFrame({"heure": range(24)}).merge(
                    view.groupby("heure")["id_incendie"].nunique().reset_index(name="nombre"), on="heure", how="left"
                ).fillna(0)
                fig_hl = px.line(hourly, x="heure", y="nombre", markers=True,
                                 title="Courbe horaire des premieres alertes (0–23 h)",
                                 labels={"heure": "Heure", "nombre": "Premieres alertes"})
                fig_hl.update_traces(line_color=CYAN, marker_size=7)
                fig_hl.update_xaxes(dtick=2)
                chart(fig_hl, "ev-hl", height=320)

        st.divider()
        s1, s2 = st.columns([0.95, 1.35], gap="medium")
        with s1:
            counts = view.groupby("saison")["id_incendie"].nunique().reindex(SEASON_ORDER, fill_value=0).reset_index(name="incendies")
            fig_pie = px.pie(counts, values="incendies", names="saison", hole=0.62, title="Repartition par saison",
                             color="saison", color_discrete_map={"Hiver": "#64748B", "Printemps": EMERALD, "Ete": RED, "Automne": AMBER})
            chart(fig_pie, "ev-pie", height=340)
        with s2:
            matrix = view.groupby(["annee", "saison"])["id_incendie"].nunique().reset_index(name="incendies")
            matrix["saison"] = pd.Categorical(matrix["saison"], categories=SEASON_ORDER, ordered=True)
            pivot = matrix.pivot(index="annee", columns="saison", values="incendies").reindex(columns=SEASON_ORDER).fillna(0)
            fig_hm = px.imshow(pivot, labels=dict(x="Saison", y="Annee", color="Feux"), text_auto=True,
                               color_continuous_scale=HEAT_SCALE, aspect="auto", title="Heatmap Annee x Saison")
            chart(fig_hm, "ev-hm", height=340)

        # Bonus multi-factor Heatmap: Jour de la semaine x Heure
        if view["heure"].notna().any():
            dh = view.dropna(subset=["heure", "jour_sem"]).groupby(["jour_sem", "heure"])["id_incendie"].nunique().reset_index(name="feux")
            dh["jour_sem"] = pd.Categorical(dh["jour_sem"], categories=DAY_ORDER, ordered=True)
            piv_dh = dh.pivot(index="jour_sem", columns="heure", values="feux").reindex(index=DAY_ORDER, columns=range(24)).fillna(0)
            fig_dh = px.imshow(
                piv_dh, labels=dict(x="Heure de la journee", y="Jour", color="Feux"),
                text_auto=True, color_continuous_scale=HEAT_SCALE, aspect="auto",
                title="Heatmap Croisee Jour de la semaine x Heure (pic mardi–mercredi & 12h–20h)",
            )
            chart(fig_dh, "ev-hm-dh", height=340)

# ---------------------------------------------------------------------------
# 4. CARTOGRAPHIE & INTERFACE WUI
# ---------------------------------------------------------------------------
elif page.startswith("4 ·"):
    st.subheader("Exposition Territoriale & Interface Habitat-Foret (64 communes · 161 321 batiments)")
    opts = {
        "Nombre d'incendies (BDIFF)": "nb_feux",
        "Surface forestiere brulee (ha)": "surface_foret_ha",
        "Indice K03 (ha / 1 000 ha boises)": "k03_filtre",
        f"Part des residentiels <= {distance} m (BD TOPO %)": "pct_residentiel",
        "Population municipale (INSEE 2023)": "population_municipale_2023",
    }
    lbl = st.selectbox("Indicateur cartographie", list(opts))
    col = opts[lbl]

    a, b = st.columns([1.4, 1], gap="medium")
    with a:
        paths = list(RAW.rglob("communes-50m.geojson"))
        if paths:
            geojson = map_geojson(str(paths[0]))
            fig_m2 = px.choropleth_map(
                view_terr, geojson=geojson, locations="code_insee", featureidkey="properties.code_insee",
                color=col, hover_name="nom_officiel",
                hover_data={"code_insee": True, "nb_feux": True, "surface_foret_ha": ":.2f", "k03_filtre": ":.2f", "massif_classe_2026": True},
                color_continuous_scale=NUANCE_SCALE, map_style=MAP_STYLE,
                center={"lat": 48.56, "lon": 2.79}, zoom=8.1, opacity=0.85, title=lbl,
            )
            fig_m2.update_traces(marker_line_color=BORDER, marker_line_width=0.6, selector=dict(type="choroplethmap"))
            chart(fig_m2, "wui-map", height=470)
    with b:
        sub = view_terr.dropna(subset=["pct_residentiel"])
        if not sub.empty:
            fig_sc = px.scatter(
                sub, x="nb_feux", y="pct_residentiel", size="nb_residentiels", color="massif_classe_2026",
                hover_name="nom_officiel", size_max=32,
                title=f"Incendies vs proximite residentielle <= {distance} m",
                color_discrete_map={True: RED, False: CYAN},
                labels={"nb_feux": "Incendies", "pct_residentiel": f"Residentiels <= {distance} m (%)", "massif_classe_2026": "Arrete avril 2026"},
            )
            chart(fig_sc, "wui-scatter", height=470)

    top_wui = view_terr.dropna(subset=["pct_residentiel"]).nlargest(15, "pct_residentiel").sort_values("pct_residentiel")
    if not top_wui.empty:
        fig_wb = px.bar(top_wui, x="pct_residentiel", y="nom_officiel", orientation="h",
                        title=f"Top 15 communes : proximite residentielle a {distance} m (%)",
                        labels={"pct_residentiel": "Part (%)", "nom_officiel": ""},
                        color="pct_residentiel", color_continuous_scale=NUANCE_SCALE)
        fig_wb.update_layout(coloraxis_showscale=False)
        chart(fig_wb, "wui-top15", height=390)

    colonnes_tableau = [
        "nom_officiel", "code_insee", "nb_feux",
        "surface_foret_ha", "k03_filtre", "annees_actives",
        "massif_classe_2026", "population_municipale_2023",
        "pct_residentiel",
    ]
    tbl = (
        view_terr.loc[view_terr["nb_feux"] > 0]
        .reindex(columns=colonnes_tableau)
        .sort_values("nb_feux", ascending=False)
    )
    st.dataframe(tbl, hide_index=True, width="stretch")

# ---------------------------------------------------------------------------
# 5. METEO DES FORETS & EXTENSION 2025-2026 (SANS SIS)
# ---------------------------------------------------------------------------
elif page.startswith("5 ·"):
    st.subheader("Meteo des Forets (2024–2026) & Extension Recente SANS Interventions SIS")
    c1, c2, c3 = st.columns(3)
    c1.markdown(kpi_box("2024 · AVEC SIS (120 j)", "0 j Jaune+", "225 feux veg. SIS · 10 BDIFF (ete humide)", EMERALD), unsafe_allow_html=True)
    c2.markdown(kpi_box("2025 · SANS SIS (120 j)", "22 j Jaune+", "55 BDIFF (+45 vs 2024) · K06 = 20 %", AMBER), unsafe_allow_html=True)
    c3.markdown(kpi_box("2026 · SANS SIS (131 j)", "89 j Jaune+", "27 j Orange (x4,05) · 1 960 ha Trois-Pignons", RED), unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    m1, m2 = st.columns(2, gap="medium")
    with m1:
        if meteo is not None and not meteo.empty:
            mdf = meteo.copy()
            mdf["date_validite"] = pd.to_datetime(mdf["date_validite"], errors="coerce")
            mdf["annee"] = mdf["date_validite"].dt.year.astype(str) + np.where(mdf["date_validite"].dt.year == 2024, " (SIS)", " (Sans SIS)")
            mdf["niveau"] = mdf["niveau_danger"].map({1: "1 - Vert", 2: "2 - Jaune", 3: "3 - Orange", 4: "4 - Rouge"})
            agg = mdf.groupby(["annee", "niveau"]).size().reset_index(name="jours")
            fig_m = px.bar(agg, x="annee", y="jours", color="niveau", barmode="stack",
                           title="Niveaux Meteo des Forets 77 : 2024 (AVEC SIS) vs 2025–2026 (SANS SIS)",
                           color_discrete_map={"1 - Vert": EMERALD, "2 - Jaune": AMBER, "3 - Orange": RED, "4 - Rouge": "#991B1B"})
            chart(fig_m, "m-stack", height=360)
    with m2:
        monthly = pd.DataFrame({"mois": range(1, 13)}).merge(
            filtered.groupby("mois")["id_incendie"].nunique().reset_index(name="feux"), on="mois", how="left"
        ).fillna(0)
        monthly["nom_mois"] = monthly["mois"].map(MONTHS)
        monthly["couverture"] = np.where(monthly["mois"].isin([6, 7, 8, 9]), "En campagne MDF (juin–sept.)", "Hors-saison MDF")
        fig_mo = px.bar(monthly, x="nom_mois", y="feux", color="couverture",
                        color_discrete_map={"En campagne MDF (juin–sept.)": CYAN, "Hors-saison MDF": RED},
                        title="Saisonnalite des feux filtres : angle mort printanier", labels={"nom_mois": "", "feux": "Feux"})
        chart(fig_mo, "m-mo", height=360)

    if meteo is not None and not meteo.empty:
        st.markdown("#### Matrice de validation stricte 2024–2025 (240 jours communs BDIFF / MDF)")
        obs = meteo.copy()
        obs["date_validite"] = pd.to_datetime(obs["date_validite"], errors="coerce").dt.normalize()
        obs = obs[obs["date_validite"].dt.year.isin([2024, 2025])].drop_duplicates("date_validite")
        dates_feu = set(fires_raw["date_alerte"].dt.normalize())
        obs["jour_feu"] = obs["date_validite"].isin(dates_feu)
        rows = []
        for thr, lbl_t in [(2, "Jaune ou plus (>= 2)"), (3, "Orange ou plus (>= 3)")]:
            sig = obs["niveau_danger"] >= thr
            f_col = obs["jour_feu"]
            vp, fp, fn, vn = int((sig & f_col).sum()), int((sig & ~f_col).sum()), int((~sig & f_col).sum()), int((~sig & ~f_col).sum())
            rows.append({"Seuil": lbl_t, "Jours": len(obs), "VP": vp, "FP": fp, "FN": fn, "VN": vn,
                         "K06 Sensibilite saison (%)": round(100 * vp / (vp + fn), 1) if (vp + fn) else 0.0, "K07 Jours signal": vp + fp})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

# ---------------------------------------------------------------------------
# 6. KPIs RACER & RESULTATS S3
# ---------------------------------------------------------------------------
elif page.startswith("6 ·"):
    st.subheader("Referentiel Unifie des KPIs (2020–2024 AVEC SIS · 2021–2025 S3 · 2025–2026 Extension)")
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(kpi_box("K01 · Socle SIS (2020–2024)", "154 BDIFF / 2 518 SIS", "47 communes BDIFF · ratio x16,35", CYAN), unsafe_allow_html=True)
    k2.markdown(kpi_box("K01 · Serie S3 (2021–2025)", f"{s3_data.get('k01_total', 147)} feux", "46 communes · 24,92 ha (Linda S3)", BLUE), unsafe_allow_html=True)
    k3.markdown(kpi_box("P02 / P03 (S3 Linda)", f"{s3_data.get('p02_communes_deux_metriques_pct', 100):.0f} % / {s3_data.get('p03_couverture_jours_feu_pct', 53.57):.1f} %", "P01 & P04 non mesures (registres)", AMBER), unsafe_allow_html=True)
    k4.markdown(kpi_box("Charge SUAP 77 (2020–24)", "84,01 %", "463 425 SUAP · 77 645 carences", RED), unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    kpi_table = pd.DataFrame([
        {"Code": "SIS-01", "Indicateur": "Feux de vegetations reels (DGSCGC SIS)", "2020-2024 (AVEC SIS)": "2 518 (#1 IdF)", "2021-2025 (S3)": "2025 non publie", "Cible / Garde-fou": "Couvrir les 93,9 % hors-foret (OroraTech/Brie)"},
        {"Code": "SIS-02", "Indicateur": "Part SUAP & carences ambulancieres", "2020-2024 (AVEC SIS)": "84,01 % (77 645 car.)", "2021-2025 (S3)": "2025 non publie", "Cible / Garde-fou": "-30 a -50 % carences (Hub Sante + Visio)"},
        {"Code": "K01", "Indicateur": "Feux de foret BDIFF type F", "2020-2024 (AVEC SIS)": "154 (47 comm.)", "2021-2025 (S3)": "147 (46 comm.)", "Cible / Garde-fou": "209 sur 2020–2025 (2019 exclu du socle)"},
        {"Code": "K02", "Indicateur": "Surface totale / forestiere (ha)", "2020-2024 (AVEC SIS)": "45,29 / 38,10 ha", "2021-2025 (S3)": "24,92 / 18,78 ha", "Cible / Garde-fou": "Ne jamais melanger avec 2026 (1 960 ha)"},
        {"Code": "K03", "Indicateur": "Severite (ha / 1 000 ha boises)", "2020-2024 (AVEC SIS)": "Mediane 0,030", "2021-2025 (S3)": "Mediane 0,030", "Cible / Garde-fou": "< 0,05 (vs rupture 2026 = 14,0)"},
        {"Code": "K06", "Indicateur": "Couverture jours-feu (validite J+1)", "2020-2024 (AVEC SIS)": "2024 : 0 j Jaune+", "2021-2025 (S3)": "Jaune 20 % / Orange 0 %", "Cible / Garde-fou": "> 80 % sur mars–octobre (PredictOps + IDOT)"},
        {"Code": "K07", "Indicateur": "Charge operationnelle (12h–20h)", "2020-2024 (AVEC SIS)": "90,84 % ha en 12h–20h", "2021-2025 (S3)": "89 j en 2026 (sans SIS)", "Cible / Garde-fou": "-80 % heures-GIFF vs Option B 24h"},
        {"Code": "K09", "Indicateur": "Contenus < 1 ha (proxy TCI_10)", "2020-2024 (AVEC SIS)": "90,91 %", "2021-2025 (S3)": "92,82 % (2020–25)", "Cible / Garde-fou": ">= 95 % (contre-audit satellite FIRMS/EFFIS)"},
        {"Code": "P01-P04", "Indicateur": "Qualite fiches & temps (Linda S3/S4)", "2020-2024 (AVEC SIS)": "P02=100 % · P03=53,6 %", "2021-2025 (S3)": "P01/P04 = null", "Cible / Garde-fou": "Mesurer H01/G01/P04 avant deploiment O4"},
    ])
    st.dataframe(kpi_table, hide_index=True, width="stretch")

    if not synthese_df.empty:
        st.markdown("#### Tableau chronologique 2020–2026 (separation stricte SIS disponible / indisponible)")
        st.dataframe(synthese_df[["annee", "perimetre", "sis_disponible", "total_interventions", "part_suap_pct", "feux_vegetations", "bdiff_feux", "bdiff_surface_ha", "ratio_sis_veg_sur_bdiff"]], hide_index=True, width="stretch")
    if not kpi_sis_df.empty:
        st.markdown("#### Detail des 8 KPIs SIS 77 (`k_sis_01` a `k_sis_08`, calcul reproductible pipeline)")
        st.dataframe(kpi_sis_df[["annee", "k_sis_01_interventions", "k_sis_02_evolution_pct", "k_sis_03_part_incendies_pct", "k_sis_04_part_vegetation_pct", "k_sis_05_part_suap_pct", "k_sis_06_part_carences_pct", "k_sis_07_interventions_jour", "k_sis_08_ratio_sis_bdiff"]], hide_index=True, width="stretch")

# ---------------------------------------------------------------------------
# 7. SIMULATEUR BUDGET, SUAP & 6 SOLUTIONS INNOVANTES
# ---------------------------------------------------------------------------
elif page.startswith("7 ·"):
    st.subheader("Simulateur Multi-Leviers (Budget CASDIS + Desaturation SUAP) & 6 Innovations 2027")
    s1, s2 = st.columns([1, 1.45], gap="medium")
    with s1:
        st.markdown('<div class="panel"><h4>Curseurs interactifs (recalculent ROI & capacite)</h4>', unsafe_allow_html=True)
        jours_jo = st.slider("Jours Jaune + Orange (ete sec 2026 = 89 j)", 10, 120, 89)
        jours_o = st.slider("Dont jours Orange", 0, jours_jo, min(27, jours_jo))
        cout_h = st.slider("Cout complet GIFF (EUR/h · Arrete SPV 2026)", 180, 260, 220)
        red_car_pct = st.slider("Reduction carences SUAP via Hub Sante + Visio (%)", 0, 50, 35)
        dfr_pct = st.slider("Levee de doute Drone-in-a-Box (faux departs evites %)", 0, 40, 20)
        st.markdown("</div>", unsafe_allow_html=True)

    gh_a, gh_b = jours_o * 48, jours_jo * 48
    gh_c_base = int(round((jours_jo - jours_o) * 0.65 * 8 + jours_o * 16 + 150))
    gh_c = int(round(gh_c_base * (1.0 - 0.15 * (dfr_pct / 40.0))))
    ca, cb, cc = gh_a * cout_h / 1000.0, gh_b * cout_h / 1000.0, (gh_c * cout_h + 20000) / 1000.0
    carences_ann = 15529  # moyenne 2020-2024 (77 645 / 5)
    carences_evitees = int(round(carences_ann * red_car_pct / 100.0))
    heures_liberees = int(round(carences_evitees * 1.25 * 3))  # 1h15 x 3 equipiers VSAV

    with s2:
        k_a, k_b, k_c = st.columns(3)
        k_a.markdown(kpi_box("Economie Option C vs B", f"{cb - cc:.0f} kEUR", f"Option C : {cc:.0f} kEUR / saison", EMERALD), unsafe_allow_html=True)
        k_b.markdown(kpi_box("Carences SUAP evitees/an", f"{carences_evitees:,}".replace(",", " "), f"-{red_car_pct} % via Hub Sante + Visio", CYAN), unsafe_allow_html=True)
        k_c.markdown(kpi_box("Heures-pompiers liberees", f"{heures_liberees:,} h".replace(",", " "), "Reallouables en prevention feux", PURPLE), unsafe_allow_html=True)

        sim = pd.DataFrame([
            {"Option": "Option A · Orange 24h", "Cout (kEUR)": round(ca, 1)},
            {"Option": "Option B · Jaune 24h", "Cout (kEUR)": round(cb, 1)},
            {"Option": "Option C · 12h–20h + IA", "Cout (kEUR)": round(cc, 1)},
        ])
        fig_r = px.bar(sim, x="Option", y="Cout (kEUR)", color="Option", text="Cout (kEUR)",
                       color_discrete_map={"Option A · Orange 24h": BAR_MUTED, "Option B · Jaune 24h": RED, "Option C · 12h–20h + IA": EMERALD},
                       title="Budget saisonnier simule selon vos parametres")
        fig_r.update_layout(showlegend=False)
        chart(fig_r, "roi-bar", height=290)

    st.divider()
    st.subheader("Portefeuille des 6 Solutions Innovantes pour toute la Seine-et-Marne")
    innov = pd.DataFrame([
        {"Code": "I1", "Solution": "PredictOps sur NexSIS 18-112 (CNRS × SDIS 25)", "Cible": "SUAP + Feux J+3", "Zone 77": "Tout le 77 (CODIS)", "Impact": 95, "Maturite": 92, "Horizon": "2027 (Court terme)", "Preuve": "SDIS 77 deja sur NexSIS (S1 2025)"},
        {"Code": "I2", "Solution": "Hub Sante (NexSIS–SAMU) + Visio 18/15 + VLI", "Cible": "Desaturation SUAP (84 %)", "Zone 77": "Tout le 77", "Impact": 93, "Maturite": 90, "Horizon": "2027 (Court terme)", "Preuve": "SDIS 71 (sept. 2026) · -50 % carences SDIS 63"},
        {"Code": "I3", "Solution": "Detection hybride : Pyronear + 600 Silvanet + Satellite OroraTech", "Cible": "Foret + 93,9 % hors-foret", "Zone 77": "Fontainebleau + Brie + A4/A5/A6", "Impact": 94, "Maturite": 86, "Horizon": "2027–2028", "Preuve": "Pyronear -20 min · 600 Silvanet signes 77 · Grece 2026"},
        {"Code": "I4", "Solution": "Drone-in-a-Box (DJI Dock 3 embarque / Dryad Silvaguard)", "Cible": "Levee de doute + tourbe", "Zone 77": "Fontainebleau + Brie", "Impact": 84, "Maturite": 78, "Horizon": "2027–2028", "Preuve": "Drones thermiques ONF/SDIS 77 · 3 min → 12 min Dryad"},
        {"Code": "I5", "Solution": "Robotique terrestre Shark Robotics Colossus / Rhyno", "Cible": "Zones dangereuses (effectif reduit)", "Zone 77": "Autoroutes, rails, hangars Brie", "Impact": 82, "Maturite": 88, "Horizon": "2027–2028", "Preuve": "Made in France · BSPP, SDIS 13, 3 000 L/min"},
        {"Code": "I6", "Solution": "Flotte bi-risque CCFMUHP + Pacte Agricole Brie + OLD 18 comm.", "Cible": "Polyvalence urbain/chaumes", "Zone 77": "Toute la Seine-et-Marne", "Impact": 90, "Maturite": 94, "Horizon": "2027–2030", "Preuve": "SDIS 32/81/23 · 45 agriculteurs 50 EUR/h · Arrete avril 2026"},
    ])
    fig_inn = px.scatter(
        innov, x="Maturite", y="Impact", size="Impact", color="Horizon", hover_name="Solution", text="Code",
        size_max=34, color_discrete_sequence=[EMERALD, CYAN, PURPLE],
        title="Matrice Maturite x Impact des 6 Solutions Innovantes SDIS 77",
        labels={"Maturite": "Maturite de deploiement (/100)", "Impact": "Impact operationnel 77 (/100)"},
    )
    fig_inn.update_traces(textposition="middle center")
    fig_inn.update_xaxes(range=[70, 100])
    fig_inn.update_yaxes(range=[75, 100])
    chart(fig_inn, "innov-matrix", height=360)
    st.dataframe(innov[["Code", "Solution", "Cible", "Zone 77", "Horizon", "Preuve"]], hide_index=True, width="stretch")

# ---------------------------------------------------------------------------
# 8. QUALITE, SOURCES & TELECHARGEMENT CSV DIRECT
# ---------------------------------------------------------------------------
elif page.startswith("8 ·"):
    st.subheader("Audit Qualite (SIS 2020–2024 + BDIFF) & Export Direct des Tables Gold CSV")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown('<div class="panel"><h4>Anomalies detectees & corrigees dans DGSCGC SIS</h4>', unsafe_allow_html=True)
        for anom in sis_report.get("anomalies_qualite", ["Corruptions encodage 2022/2024 corrigees", "0 fausses alertes declarees en 77"]):
            st.markdown(f'<div class="note-row amber">{anom}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="panel">
          <h4>Regle de non-melange des periodes</h4>
          <div class="note-row"><strong>2020–2024 (AVEC SIS)</strong> : 551 641 interventions, 2 518 feux de vegetations, 154 BDIFF (45,29 ha).</div>
          <div class="note-row red"><strong>2025–2026 (SANS SIS)</strong> : 55 BDIFF (2025), 22 → 89 j Jaune/Orange MDF, 1 960 ha (juil. 2026).</div>
          <div class="note-row emerald"><strong>2019 (Archive)</strong> : 12 feux BDIFF exclus du socle principal pour aligner le depart sur 2020.</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("#### Telechargement direct des CSV Gold travailles (egalement presents apres `git pull`)")
    dl_cols = st.columns(4)
    dl_items = [
        ("kpi_interventions_sis_77_2020_2024.csv", "8 KPIs SIS 77 (2020–2024)"),
        ("fact_croisement_bdiff_sis_77_2020_2024.csv", "Croisement BDIFF x SIS"),
        ("fact_interventions_sis_france_2020_2024.csv", "SIS France (107 depts)"),
        ("fact_incendies.csv", "BDIFF Incendies Gold"),
    ]
    for idx_dl, (fname, label_dl) in enumerate(dl_items):
        fpath = GOLD / fname
        if fpath.exists():
            dl_cols[idx_dl].download_button(
                label=f"Telecharger {label_dl}",
                data=fpath.read_bytes(),
                file_name=fname,
                mime="text/csv",
                width="stretch",
            )
