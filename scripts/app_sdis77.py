"""SDIS 77 — Observatoire & Aide a la Decision Feux de Foret (Saison 2027).

Interface institutionnelle (Mode Nuit / Mode Jour) alimentee par :
- Le pipeline Gold (fact_incendies.csv, dim_commune_foret.csv, fact_meteo_danger.csv, kpi_seuils.csv)
- Les resultats reproductibles KPI S3 (kpi/calculs/resultats_s3.json)
- Les enrichissements consolides (INSEE 2023, Arrete 13 avril 2026, IGN BD TOPO 2026 WUI 64 communes)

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
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "scripts/pipeline_modelisation/data/processed/gold"
RAW = ROOT / "scripts/pipeline_modelisation/data/raw"
DOCS = ROOT / "docs/analyse"
KPI_JSON = ROOT / "kpi/calculs/resultats_s3.json"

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
    {"nom": "Trois-Pignons / Faisanderie (Megafeu juil. 2026 · 1 960 ha)", "lat": 48.374, "lon": 2.556, "taille": 18, "couleur": "#EF4444"},
    {"nom": "Station Pyronear · Fontainebleau (detection avril 2026 -20 min)", "lat": 48.409, "lon": 2.695, "taille": 13, "couleur": "#10B981"},
    {"nom": "Extension Pyronear · Massif de Crecy (Vague 1 S3)", "lat": 48.842, "lon": 2.912, "taille": 11, "couleur": "#3B82F6"},
    {"nom": "Extension Pyronear · Massif de Villefermoy (Vague 1 S3)", "lat": 48.555, "lon": 2.968, "taille": 11, "couleur": "#3B82F6"},
    {"nom": "Pacte Moissons Sures · Plaine de la Brie (S4)", "lat": 48.635, "lon": 3.120, "taille": 12, "couleur": "#F59E0B"},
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

st.set_page_config(
    page_title="SDIS 77 — Observatoire Feux de Foret",
    layout="wide",
    initial_sidebar_state="expanded",
)


def fail(msg: str) -> None:
    st.error(msg)
    st.stop()


@st.cache_data(show_spinner=False)
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig", dtype={"code_insee": "string"})


@st.cache_data(show_spinner=False)
def load_s3_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def map_geojson(path: str) -> dict:
    import geopandas as gpd
    gdf = gpd.read_file(path)
    key = "code_insee" if "code_insee" in gdf else "code"
    gdf["code_insee"] = gdf[key].astype("string").str.zfill(5)
    gdf = gdf[gdf["code_insee"].str.startswith("77", na=False)].to_crs(4326)
    gdf["geometry"] = gdf.geometry.simplify(0.0007, preserve_topology=True)
    return json.loads(gdf[["code_insee", "geometry"]].to_json())


# ---------------------------------------------------------------------------
# Chargement des tables Gold + Enrichissements (64 communes) + KPIs S3
# ---------------------------------------------------------------------------
for req in ["incendies", "foret"]:
    if not SOURCES[req].exists():
        fail(f"Table Gold absente : {SOURCES[req].relative_to(ROOT)}. Executez `python scripts/run_all.py`.")

fires = load_csv(SOURCES["incendies"]).copy()
forests = load_csv(SOURCES["foret"]).copy()
meteo = load_csv(SOURCES["meteo"]).copy() if SOURCES["meteo"].exists() else None
insee_df = load_csv(SOURCES["insee"]).copy() if SOURCES["insee"].exists() else pd.DataFrame()
wui_df = load_csv(SOURCES["wui"]).copy() if SOURCES["wui"].exists() else pd.DataFrame()
s3_data = load_s3_json(KPI_JSON)

fires["code_insee"] = fires["code_insee"].astype("string").str.zfill(5)
fires["date_alerte"] = pd.to_datetime(fires["date_alerte"], errors="coerce")
for c in ["surface_brulee_ha", "surface_foret_ha"]:
    fires[c] = pd.to_numeric(fires[c], errors="coerce")
fires["annee"] = fires["date_alerte"].dt.year.astype(int)
fires["mois"] = fires["date_alerte"].dt.month.astype(int)
fires["saison"] = fires["mois"].map(SEASONS)
fires["zone_77"] = np.where(fires["code_insee"].isin(FONT_MASSIF_12), "Massif Fontainebleau (12)", "Reste du 77")
fires["heure"] = pd.to_datetime(fires["date_heure_alerte"], errors="coerce").dt.hour if "date_heure_alerte" in fires.columns else np.nan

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
terr["massif_classe_2026"] = terr.get("massif_classe_2026", False).astype(str).str.lower().eq("true")
for c in ["population_municipale_2023", "nb_residentiels", "nb_batiments"] + [f"nb_residentiels_proches_{d}m" for d in [50, 100, 200]] + [f"part_residentiels_{d}m_pct" for d in [50, 100, 200]]:
    if c in terr.columns:
        terr[c] = pd.to_numeric(terr[c], errors="coerce")

y_min, y_max = int(fires["annee"].min()), int(fires["annee"].max())

# ---------------------------------------------------------------------------
# Sidebar institutionnelle, Mode Nuit / Mode Jour & filtres
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### SDIS 77 · Pilotage 2027")
    theme_mode = st.radio("Apparence", ["Mode Nuit", "Mode Jour"], index=0, horizontal=True)
    st.divider()
    page = st.radio(
        "Section",
        [
            "Synthese decisionnelle",
            "Evolution temporelle & Saisons",
            "Cartographie & Interface WUI",
            "Meteo, Seuils & Option C",
            "KPIs RACER & Resultats S3",
            "Budget CASDIS & Solutions",
            "Tracabilite des sources",
        ],
        index=0,
    )
    st.divider()
    st.markdown("**Filtres d'analyse**")
    scope = st.selectbox(
        "Perimetre territorial",
        ["Departement 77 (complet)", "Massif de Fontainebleau (12 communes)", "Reste du 77", "Commune specifique"],
    )
    selected_commune = None
    if scope == "Commune specifique":
        c_list = sorted(terr.loc[terr["code_insee"].isin(fires["code_insee"].unique()), "nom_officiel"].unique().tolist())
        selected_commune = st.selectbox("Commune", c_list)

    yr_range = st.slider("Periode BDIFF", y_min, y_max, (y_min, y_max))
    season_sel = st.selectbox("Saison", ["Toutes saisons", "Printemps (mars-mai)", "Ete (juin-aout)", "Automne (sept.-nov.)", "Hiver (dec.-fevr.)"])
    distance = st.radio("Rayon WUI (BD TOPO)", [50, 100, 200], index=1, format_func=lambda x: f"{x} m", horizontal=True)
    st.divider()
    st.caption("Referentiels : BDIFF 2019-2025 · BD Foret V2 · BD TOPO 2026 · MDF 2024-2026 · INSEE 2023")

# ---------------------------------------------------------------------------
# Palette dynamique Mode Nuit / Mode Jour
# ---------------------------------------------------------------------------
IS_LIGHT = theme_mode == "Mode Jour"
if IS_LIGHT:
    BG = "#F8FAFC"
    SIDEBAR_BG = "#FFFFFF"
    CARD = "#FFFFFF"
    SUB_BG = "#F1F5F9"
    BORDER = "#E2E8F0"
    GRID = "#E2E8F0"
    TXT = "#0F172A"
    MUTED = "#475569"
    TAG_BG = "#F1F5F9"
    TAG_BORDER = "#CBD5E1"
    BLUE = "#2563EB"
    EMERALD = "#059669"
    AMBER = "#D97706"
    RED = "#DC2626"
    MAP_STYLE = "carto-positron"
    MAP_SCALE = ["#F1F5F9", "#93C5FD", "#2563EB", "#F59E0B", "#DC2626"]
    BAR_MUTED = "#CBD5E1"
else:
    BG = "#0B1120"
    SIDEBAR_BG = "#090E1A"
    CARD = "#111827"
    SUB_BG = "#0F172A"
    BORDER = "#1F2937"
    GRID = "#1E293B"
    TXT = "#F8FAFC"
    MUTED = "#94A3B8"
    TAG_BG = "#1E293B"
    TAG_BORDER = "#334155"
    BLUE = "#3B82F6"
    EMERALD = "#10B981"
    AMBER = "#F59E0B"
    RED = "#EF4444"
    MAP_STYLE = "carto-darkmatter"
    MAP_SCALE = ["#111827", "#1E3A8A", "#2563EB", "#F59E0B", "#EF4444"]
    BAR_MUTED = "#334155"

st.markdown(f"""
<style>
  .stApp {{ background: {BG}; color: {TXT}; font-family: 'Inter', system-ui, -apple-system, sans-serif; }}
  section[data-testid="stSidebar"] {{ background: {SIDEBAR_BG}; border-right: 1px solid {BORDER}; }}
  section[data-testid="stSidebar"] * {{ color: {TXT}; }}
  .block-container {{ padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1480px; }}
  h1, h2, h3, h4, p, li, label {{ color: {TXT} !important; }}
  .inst-header {{
    background: {CARD}; border: 1px solid {BORDER}; border-top: 3px solid {BLUE};
    border-radius: 8px; padding: 16px 22px; margin-bottom: 18px;
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
  }}
  .inst-eyebrow {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.09em; color: {BLUE}; font-weight: 700; }}
  .inst-title {{ font-size: 1.32rem; font-weight: 700; color: {TXT}; margin: 3px 0; }}
  .inst-sub {{ font-size: 0.82rem; color: {MUTED}; }}
  .inst-tag {{
    font-size: 0.75rem; font-weight: 600; color: {TXT}; background: {TAG_BG};
    border: 1px solid {TAG_BORDER}; border-radius: 6px; padding: 5px 10px; margin-left: 6px;
  }}
  .kpi {{
    background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px; padding: 14px 16px;
  }}
  .kpi-lbl {{ font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.05em; color: {MUTED}; }}
  .kpi-val {{ font-size: 1.65rem; font-weight: 700; color: {TXT}; margin: 4px 0; }}
  .kpi-sub {{ font-size: 0.78rem; color: {MUTED}; }}
  .panel {{
    background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px; padding: 16px 18px; margin-bottom: 12px;
  }}
  .note-row {{
    border-left: 3px solid {BLUE}; background: {SUB_BG}; color: {TXT}; padding: 10px 12px;
    border-radius: 0 6px 6px 0; margin-bottom: 9px; font-size: 0.83rem; line-height: 1.4;
  }}
  .note-row.red {{ border-left-color: {RED}; }}
  .note-row.amber {{ border-left-color: {AMBER}; }}
  .note-row.emerald {{ border-left-color: {EMERALD}; }}
</style>
""", unsafe_allow_html=True)


def chart(fig: go.Figure, key: str, height: int = 330) -> None:
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=42, b=46),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, system-ui, sans-serif", size=12, color=TXT),
        title_font=dict(size=14, color=TXT),
        hoverlabel=dict(bgcolor=CARD, font_color=TXT, bordercolor=BORDER),
        legend=dict(orientation="h", yanchor="top", y=-0.16, x=0, font=dict(color=MUTED, size=11)),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, color=MUTED)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, color=MUTED)
    st.plotly_chart(fig, use_container_width=True, key=key, config={"displaylogo": False})


def kpi_box(label: str, val: str, sub: str, accent: str = MUTED) -> str:
    return (
        f'<div class="kpi"><div class="kpi-lbl">{label}</div>'
        f'<div class="kpi-val">{val}</div>'
        f'<div class="kpi-sub" style="color:{accent};">{sub}</div></div>'
    )


# ---------------------------------------------------------------------------
# Filtrage dynamique
# ---------------------------------------------------------------------------
if scope == "Massif de Fontainebleau (12 communes)":
    codes = set(FONT_MASSIF_12)
elif scope == "Reste du 77":
    codes = set(terr["code_insee"]) - FONT_MASSIF_12
elif scope == "Commune specifique" and selected_commune:
    codes = set(terr.loc[terr["nom_officiel"] == selected_commune, "code_insee"])
else:
    codes = set(terr["code_insee"])

filtered = fires.loc[fires["code_insee"].isin(codes) & fires["annee"].between(yr_range[0], yr_range[1])].copy()
if season_sel != "Toutes saisons":
    s_key = season_sel.split(" ")[0]
    filtered = filtered[filtered["saison"] == s_key]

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

st.markdown(f"""
<div class="inst-header">
  <div>
    <div class="inst-eyebrow">Departement de Seine-et-Marne · Preparation Saison Feux 2027</div>
    <div class="inst-title">SDIS 77 — Observatoire Territorial & Aide a la Decision</div>
    <div class="inst-sub">Perimetre : {scope} · Periode : {yr_range[0]}–{yr_range[1]} · {season_sel} · {theme_mode}</div>
  </div>
  <div>
    <span class="inst-tag">BDIFF : {len(fires)} feux</span>
    <span class="inst-tag">MDF : {len(meteo) if meteo is not None else 0} jours</span>
    <span class="inst-tag" style="border-color:{EMERALD}; color:{EMERALD};">Option C · 150–250 kEUR</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 1. SYNTHESE DECISIONNELLE
# ---------------------------------------------------------------------------
if page == "Synthese decisionnelle":
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(kpi_box("Incendies declares (BDIFF)", f"{n_feux}", f"{n_comm} communes touchees", BLUE), unsafe_allow_html=True)
    k2.markdown(kpi_box("Surface brulee / foret", f"{surf_tot:.2f} ha", f"dont {surf_for:.2f} ha foret (hors rupture juil. 2026)", AMBER), unsafe_allow_html=True)
    k3.markdown(kpi_box("Maitrise initiale (< 1 ha · K09)", f"{k09_pct:.1f} %", f"Fenetre 12h–20h : {h12_20_pct:.1f} % des departs", EMERALD), unsafe_allow_html=True)
    k4.markdown(kpi_box("Rupture juil. 2026 · Trois-Pignons", "1 960 ha", "37x BDIFF 2019–2025 · 11 j Orange · 48 j tourbe", RED), unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    col_m, col_n = st.columns([1.85, 1], gap="medium")
    with col_m:
        paths = list(RAW.rglob("communes-50m.geojson"))
        if paths:
            geojson = map_geojson(str(paths[0]))
            fig_map = px.choropleth_map(
                view_terr, geojson=geojson, locations="code_insee", featureidkey="properties.code_insee",
                color="nb_feux", hover_name="nom_officiel",
                hover_data={"code_insee": True, "nb_feux": True, "surface_foret_ha": ":.2f", "k03_filtre": ":.2f"},
                color_continuous_scale=MAP_SCALE, map_style=MAP_STYLE,
                center={"lat": 48.56, "lon": 2.79}, zoom=8.1, opacity=0.84,
                title="Distribution communale des incendies (BDIFF) et points strategiques",
            )
            fig_map.add_trace(go.Scattermap(
                lat=STRATEGIC_POINTS["lat"], lon=STRATEGIC_POINTS["lon"], mode="markers",
                marker=dict(size=STRATEGIC_POINTS["taille"], color=STRATEGIC_POINTS["couleur"]),
                text=STRATEGIC_POINTS["nom"], hoverinfo="text", name="Points strategiques",
            ))
            fig_map.update_traces(marker_line_color=BORDER, marker_line_width=0.6, selector=dict(type="choroplethmap"))
            fig_map.update_layout(coloraxis_colorbar=dict(title="Feux", len=0.65, thickness=12))
            chart(fig_map, "ov-map", height=440)

    with col_n:
        st.markdown('<div class="panel"><h4 style="margin:0 0 12px 0;">Constats cles pour le CASDIS</h4>', unsafe_allow_html=True)
        st.markdown("""
        <div class="note-row red"><strong>Risque a queue lourde (Juillet 2026)</strong><br>Trois-Pignons : 1 960 ha detruits (~10 % du massif), 1 000 pompiers et 104 agriculteurs mobilises.</div>
        <div class="note-row amber"><strong>Angle mort printanier (Avril)</strong><br>34,39 % des feux BDIFF (76/221, dont 38 en avril) surviennent hors campagne juin–sept. de Meteo des Forets.</div>
        <div class="note-row"><strong>Dualite Fontainebleau / Reste 77</strong><br>Fontainebleau (12 comm.) = 71,95 % des feux. Reste 77 = +64,83 % de surface moyenne par feu.</div>
        <div class="note-row emerald"><strong>Preuve Pyronear (Avril 2026)</strong><br>Detection optique a Fontainebleau 20 min avant le 18. Maillage 77-91-78 sans licence logicielle.</div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1.15, 1.15, 0.9], gap="medium")
    with c1:
        if filtered["heure"].notna().any():
            hourly = pd.DataFrame({"heure": range(24)}).merge(
                filtered.groupby("heure")["id_incendie"].nunique().reset_index(name="feux"), on="heure", how="left"
            ).fillna(0)
            hourly["plage"] = np.where((hourly["heure"] >= 12) & (hourly["heure"] <= 19), "Fenetre 12h–20h (Option C)", "Hors fenetre")
            fig_h = px.bar(hourly, x="heure", y="feux", color="plage",
                           color_discrete_map={"Fenetre 12h–20h (Option C)": BLUE, "Hors fenetre": BAR_MUTED},
                           title="Profil horaire (12h–20h = 66,97 % feux / 90,25 % ha)", labels={"heure": "Heure", "feux": "Feux"})
            fig_h.update_xaxes(dtick=2)
            chart(fig_h, "ov-hour", height=310)
    with c2:
        top10 = view_terr[view_terr["nb_feux"] > 0].nlargest(10, "nb_feux").sort_values("nb_feux")
        fig_t = px.bar(top10, x="nb_feux", y="nom_officiel", orientation="h", color="nb_feux",
                       color_continuous_scale=MAP_SCALE, title="Top 10 communes par frequence",
                       labels={"nb_feux": "Incendies", "nom_officiel": ""})
        fig_t.update_layout(coloraxis_showscale=False)
        chart(fig_t, "ov-top", height=310)
    with c3:
        dual = filtered.groupby("zone_77")["id_incendie"].nunique().reset_index(name="feux")
        fig_d = px.pie(dual, values="feux", names="zone_77", hole=0.62, title="Part des departs par territoire",
                       color="zone_77", color_discrete_map={"Massif Fontainebleau (12)": RED, "Reste du 77": BLUE})
        chart(fig_d, "ov-dual", height=310)

# ---------------------------------------------------------------------------
# 2. EVOLUTION TEMPORELLE & SAISONS (Diagrammes Linda V3 restaures)
# ---------------------------------------------------------------------------
elif page == "Evolution temporelle & Saisons":
    st.subheader("Quand les incendies sont-ils signales ? (Series continues & Saisonnalite)")
    granularity = st.radio("Granularite temporelle", ["Mois", "Semaine", "Jour"], horizontal=True)
    view = filtered.copy()
    if view.empty:
        st.info("Aucun incendie sur la periode et les filtres selectionnes.")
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
            fig_a.update_traces(line_color=RED, fillcolor="rgba(239, 68, 68, 0.16)")
            chart(fig_a, "ev-area", height=350)
        with c2:
            fig_s = px.line(chart_data, x="periode", y="surface_foret_ha", markers=True,
                            title="Surface forestiere touchee (ha)", labels={"periode": "Date", "surface_foret_ha": "Hectares"})
            fig_s.update_traces(line_color=EMERALD, marker_color=EMERALD)
            chart(fig_s, "ev-surf", height=350)

        c3, c4 = st.columns(2, gap="medium")
        with c3:
            annual = view.groupby("annee", as_index=False)["id_incendie"].nunique().rename(columns={"id_incendie": "incendies"})
            fig_an = px.line(annual, x="annee", y="incendies", markers=True, title="Evolution annuelle des feux",
                             labels={"annee": "Annee", "incendies": "Nombre d'incendies"})
            fig_an.update_traces(line_color=RED, marker_size=9)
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
                fig_hl.update_traces(line_color=BLUE, marker_size=7)
                fig_hl.update_xaxes(dtick=2)
                chart(fig_hl, "ev-hl", height=320)

        st.divider()
        st.subheader("Saisons des incendies & Heatmap Annee x Saison")
        counts = view.groupby("saison")["id_incendie"].nunique().reindex(SEASON_ORDER, fill_value=0).reset_index(name="incendies")
        s1, s2 = st.columns([1, 1.35], gap="medium")
        with s1:
            fig_pie = px.pie(counts, values="incendies", names="saison", hole=0.62, title="Repartition par saison",
                             color="saison", color_discrete_map={"Hiver": "#64748B", "Printemps": EMERALD, "Ete": RED, "Automne": AMBER})
            chart(fig_pie, "ev-pie", height=350)
        with s2:
            matrix = view.groupby(["annee", "saison"])["id_incendie"].nunique().reset_index(name="incendies")
            matrix["saison"] = pd.Categorical(matrix["saison"], categories=SEASON_ORDER, ordered=True)
            pivot = matrix.pivot(index="annee", columns="saison", values="incendies").reindex(columns=SEASON_ORDER).fillna(0)
            fig_hm = px.imshow(pivot, labels=dict(x="Saison", y="Annee", color="Feux"), text_auto=True,
                               color_continuous_scale=MAP_SCALE, aspect="auto", title="Incendies par annee et saison (Heatmap)")
            chart(fig_hm, "ev-hm", height=350)

# ---------------------------------------------------------------------------
# 3. CARTOGRAPHIE & WUI (64 COMMUNES)
# ---------------------------------------------------------------------------
elif page == "Cartographie & Interface WUI":
    st.subheader("Exposition territoriale & Interface Habitat-Foret (64 communes · 161 321 batiments)")
    opts = {
        "Nombre d'incendies (BDIFF)": "nb_feux",
        "Surface forestiere brulee (ha)": "surface_foret_ha",
        "Indice K03 (ha / 1 000 ha boises)": "k03_filtre",
        f"Part des residentiels <= {distance} m (BD TOPO %)": "pct_residentiel",
        "Population municipale (INSEE 2023)": "population_municipale_2023",
    }
    lbl = st.selectbox("Indicateur cartographie", list(opts))
    col = opts[lbl]

    a, b = st.columns([1.45, 1], gap="medium")
    with a:
        paths = list(RAW.rglob("communes-50m.geojson"))
        if paths:
            geojson = map_geojson(str(paths[0]))
            fig_m2 = px.choropleth_map(
                view_terr, geojson=geojson, locations="code_insee", featureidkey="properties.code_insee",
                color=col, hover_name="nom_officiel",
                hover_data={"code_insee": True, "nb_feux": True, "surface_foret_ha": ":.2f", "k03_filtre": ":.2f", "massif_classe_2026": True},
                color_continuous_scale=MAP_SCALE, map_style=MAP_STYLE,
                center={"lat": 48.56, "lon": 2.79}, zoom=8.1, opacity=0.85, title=lbl,
            )
            fig_m2.update_traces(marker_line_color=BORDER, marker_line_width=0.6, selector=dict(type="choroplethmap"))
            chart(fig_m2, "wui-map", height=480)
    with b:
        sub = view_terr.dropna(subset=["pct_residentiel"])
        if not sub.empty:
            fig_sc = px.scatter(
                sub, x="nb_feux", y="pct_residentiel", size="nb_residentiels", color="massif_classe_2026",
                hover_name="nom_officiel", size_max=30,
                title=f"Incendies vs proximite residentielle <= {distance} m",
                color_discrete_map={True: RED, False: BLUE},
                labels={"nb_feux": "Incendies", "pct_residentiel": f"Residentiels <= {distance} m (%)", "massif_classe_2026": "Arrete 2026"},
            )
            chart(fig_sc, "wui-scatter", height=480)

    top_wui = view_terr.dropna(subset=["pct_residentiel"]).nlargest(15, "pct_residentiel").sort_values("pct_residentiel")
    if not top_wui.empty:
        fig_wb = px.bar(top_wui, x="pct_residentiel", y="nom_officiel", orientation="h",
                        title=f"Top 15 communes : proximite residentielle a {distance} m (%)",
                        labels={"pct_residentiel": "Part (%)", "nom_officiel": "Commune"},
                        color="pct_residentiel", color_continuous_scale=MAP_SCALE)
        fig_wb.update_layout(coloraxis_showscale=False)
        chart(fig_wb, "wui-top15", height=390)

    tbl = view_terr[view_terr["nb_feux"] > 0][
        ["nom_officiel", "code_insee", "nb_feux", "surface_foret_ha", "k03_filtre", "annees_actives", "massif_classe_2026", "population_municipale_2023", "pct_residentiel"]
    ].sort_values("nb_feux", ascending=False)
    st.dataframe(
        tbl, hide_index=True, use_container_width=True,
        column_config={
            "nom_officiel": "Commune", "code_insee": "INSEE", "nb_feux": st.column_config.NumberColumn("Feux", format="%d"),
            "surface_foret_ha": st.column_config.NumberColumn("Surface foret (ha)", format="%.2f"),
            "k03_filtre": st.column_config.NumberColumn("K03", format="%.2f"),
            "annees_actives": st.column_config.NumberColumn("Annees actives", format="%d"),
            "massif_classe_2026": "Arrete 2026",
            "population_municipale_2023": st.column_config.NumberColumn("Pop. 2023", format="%d"),
            "pct_residentiel": st.column_config.NumberColumn(f"WUI <= {distance} m (%)", format="%.1f %%"),
        },
    )

# ---------------------------------------------------------------------------
# 4. METEO, SEUILS & OPTION C
# ---------------------------------------------------------------------------
elif page == "Meteo, Seuils & Option C":
    st.subheader("Volatilite Meteo des Forets (2024–2026) & Calibration du Seuil")
    c1, c2, c3 = st.columns(3)
    c1.markdown(kpi_box("Campagne 2024 (120 j)", "0 j Jaune+", "120 Vert · ete humide", EMERALD), unsafe_allow_html=True)
    c2.markdown(kpi_box("Campagne 2025 (120 j)", "22 j Jaune+", "21 Jaune · 1 Orange (K06 = 20 %)", AMBER), unsafe_allow_html=True)
    c3.markdown(kpi_box("Campagne 2026 (131 j)", "89 j Jaune+", "62 Jaune · 27 Orange (x4,05 vs 2025)", RED), unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    m1, m2 = st.columns(2, gap="medium")
    with m1:
        if meteo is not None and not meteo.empty:
            mdf = meteo.copy()
            mdf["date_validite"] = pd.to_datetime(mdf["date_validite"], errors="coerce")
            mdf["annee"] = mdf["date_validite"].dt.year.astype(str)
            mdf["niveau"] = mdf["niveau_danger"].map({1: "1 - Vert", 2: "2 - Jaune", 3: "3 - Orange", 4: "4 - Rouge"})
            agg = mdf.groupby(["annee", "niveau"]).size().reset_index(name="jours")
            fig_m = px.bar(agg, x="annee", y="jours", color="niveau", barmode="stack",
                           title="Niveaux Meteo des Forets 77 (2024–2026)",
                           color_discrete_map={"1 - Vert": EMERALD, "2 - Jaune": AMBER, "3 - Orange": RED, "4 - Rouge": "#991B1B"})
            chart(fig_m, "m-stack", height=350)
    with m2:
        monthly = pd.DataFrame({"mois": range(1, 13)}).merge(
            filtered.groupby("mois")["id_incendie"].nunique().reset_index(name="feux"), on="mois", how="left"
        ).fillna(0)
        monthly["nom_mois"] = monthly["mois"].map(MONTHS)
        monthly["couverture"] = np.where(monthly["mois"].isin([6, 7, 8, 9]), "En campagne MDF (juin–sept.)", "Hors-saison MDF (34,39 %)")
        fig_mo = px.bar(monthly, x="nom_mois", y="feux", color="couverture",
                        color_discrete_map={"En campagne MDF (juin–sept.)": BLUE, "Hors-saison MDF (34,39 %)": RED},
                        title="Saisonnalite des feux : pic d'avril hors-saison (38 feux)", labels={"nom_mois": "", "feux": "Feux"})
        chart(fig_mo, "m-mo", height=350)

    if meteo is not None and not meteo.empty:
        st.markdown("#### Matrice de validation stricte 2024–2025 (240 jours communs BDIFF / MDF)")
        obs = meteo.copy()
        obs["date_validite"] = pd.to_datetime(obs["date_validite"], errors="coerce").dt.normalize()
        obs = obs[obs["date_validite"].dt.year.isin([2024, 2025])].drop_duplicates("date_validite")
        dates_feu = set(fires["date_alerte"].dt.normalize())
        obs["jour_feu"] = obs["date_validite"].isin(dates_feu)
        rows = []
        for thr, lbl in [(2, "Jaune ou plus (>= 2)"), (3, "Orange ou plus (>= 3)")]:
            sig = obs["niveau_danger"] >= thr
            f_col = obs["jour_feu"]
            vp, fp, fn, vn = int((sig & f_col).sum()), int((sig & ~f_col).sum()), int((~sig & f_col).sum()), int((~sig & ~f_col).sum())
            rows.append({"Seuil": lbl, "Jours": len(obs), "VP": vp, "FP": fp, "FN": fn, "VN": vn,
                         "K06 Sensibilite saison (%)": round(100 * vp / (vp + fn), 1) if (vp + fn) else 0.0, "K07 Jours signal": vp + fp})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

# ---------------------------------------------------------------------------
# 5. KPIs RACER & RESULTATS S3 (Livrables kpi/ de Linda + synthese 77)
# ---------------------------------------------------------------------------
elif page == "KPIs RACER & Resultats S3":
    st.subheader("Referentiel des KPIs RACER & Calculs Reproductibles S3 (`kpi/calculs/resultats_s3.json`)")
    k1, k2, k3, k4 = st.columns(4)
    k01_s3 = s3_data.get("k01_total", 147)
    k02_s3 = s3_data.get("k02_surface_totale_ha", 24.9238)
    p02_s3 = s3_data.get("p02_communes_deux_metriques_pct", 100.0)
    p03_s3 = s3_data.get("p03_couverture_jours_feu_pct", 53.57)
    k1.markdown(kpi_box("K01 · Serie S3 (2021–2025)", f"{k01_s3} feux", f"{s3_data.get('nombre_communes_avec_feu', 46)} communes (221 sur 2019–2025)", BLUE), unsafe_allow_html=True)
    k2.markdown(kpi_box("K02 · Surface S3 (2021–2025)", f"{k02_s3:.2f} ha", f"dont {s3_data.get('surface_foret_ha', 18.7792):.2f} ha forestiers", AMBER), unsafe_allow_html=True)
    k3.markdown(kpi_box("P02 · Double metrique", f"{p02_s3:.0f} %", "46/46 communes · P01 non mesure (registre absent)", EMERALD), unsafe_allow_html=True)
    k4.markdown(kpi_box("P03 · Couverture meteo", f"{p03_s3:.2f} %", "30/56 jours-feu apparies (2024–2025)", RED), unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    kpi_table = pd.DataFrame([
        {"Code": "K01", "Indicateur": "Nombre d'incendies BDIFF type F", "2021-2025 (S3)": "147 feux (46 comm.)", "2019-2025 (Elargi)": "221 feux (64 comm.)", "Cible / Garde-fou": "Suivi annuel + variation max (+45 en 2025)"},
        {"Code": "K02", "Indicateur": "Surface totale parcourue (ha)", "2021-2025 (S3)": "24,92 ha (18,78 foret)", "2019-2025 (Elargi)": "52,91 ha (45,72 foret)", "Cible / Garde-fou": "Separer surface totale vs forestiere"},
        {"Code": "K03", "Indicateur": "Severite (ha / 1 000 ha boises)", "2021-2025 (S3)": "Mediane 0,030", "2019-2025 (Elargi)": "Rupture 2026 : 14,000", "Cible / Garde-fou": "Maintenir < 0,05 (zero event > 1,0)"},
        {"Code": "K06", "Indicateur": "Couverture jours-feu (validite J+1)", "2021-2025 (S3)": "Jaune 20 % / Orange 0 %", "2019-2025 (Elargi)": "10,71 % annuel (34,4 % hors ete)", "Cible / Garde-fou": "> 80 % sur mars–octobre (IDOT-77)"},
        {"Code": "K07", "Indicateur": "Charge operationnelle (12h–20h)", "2021-2025 (S3)": "22 j (2025) / 89 j (2026)", "2019-2025 (Elargi)": "4 272 GIFF-h (Option B)", "Cible / Garde-fou": "~38 j equiv. 24h / -80 % heures-GIFF"},
        {"Code": "K09", "Indicateur": "Feux contenus < 1 ha (proxy TCI_10)", "2021-2025 (S3)": "93,2 %+", "2019-2025 (Elargi)": "93,21 % (206 / 221)", "Cible / Garde-fou": ">= 95 % (contre-audit NASA FIRMS / EFFIS)"},
        {"Code": "P01", "Indicateur": "Fiches territoriales controlees (%)", "2021-2025 (S3)": "Non mesure (null)", "2019-2025 (Elargi)": "Registre a instituer", "Cible / Garde-fou": "Objectif O1 Rang 1 (S4 Linda)"},
        {"Code": "P02", "Indicateur": "Communes avec 2 metriques (%)", "2021-2025 (S3)": "100,0 % (46 / 46)", "2019-2025 (Elargi)": "100,0 % (64 / 64)", "Cible / Garde-fou": "Ne prouve pas la validation metier"},
        {"Code": "P03", "Indicateur": "Jours-feu avec meteo comparable (%)", "2021-2025 (S3)": "53,57 % (30 / 56)", "2019-2025 (Elargi)": "26 jours hors campagne", "Cible / Garde-fou": "Etendre la veille a mars–octobre"},
        {"Code": "P04", "Indicateur": "Temps median preparation fiche (min)", "2021-2025 (S3)": "Non mesure (null)", "2019-2025 (Elargi)": "O4 reporte avant pilote", "Cible / Garde-fou": "Mesurer avant/apres a qualite egale (G01)"},
    ])
    st.dataframe(kpi_table, hide_index=True, use_container_width=True)

    c_left, c_right = st.columns(2, gap="medium")
    with c_left:
        if "k01_par_annee" in s3_data:
            df_s3 = pd.DataFrame(s3_data["k01_par_annee"])
            fig_s3 = px.bar(df_s3, x="annee", y="k01_feux", text="k01_feux",
                            title="Serie principale S3 (2021–2025 : 147 feux)",
                            labels={"annee": "Annee", "k01_feux": "Incendies"})
            fig_s3.update_traces(marker_color=BLUE)
            chart(fig_s3, "kpi-s3-bar", height=320)
    with c_right:
        st.markdown("""
        <div class="panel">
          <h4>Articulation des deux ROI (Academique O1 vs Operationnel SDIS 77)</h4>
          <div class="note-row"><strong>ROI outil interne (O1 · S4 Linda)</strong><br>Fiabilisation des 46 fiches territoriales : cout simule 2 100 EUR / 3 ans (ROI central hypothetique +72,5 %, P01/H01 a mesurer).</div>
          <div class="note-row emerald"><strong>ROI operationnel CASDIS (Option C · 12h–20h)</strong><br>Budget 150–250 kEUR/saison vs 0,80–1,07 MEUR (Option B) et plusieurs millions EUR pour un megafeu (ROI x10 a x20).</div>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 6. BUDGET CASDIS & SOLUTIONS CONCRETES 77
# ---------------------------------------------------------------------------
elif page == "Budget CASDIS & Solutions":
    st.subheader("Arbitrage Budgetaire CASDIS (Option A / B / C) & Solutions Concretes 77")
    s1, s2 = st.columns([1, 1.4], gap="medium")
    with s1:
        st.markdown('<div class="panel"><h4>Parametres de simulation (Ete sec)</h4>', unsafe_allow_html=True)
        jours_jo = st.slider("Jours Jaune + Orange (2026 = 89 j)", 10, 120, 89)
        jours_o = st.slider("Dont jours Orange", 0, jours_jo, min(27, jours_jo))
        cout_h = st.slider("Cout complet GIFF (EUR/heure · Arrete SPV 2026)", 180, 260, 220)
        st.markdown("</div>", unsafe_allow_html=True)

    gh_a, gh_b = jours_o * 48, jours_jo * 48
    gh_c = int(round((jours_jo - jours_o) * 0.65 * 8 + jours_o * 16 + 150))
    ca, cb, cc = gh_a * cout_h / 1000.0, gh_b * cout_h / 1000.0, (gh_c * cout_h + 20000) / 1000.0

    with s2:
        sim = pd.DataFrame([
            {"Option": "Option A · Orange 24h", "Cout (kEUR)": round(ca, 1)},
            {"Option": "Option B · Jaune 24h", "Cout (kEUR)": round(cb, 1)},
            {"Option": "Option C · 12h–20h + IDOT-77", "Cout (kEUR)": round(cc, 1)},
        ])
        fig_r = px.bar(sim, x="Option", y="Cout (kEUR)", color="Option", text="Cout (kEUR)",
                       color_discrete_map={"Option A · Orange 24h": "#64748B", "Option B · Jaune 24h": RED, "Option C · 12h–20h + IDOT-77": EMERALD},
                       title=f"Budget saisonnier estime — Economie Option C vs B : {cb - cc:.0f} kEUR")
        fig_r.update_layout(showlegend=False)
        chart(fig_r, "roi-bar", height=320)

    sols = pd.DataFrame([
        {"Rang": 1, "Volet": "Intervention", "Zone 77": "Tout le 77", "Solution": "Veille graduee 12h–20h (mars–octobre) + points d'eau RemoCra & pistes DFCI", "Score": 92},
        {"Rang": 2, "Volet": "Detection", "Zone 77": "Fontainebleau + Crecy + Villefermoy", "Solution": "Extension Pyronear (6–10 cameras IA open-source) + 600 capteurs gaz Silvanet + drones thermiques ONF/SDIS", "Score": 90},
        {"Rang": 3, "Volet": "Prevention", "Zone 77": "Sud-77 (18 communes)", "Solution": "Indice local dès mars + Debroussaillement obligatoire OLD (50 m, Loi 2023 / arrete avril 2026)", "Score": 90},
        {"Rang": 4, "Volet": "Prevention + Renfort", "Zone 77": "Plaines de la Brie (Est/Nord)", "Solution": "Pacte agricole Moissons Sures : SMS 16h–20h, bandes dechaumees, cuves a eau (50 EUR/h)", "Score": 88},
        {"Rang": 5, "Volet": "Qualite & Ethique", "Zone 77": "Departemental", "Solution": "Contre-audit satellite NASA FIRMS / EFFIS + donnees CODIS anonymisees + zero liste noire", "Score": 79},
    ])
    st.dataframe(sols, hide_index=True, use_container_width=True)

# ---------------------------------------------------------------------------
# 7. TRACABILITE DES SOURCES
# ---------------------------------------------------------------------------
elif page == "Tracabilite des sources":
    st.subheader("Architecture des donnees : Socle initial vs Enrichissements externes")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown("""
        <div class="panel">
          <h4>1 · Socle initial (Donnees ouvertes de base)</h4>
          <ul>
            <li><strong>BDIFF 77 (2019–2025)</strong> : 221 incendies, 52,91 ha parcourus (45,72 ha foret), 64 communes, horodatages d'alerte complets.</li>
            <li><strong>IGN BD Foret V2 + Contours 50 m</strong> : 507 communes, 151 045,65 ha boises (denominateur K03).</li>
            <li><strong>Meteo des Forets (2024–2026)</strong> : 371 jours departementaux (0 j Jaune+ en 2024 → 22 en 2025 → 89 en 2026).</li>
          </ul>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="panel">
          <h4>2 · Enrichissements externes (Etude ouverte)</h4>
          <ul>
            <li><strong>INSEE Populations 2023</strong> : 64/64 communes incendiees enrichies.</li>
            <li><strong>Arrete du 13 avril 2026</strong> : 18 communes classees OLD (77/91).</li>
            <li><strong>IGN BD TOPO 2026 (WUI)</strong> : 161 321 batiments (81 428 residentiels) analyses a 50, 100 et 200 m sur les 64 communes.</li>
            <li><strong>Juillet 2026 + Pyronear + Silvanet + RemoCra</strong> : 1 960 ha a Trois-Pignons, -20 min (avril 2026), 600 capteurs gaz, baremes SPV/agriculteurs reels.</li>
          </ul>
        </div>
        """, unsafe_allow_html=True)

    lineage = pd.DataFrame([
        {"Source": "BDIFF 77 (2019–2025)", "Type": "Socle de base", "Couverture": "221 feux / 64 communes", "Usage decisionnel": "K01, K02, K03, K09 (93,21 %), profil 12h–20h & avril"},
        {"Source": "IGN BD Foret V2 (D077)", "Type": "Socle de base", "Couverture": "507 communes / 151 046 ha", "Usage decisionnel": "Denominateur K03 et filtrage formations arborees"},
        {"Source": "Meteo des Forets (2024–2026)", "Type": "Socle de base", "Couverture": "371 jours (Dep. 77)", "Usage decisionnel": "K06 (20 % saison), K07 (89 j en 2026)"},
        {"Source": "INSEE Populations 2023", "Type": "Enrichissement", "Couverture": "64/64 communes", "Usage decisionnel": "Contextualisation demographique"},
        {"Source": "Arrete du 13 avril 2026", "Type": "Enrichissement", "Couverture": "18 communes (77/91)", "Usage decisionnel": "Obligations Legales de Debroussaillement (OLD)"},
        {"Source": "IGN BD TOPO 2026 (WUI)", "Type": "Enrichissement", "Couverture": "64 communes / 161 321 bat.", "Usage decisionnel": "Exposition residentielle 50/100/200 m"},
        {"Source": "Juillet 2026 + Pyronear + SPV", "Type": "Enrichissement", "Couverture": "Evenement + baremes 2026", "Usage decisionnel": "ROI CASDIS (x10–x20), Option C (150–250 kEUR)"},
    ])
    st.dataframe(lineage, hide_index=True, use_container_width=True)
