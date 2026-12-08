"""SDIS 77 — Observatoire exploratoire des incendies (V2).

Lancer à la racine du dépôt :
  .\\.venv\\Scripts\\python.exe -m streamlit run scripts\\app_sdis77.py

Les mesures historiques sont TOUJOURS recalculées depuis fact_incendies.csv.
Les indicateurs immobiliers et INSEE sont statiques (millésimes 2026/2023).
Aucune prévision de risque ni classement national n'est calculé.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
import unicodedata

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
    "territoires": DOCS / "interface-habitat-foret-46-communes.csv",
    "meteo": GOLD / "fact_meteo_danger.csv",
    "seuils": GOLD / "kpi_seuils.csv",
}
BG = "#F4F7F5"
GREEN = "#153B32"
RED = "#A82030"
PALETTE = ["#FBEDED", "#F7C8C7", "#EF9294", "#D8515C", "#A82030", "#690E21"]
MONTHS = {1:"Janvier",2:"Février",3:"Mars",4:"Avril",5:"Mai",6:"Juin",7:"Juillet",8:"Août",9:"Septembre",10:"Octobre",11:"Novembre",12:"Décembre"}
SEASONS = {12:"Hiver",1:"Hiver",2:"Hiver",3:"Printemps",4:"Printemps",5:"Printemps",6:"Été",7:"Été",8:"Été",9:"Automne",10:"Automne",11:"Automne"}
SEASON_ORDER = ["Hiver", "Printemps", "Été", "Automne"]

st.set_page_config(page_title="SDIS 77 | Observatoire des incendies", page_icon="🌲", layout="wide", initial_sidebar_state="expanded")
st.markdown("""<style>
.stApp {background:#F4F7F5;color:#142C27;}
section[data-testid="stSidebar"] {background:#EAF1ED;border-right:1px solid #D6E4DC;}
h1,h2,h3 {color:#153B32!important;letter-spacing:-.02em;}
[data-testid="stMetric"] {background:white;border:1px solid #DDE8E1;border-radius:15px;padding:17px 19px;box-shadow:0 3px 14px #153B3209;}
[data-testid="stMetricLabel"] {color:#55756C;}
[data-testid="stMetricValue"] {color:#153B32;}
.stTabs [data-baseweb="tab-list"] {gap:9px;}
.stTabs [data-baseweb="tab"] {background:white;border-radius:12px 12px 0 0;padding:13px 18px;}
.stTabs [aria-selected="true"] {color:#A82030!important;}
.block-container {padding-top:2rem;max-width:1450px;}
.hero {background:linear-gradient(112deg,#12362C 0%,#28574A 100%);color:white;padding:25px 32px;border-radius:18px;margin-bottom:18px;}
.hero h1 {color:white!important;font-size:2.05rem;margin:0 0 5px 0;}
.hero p {color:#D2E7DD;margin:0;font-size:.95rem;}
.section-note {color:#647D74;font-size:.87rem;}
</style>""", unsafe_allow_html=True)


def fail(message: str):
    st.error(message)
    st.stop()


@st.cache_data(show_spinner=False)
def load_csv(path: Path):
    return pd.read_csv(path, encoding="utf-8-sig", dtype={"code_insee": "string"})


@st.cache_data(show_spinner=False)
def map_geojson(path: str):
    import geopandas as gpd
    gdf = gpd.read_file(path)
    key = "code_insee" if "code_insee" in gdf else "code"
    gdf["code_insee"] = gdf[key].astype("string").str.zfill(5)
    gdf = gdf[gdf["code_insee"].str.startswith("77", na=False)].to_crs(4326)
    # Full detail is not necessary for an interactive dashboard.
    gdf["geometry"] = gdf.geometry.simplify(0.0007, preserve_topology=True)
    return json.loads(gdf[["code_insee", "geometry"]].to_json())


@st.cache_data(show_spinner=False)
def first_alert_hours(source_path: str):
    """Optional hours from original BDIFF CSV; never infer hours from date-only Gold."""
    src = Path(source_path)
    if not src.is_file():
        return None
    try:
        frame = pd.read_csv(src, sep=";", skiprows=3, dtype=str, encoding="utf-8-sig")
    except UnicodeDecodeError:
        frame = pd.read_csv(src, sep=";", skiprows=3, dtype=str, encoding="cp1252")
    def canonical(value):
        s = unicodedata.normalize("NFKD", str(value).strip())
        return "".join(c for c in s if not unicodedata.combining(c)).lower()
    frame.columns = [canonical(c) for c in frame.columns]
    needed = {"departement","annee","numero","date de premiere alerte"}
    if not needed.issubset(frame):
        return None
    frame = frame.loc[frame["departement"].astype(str).str.strip().eq("77")].copy()
    frame["id_incendie"] = "77-" + frame["annee"].str.strip() + "-" + frame["numero"].str.strip()
    frame["date_heure_alerte"] = pd.to_datetime(frame["date de premiere alerte"], errors="coerce")
    frame = frame.dropna(subset=["date_heure_alerte"])
    return frame[["id_incendie","date_heure_alerte"]].drop_duplicates("id_incendie")


def graph(fig, key, height=350):
    fig.update_layout(
        height=height, margin=dict(l=12, r=12, t=52, b=14),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Arial", size=12, color="#23483D"),
        title_font=dict(size=17, color=GREEN),
        hoverlabel=dict(bgcolor="white", font_color=GREEN),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E5ECE8")
    st.plotly_chart(fig, use_container_width=True, key=key, config={"displaylogo": False})


def numcol(df, columns):
    for c in columns:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


for required_path in [SOURCES["incendies"], SOURCES["foret"], SOURCES["territoires"]]:
    if not required_path.exists():
        fail(f"Fichier nécessaire introuvable : `{required_path.relative_to(ROOT)}`. Il faut conserver les tables Gold locales et le tableau territorial publié.")

fires = load_csv(SOURCES["incendies"]).copy()
forests = load_csv(SOURCES["foret"]).copy()
territories = load_csv(SOURCES["territoires"]).copy()
meteo = load_csv(SOURCES["meteo"]).copy() if SOURCES["meteo"].exists() else None
seuils = load_csv(SOURCES["seuils"]).copy() if SOURCES["seuils"].exists() else None

req_fire = {"id_incendie","code_insee","date_alerte","surface_brulee_ha","surface_foret_ha"}
req_terr = {"code_insee","nom_officiel","population_municipale_2023","massif_classe_2026","nb_residentiels"}
req_forest = {"code_insee","surface_boisee_ha"}
for what, frame, required in [("fact_incendies",fires,req_fire),("tableau territorial",territories,req_terr),("référentiel forestier",forests,req_forest)]:
    if not required.issubset(frame.columns):
        fail(f"Colonnes manquantes ({what}) : {', '.join(sorted(required-set(frame.columns)))}")

fires["code_insee"] = fires["code_insee"].astype("string").str.zfill(5)
fires["date_alerte"] = pd.to_datetime(fires["date_alerte"], errors="coerce")
if fires["date_alerte"].isna().any():
    fail("Dates invalides dans la table fact_incendies : corriger le pipeline avant affichage.")
if fires["id_incendie"].isna().any() or fires["id_incendie"].duplicated().any():
    fail("Identifiants incendie manquants ou dupliqués dans fact_incendies.")
fires = numcol(fires,["surface_brulee_ha","surface_foret_ha"])
fires["annee"] = fires["date_alerte"].dt.year.astype(int)
fires["mois"] = fires["date_alerte"].dt.month.astype(int)
fires["saison"] = fires["mois"].map(SEASONS)
fires["jour"] = fires["date_alerte"].dt.date

territories["code_insee"] = territories["code_insee"].astype("string").str.zfill(5)
territories = territories.drop_duplicates("code_insee").copy()
territories["nom_officiel"] = territories["nom_officiel"].astype(str)
territories["massif_classe_2026"] = territories["massif_classe_2026"].astype(str).str.lower().eq("true")
territories = numcol(territories,["population_municipale_2023","nb_residentiels","nb_batiments"] + [f"nb_residentiels_proches_{d}m" for d in [50,100,200]] + [f"part_residentiels_{d}m_pct" for d in [50,100,200]])
forests["code_insee"] = forests["code_insee"].astype("string").str.zfill(5)
forests = numcol(forests,["surface_boisee_ha"])
territories = territories.merge(forests[["code_insee","surface_boisee_ha"]].drop_duplicates("code_insee"), on="code_insee", how="left", suffixes=("_territorial",""), validate="one_to_one")
if "surface_boisee_ha" not in territories:
    territories["surface_boisee_ha"] = territories.get("surface_boisee_ha_territorial")
name_lookup = dict(zip(territories["code_insee"],territories["nom_officiel"]))

# IMPORTANT: The territorial CSV might be based on another BDIFF vintage.
# Historical measures (including K03) are ALWAYS recalculated from local Gold.
old_count_diffs = 0
if "nb_incendies" in territories:
    local = fires.groupby("code_insee")["id_incendie"].nunique()
    old = pd.to_numeric(territories.set_index("code_insee")["nb_incendies"], errors="coerce")
    common = local.index.intersection(old.index)
    old_count_diffs = int(local.loc[common].ne(old.loc[common]).sum())

min_date = fires["date_alerte"].min().date()
max_date = fires["date_alerte"].max().date()
years = sorted(fires["annee"].unique().tolist())

st.markdown('''<div class="hero"><h1>🌲 SDIS 77 · Observatoire des incendies</h1><p>Explorer l'historique, les territoires et la proximité habitat-forêt · Seine-et-Marne</p></div>''', unsafe_allow_html=True)
st.caption("BDIFF 2021–2025 · IGN BD Forêt V2 · BD TOPO 2026 · Population municipale INSEE 2023 · Prototype descriptif")

def reset_filters():
    st.session_state["filter_communes"] = []
    st.session_state["filter_years"] = years[:]
    st.session_state["filter_months"] = []
    st.session_state["filter_seasons"] = []
    st.session_state["filter_dates"] = (min_date, max_date)
    st.session_state["filter_distance"] = 100
    st.session_state["filter_granularity"] = "Mois"


with st.sidebar:
    st.markdown("## 🎛️ Filtres globaux")
    st.caption("Les filtres temporels concernent les incendies, pas les bâtiments de 2026 ni la population de 2023.")
    choices = sorted(territories["nom_officiel"].unique().tolist())
    selected_communes = st.multiselect("Communes (plusieurs possibles)", choices, default=[], placeholder="Toutes les communes", key="filter_communes")
    selected_years = st.multiselect("Années", years, default=years, key="filter_years")
    selected_months = st.multiselect("Mois", list(MONTHS), default=[], format_func=lambda x: MONTHS[x], placeholder="Tous les mois", key="filter_months")
    selected_seasons = st.multiselect("Saisons", SEASON_ORDER, default=[], placeholder="Toutes les saisons", key="filter_seasons")
    date_range = st.date_input("Plage de dates", value=(min_date,max_date), min_value=min_date, max_value=max_date, format="DD/MM/YYYY", key="filter_dates")
    distance = st.select_slider("Distance des bâtiments à la forêt", options=[50,100,200], value=100, format_func=lambda x:f"{x} m", key="filter_distance")
    granularity = st.radio("Granularité temporelle", ["Jour","Semaine","Mois"], index=2, horizontal=True, key="filter_granularity")
    st.button("Réinitialiser les filtres", use_container_width=True, on_click=reset_filters)
    st.divider()
    st.caption("Codes et données Gold : source des nombres d'incendies, des surfaces et du K03 filtré.")

codes = set(territories["code_insee"] if not selected_communes else territories.loc[territories["nom_officiel"].isin(selected_communes),"code_insee"])
view_territories = territories.loc[territories["code_insee"].isin(codes)].copy()
if isinstance(date_range,(tuple,list)) and len(date_range)==2:
    start,end = date_range
elif isinstance(date_range,(tuple,list)) and len(date_range)==1:
    start,end = date_range[0],max_date
else:
    start,end = min_date,max_date
if start>end:
    fail("La date de début doit précéder la date de fin.")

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

# Dynamic historical indicators. The enriched territory CSV already contains
# historical columns from an older BDIFF snapshot. Remove those columns before
# merging fresh, filtered Gold measures to avoid pandas _x/_y suffixes.
# Static geographic, INSEE and regulatory fields remain untouched.
for historical_col in ["nb_feux", "surface_totale_ha", "surface_foret_ha", "annees_actives"]:
    if historical_col in view_territories.columns:
        view_territories = view_territories.drop(columns=historical_col)

by_commune = filtered.groupby("code_insee",as_index=False).agg(
    nb_feux=("id_incendie","nunique"),
    surface_totale_ha=("surface_brulee_ha","sum"),
    surface_foret_ha=("surface_foret_ha","sum"),
    annees_actives=("annee","nunique")
)
view_territories = view_territories.merge(by_commune,on="code_insee",how="left",validate="one_to_one")
for col in ["nb_feux","surface_totale_ha","surface_foret_ha","annees_actives"]:
    view_territories[col] = view_territories[col].fillna(0)
view_territories["k03_filtre"] = np.where(
    view_territories["surface_boisee_ha"].gt(0),
    1000*view_territories["surface_foret_ha"] / view_territories["surface_boisee_ha"],
    np.nan
)
view_territories["pct_residentiel"] = view_territories.get(f"part_residentiels_{distance}m_pct", pd.Series(np.nan,index=view_territories.index))
view_territories["nb_residentiel_proche"] = view_territories.get(f"nb_residentiels_proches_{distance}m",pd.Series(np.nan,index=view_territories.index))

st.info("Lecture descriptive seulement : ni prévision d'incendie, ni décision automatique d'engagement des secours.")
if old_count_diffs:
    st.warning(f"Qualité des données : {old_count_diffs} commune(s) ont des effectifs historiques différents entre le CSV territorial et les Gold locaux. Les mesures historiques affichées ici sont recalculées exclusivement depuis les Gold. Les valeurs statiques de bâtiments, de population et de statut réglementaire restent disponibles.")
if not filtered.shape[0]:
    st.warning("Aucun incendie enregistré avec ces filtres. Les données de population et de bâtiments restent consultables.")

k1,k2,k3,k4,k5 = st.columns(5)
k1.metric("Incendies filtrés", f"{filtered['id_incendie'].nunique():,}".replace(","," "))
k2.metric("Communes avec feux", f"{filtered['code_insee'].nunique()}")
k3.metric("Surface forestière", f"{filtered['surface_foret_ha'].sum():,.2f} ha".replace(","," "))
k4.metric("Surface totale parcourue", f"{filtered['surface_brulee_ha'].sum():,.2f} ha".replace(","," "))
k5.metric(f"Résidentiels ≤ {distance} m", f"{int(view_territories['nb_residentiel_proche'].fillna(0).sum()):,}".replace(","," "))

tabs = st.tabs(["🗺️ Carte & territoires", "📈 Évolution des feux", "🏘️ Habitat & enjeux", "🌤️ Saisons & météo", "🛡️ Prévention & intervention", "📚 Sources & qualité"])

with tabs[0]:
    st.subheader("Carte des incendies · Seine-et-Marne")
    st.caption("Rouge plus intense = valeur historique plus élevée. Les communes sans feu pour les filtres choisis restent affichées à zéro.")
    options = {
        "Nombre d'incendies":"nb_feux",
        "Surface forestière touchée (ha)":"surface_foret_ha",
        "K03 filtré (ha / 1 000 ha boisés)":"k03_filtre",
        f"Part de bâtiments résidentiels proches à {distance} m (%)":"pct_residentiel",
    }
    metric_title = st.selectbox("Indicateur cartographié",list(options))
    metric = options[metric_title]
    col_map,col_rank = st.columns([1.7,1],gap="large")
    with col_map:
        paths = list(RAW.rglob("communes-50m.geojson"))
        if paths:
            try:
                geojson = map_geojson(str(paths[0]))
                mapdata = view_territories.copy()
                fig = px.choropleth_map(
                    mapdata, geojson=geojson, locations="code_insee",featureidkey="properties.code_insee",
                    color=metric, hover_name="nom_officiel",
                    hover_data={"code_insee":True,"nb_feux":True,"surface_foret_ha":":.3f","k03_filtre":":.3f"},
                    color_continuous_scale=PALETTE,
                    map_style="carto-positron",center={"lat":48.56,"lon":2.79},zoom=8.0,opacity=.84,
                    labels={metric:metric_title},
                )
                fig.update_layout(coloraxis_colorbar=dict(title="Intensité",len=.7,thickness=13),height=570)
                graph(fig,"choropleth",height=570)
                st.caption("Contours généralisés uniquement pour l'affichage. Calculs des distances réalisés avec les limites BD TOPO précises.")
            except Exception as exc:
                st.warning(f"Carte indisponible : {exc}")
        else:
            st.warning("Le GeoJSON des communes est introuvable. Les classements restent utilisables.")
    with col_rank:
        ranked = view_territories.sort_values(metric,ascending=False).head(12).sort_values(metric)
        fig = px.bar(ranked,x=metric,y="nom_officiel",orientation="h",title="Communes en tête",color=metric,color_continuous_scale=PALETTE,labels={"nom_officiel":"Commune",metric:metric_title})
        fig.update_layout(coloraxis_showscale=False)
        graph(fig,"topmap",height=570)
    st.markdown("#### Comparer les territoires")
    columns = ["nom_officiel","nb_feux","surface_foret_ha","k03_filtre","annees_actives","massif_classe_2026","population_municipale_2023","pct_residentiel"]
    st.dataframe(view_territories[columns].sort_values("nb_feux",ascending=False).rename(columns={"nom_officiel":"Commune","nb_feux":"Incendies","surface_foret_ha":"Surface forêt (ha)","k03_filtre":"K03 filtré","annees_actives":"Années avec feu","massif_classe_2026":"Arrêté 2026","population_municipale_2023":"Population 2023","pct_residentiel":f"Résidentiels ≤ {distance} m (%)"}),hide_index=True,use_container_width=True)

with tabs[1]:
    st.subheader("Quand les incendies sont-ils signalés ?")
    view = filtered.copy()
    if granularity=="Jour":
        view["periode"] = view["date_alerte"].dt.floor("D")
        freq="D"
    elif granularity=="Semaine":
        view["periode"] = view["date_alerte"].dt.to_period("W-SUN").dt.start_time
        freq="W-MON"
    else:
        view["periode"] = view["date_alerte"].dt.to_period("M").dt.start_time
        freq="MS"
    chart_data = view.groupby("periode",as_index=False).agg(incendies=("id_incendie","nunique"),surface_foret_ha=("surface_foret_ha","sum"))
    # Explicitly add zero periods to avoid misleading gaps.
    lower,upper = pd.Timestamp(start),pd.Timestamp(end)
    if freq=="MS":
        idx = pd.date_range(lower.to_period("M").start_time,upper.to_period("M").start_time,freq="MS")
    elif freq=="W-MON":
        idx = pd.date_range(lower-pd.Timedelta(days=lower.weekday()),upper,freq="W-MON")
    else:
        idx = pd.date_range(lower,upper,freq="D")
    chart_data = pd.DataFrame({"periode":idx}).merge(chart_data,on="periode",how="left").fillna({"incendies":0,"surface_foret_ha":0})
    c1,c2=st.columns([1.4,1])
    with c1:
        fig=px.area(chart_data,x="periode",y="incendies",title=f"Évolution par {granularity.lower()}",labels={"periode":"Date","incendies":"Nombre de feux"})
        fig.update_traces(line_color=RED,fillcolor="rgba(168,32,48,.15)")
        graph(fig,"time-fire",height=380)
    with c2:
        fig=px.line(chart_data,x="periode",y="surface_foret_ha",markers=True,title="Surface forestière touchée",labels={"periode":"Date","surface_foret_ha":"Hectares"})
        fig.update_traces(line_color=GREEN,marker_color=GREEN)
        graph(fig,"time-surface",height=380)
    c3,c4 = st.columns(2)
    with c3:
        annual = view.groupby("annee",as_index=False)["id_incendie"].nunique().rename(columns={"id_incendie":"incendies"})
        fig=px.line(annual,x="annee",y="incendies",markers=True,title="Évolution annuelle",labels={"annee":"Année","incendies":"Nombre d'incendies"})
        fig.update_traces(line_color=RED,marker_size=10)
        fig.update_xaxes(dtick=1)
        graph(fig,"annual",height=325)
    with c4:
        months = pd.DataFrame({"mois":range(1,13)})
        monthly = view.groupby("mois",as_index=False)["id_incendie"].nunique().rename(columns={"id_incendie":"incendies"})
        months = months.merge(monthly,on="mois",how="left").fillna(0)
        months["nom"] = months["mois"].map(MONTHS)
        fig=px.bar(months,x="nom",y="incendies",title="Répartition par mois",labels={"nom":"Mois","incendies":"Incendies"},color="incendies",color_continuous_scale=PALETTE)
        fig.update_layout(coloraxis_showscale=False)
        fig.update_xaxes(tickangle=-35)
        graph(fig,"months",height=325)
    with st.expander("Heure de première alerte (si disponible)",expanded=False):
        candidates=list(RAW.rglob("Incendies.csv"))
        source = candidates[0] if candidates else RAW / "bdiff/Incendies.csv"
        # Prefer preserved timestamp in Gold; fall back to raw BDIFF.
        if "date_heure_alerte" in fires.columns:
            hours = fires[["id_incendie", "date_heure_alerte"]].copy()
            hours["date_heure_alerte"] = pd.to_datetime(hours["date_heure_alerte"], errors="coerce")
        else:
            hours = first_alert_hours(str(source))
        if hours is None:
            st.info("L'heure n'est pas conservée dans la table Gold. Place le CSV BDIFF brut `Incendies.csv` dans le dossier du pipeline pour retrouver les heures d'alerte.")
        else:
            fh = view[["id_incendie"]].merge(hours,on="id_incendie",how="left",validate="one_to_one")
            available=fh["date_heure_alerte"].notna().sum()
            st.caption(f"Horodatages disponibles : {available} / {len(fh)} événements filtrés. Il s'agit de la première alerte, pas de l'heure réelle de départ du feu.")
            if available:
                fh["heure"] = fh["date_heure_alerte"].dt.hour
                hourly = pd.DataFrame({"heure":range(24)}).merge(fh.groupby("heure").size().reset_index(name="feux"),on="heure",how="left").fillna(0)
                fig=px.bar(hourly,x="heure",y="feux",title="Heures de première alerte",color="feux",color_continuous_scale=PALETTE)
                fig.update_layout(coloraxis_showscale=False)
                fig.update_xaxes(dtick=2)
                graph(fig,"hour",height=310)

with tabs[2]:
    st.subheader("Enjeux territoriaux · habitat et population")
    st.caption(f"La distance choisie est **{distance} mètres**. Population communale 2023 et bâtiments 2026 : chiffres fixes, non filtrés par date.")
    col1,col2,col3=st.columns(3)
    n_res=int(view_territories["nb_residentiels"].fillna(0).sum())
    n_near=int(view_territories["nb_residentiel_proche"].fillna(0).sum())
    col1.metric("Bâtiments résidentiels",f"{n_res:,}".replace(","," "))
    col2.metric(f"Résidentiels ≤ {distance} m",f"{n_near:,}".replace(","," "))
    col3.metric("Part des résidentiels proches",f"{100*n_near/n_res:.1f} %" if n_res else "ND")
    a,b=st.columns(2)
    with a:
        top = view_territories.nlargest(15,"pct_residentiel").sort_values("pct_residentiel")
        fig=px.bar(top,x="pct_residentiel",y="nom_officiel",orientation="h",title=f"Proximité résidentielle à {distance} m",labels={"pct_residentiel":"Part (%)","nom_officiel":"Commune"},color="pct_residentiel",color_continuous_scale=PALETTE)
        fig.update_layout(coloraxis_showscale=False)
        graph(fig,"habitat-bar",height=460)
    with b:
        fig=px.scatter(view_territories,x="nb_feux",y="pct_residentiel",size="nb_residentiels",color="massif_classe_2026",hover_name="nom_officiel",size_max=33,title="Incendies vs proximité résidentielle",labels={"nb_feux":"Incendies (filtrés)","pct_residentiel":f"Résidentiels ≤ {distance} m (%)","massif_classe_2026":"Arrêté 2026"},color_discrete_map={True:RED,False:GREEN})
        graph(fig,"scatter-habitat",height=460)
    st.dataframe(view_territories[["nom_officiel","population_municipale_2023","nb_residentiels","nb_residentiel_proche","pct_residentiel","nb_feux","massif_classe_2026"]].sort_values("pct_residentiel",ascending=False),use_container_width=True,hide_index=True)
    st.caption("Un bâtiment résidentiel identifié n'est pas nécessairement un logement occupé. La proximité de la forêt n'est pas une probabilité d'incendie.")

with tabs[3]:
    st.subheader("Saisons des incendies et couverture météo")
    counts = filtered.groupby("saison")["id_incendie"].nunique().reindex(SEASON_ORDER,fill_value=0).reset_index(name="incendies")
    a,b=st.columns([1,1.3])
    with a:
        fig=px.pie(counts,values="incendies",names="saison",hole=.65,title="Répartition par saison",color="saison",color_discrete_map={"Hiver":"#8097A8","Printemps":"#4F8470","Été":RED,"Automne":"#CF8B50"})
        graph(fig,"seasons",height=360)
    with b:
        matrix=filtered.groupby(["annee","saison"])["id_incendie"].nunique().reset_index(name="incendies")
        if matrix.empty:
            st.info("Aucun incendie sur la période choisie.")
        else:
            matrix["saison"] = pd.Categorical(matrix["saison"],categories=SEASON_ORDER,ordered=True)
            pivot=matrix.pivot(index="annee",columns="saison",values="incendies").reindex(columns=SEASON_ORDER).fillna(0)
            fig=px.imshow(pivot,labels=dict(x="Saison",y="Année",color="Feux"),text_auto=True,color_continuous_scale=PALETTE,aspect="auto",title="Incendies par année et saison")
            graph(fig,"season-heatmap",height=360)
    st.caption("Saisons météorologiques : hiver (déc.–févr.), printemps (mars–mai), été (juin–août), automne (sept.–nov.). Les effectifs ne sont pas normalisés par le nombre de jours observables.")
    if meteo is not None:
        meteo["date_validite"] = pd.to_datetime(meteo["date_validite"],errors="coerce")
        observation=meteo.dropna(subset=["date_validite"]).copy()
        observation=observation[observation["date_validite"].dt.date.between(start,end)]
        if selected_years:
            observation=observation[observation["date_validite"].dt.year.isin(selected_years)]
        else:
            observation=observation.iloc[:0]
        observation["mois"] = observation["date_validite"].dt.month
        observation["saison"] = observation["mois"].map(SEASONS)
        if selected_months:
            observation=observation[observation["mois"].isin(selected_months)]
        if selected_seasons:
            observation=observation[observation["saison"].isin(selected_seasons)]
        st.markdown("#### Danger météorologique — jours couverts uniquement")
        st.caption("L'indicateur météo est départemental : filtrer une commune n'en change pas la valeur. Les jours sans météo sont exclus des comparaisons.")
        obs_days=observation["date_validite"].dt.normalize().drop_duplicates()
        fire_days=filtered["date_alerte"].dt.normalize().drop_duplicates()
        matched=int(fire_days.isin(obs_days).sum())
        c1,c2,c3=st.columns(3)
        c1.metric("Jours météo disponibles",len(obs_days))
        c2.metric("Jours avec feu (filtres)",len(fire_days))
        c3.metric("Jours avec feu couverts",matched)
        if not observation.empty:
            table=observation.groupby(["saison","niveau_danger"],dropna=False).size().reset_index(name="jours")
            fig=px.bar(table,x="saison",y="jours",color="niveau_danger",barmode="stack",title="Jours météo par saison et niveau",category_orders={"saison":SEASON_ORDER},labels={"jours":"Jours","niveau_danger":"Niveau de danger"})
            graph(fig,"meteo-days",height=330)
    else:
        st.info("La table météo Gold n'est pas disponible localement.")
    if seuils is not None:
        with st.expander("K06 et K07 — résultats de référence non recalculés",expanded=False):
            st.dataframe(seuils,hide_index=True,use_container_width=True)
            st.caption("Les KPI K06/K07 ont été produits sur la couverture météo originale ; ils ne changent pas avec les filtres de commune ou de dates de cette vue.")

with tabs[4]:
    st.subheader("Prévention, première alerte et intervention")
    st.caption("Trois moments distincts : danger météorologique prévisionnel, première alerte d'un feu, puis intervention des secours. Les données actuelles ne mesurent que les deux premiers.")

    st.markdown("#### 1 · Prévenir avant les départs de feu")
    st.markdown("""**Proposition de démarche à faire valider par le SDIS 77 :** croiser la récurrence des feux, les secteurs arborés, les bâtiments proches et le danger météorologique, puis documenter les mesures de prévention envisageables (information, surveillance, accès aux massifs). **Ce dashboard n'envoie aucune alerte et ne décide d'aucune mobilisation.**""")
    if meteo is None or meteo.empty:
        st.info("Pas de Gold météo. Les scénarios de seuil ne peuvent pas être comparés.")
    else:
        obs = meteo.copy()
        obs["date_validite"] = pd.to_datetime(obs["date_validite"],errors="coerce").dt.normalize()
        obs["niveau_danger"] = pd.to_numeric(obs["niveau_danger"],errors="coerce")
        obs = obs.dropna(subset=["date_validite","niveau_danger"])
        obs = obs.loc[obs["date_validite"].dt.date.between(start,end)]
        obs = obs.loc[obs["date_validite"].dt.year.isin(selected_years)]
        if selected_months:
            obs = obs.loc[obs["date_validite"].dt.month.isin(selected_months)]
        if selected_seasons:
            obs = obs.loc[obs["date_validite"].dt.month.map(SEASONS).isin(selected_seasons)]
        obs = obs.drop_duplicates("date_validite")
        dates_feu = set(filtered["date_alerte"].dt.normalize())
        obs["jour_avec_feu"] = obs["date_validite"].isin(dates_feu)
        scenarios=[]
        for seuil,libelle in [(2,"Jaune ou plus"),(3,"Orange ou plus")]:
            signal=obs["niveau_danger"].ge(seuil)
            feu=obs["jour_avec_feu"]
            vp=int((signal & feu).sum())
            fp=int((signal & ~feu).sum())
            fn=int((~signal & feu).sum())
            vn=int((~signal & ~feu).sum())
            scenarios.append({
                "Seuil examiné":libelle,
                "Jours avec signal":int(signal.sum()),
                "Jours avec feu et signal (VP)":vp,
                "Jours avec feu sans signal (FN)":fn,
                "Jours sans feu avec signal (FP)":fp,
                "Jours sans feu sans signal (VN)":vn,
                "K06 · couverture des jours avec feu (%)":round(100*vp/(vp+fn),1) if vp+fn else np.nan,
            })
        st.dataframe(pd.DataFrame(scenarios),hide_index=True,use_container_width=True)
        st.caption(f"Échantillon : {len(obs)} journées météo disponibles avec les filtres choisis. Le niveau météo est départemental, même lorsqu'une commune est sélectionnée. FP ne signifie pas une erreur de prévision. K07 correspond ici à la colonne « jours avec signal », et non à des jours de patrouille.")
        if len(obs)==0:
            st.warning("Aucune date météo exploitable dans les filtres : pas de conclusion sur les seuils.")
        elif selected_communes:
            st.info("Les scénarios ci-dessus croisent un indice météo départemental avec les jours de feu des seules communes sélectionnées : leur interprétation est locale et exploratoire, non une performance prévisionnelle du SDIS.")
        if seuils is not None:
            with st.expander("Valeurs de référence K06/K07 du pipeline (240 jours)"):
                st.dataframe(seuils,hide_index=True,use_container_width=True)
                st.caption("Valeurs historiques du pipeline complet : ne pas les confondre avec les résultats recalculés après filtres.")

    st.markdown("#### 2 · À quelle heure la première alerte est-elle enregistrée ?")
    candidates = list(RAW.rglob("Incendies.csv"))
    source = candidates[0] if candidates else RAW / "bdiff/Incendies.csv"
    if "date_heure_alerte" in fires.columns:
        heures = fires[["id_incendie","date_heure_alerte"]].copy()
        heures["date_heure_alerte"] = pd.to_datetime(heures["date_heure_alerte"],errors="coerce")
        origine_heures = "table Gold"
    else:
        heures = first_alert_hours(str(source))
        origine_heures = "export BDIFF brut"
    if heures is None:
        st.warning("Heures d'alerte indisponibles : le Gold a conservé seulement la date et aucun export BDIFF brut n'est accessible.")
    else:
        horodatages = filtered[["id_incendie"]].merge(heures,on="id_incendie",how="left",validate="one_to_one")
        nb_heures = int(horodatages["date_heure_alerte"].notna().sum())
        c1,c2=st.columns(2)
        c1.metric("Premières alertes horodatées",f"{nb_heures} / {len(horodatages)}")
        c2.metric("Source des heures",origine_heures)
        if nb_heures:
            horodatages["heure"] = horodatages["date_heure_alerte"].dt.hour
            hist = pd.DataFrame({"heure":range(24)}).merge(horodatages.groupby("heure").size().reset_index(name="nombre"),on="heure",how="left").fillna({"nombre":0})
            fig=px.line(hist,x="heure",y="nombre",markers=True,title="Répartition horaire des premières alertes enregistrées",labels={"heure":"Heure (0–23 h)","nombre":"Premières alertes"})
            fig.update_traces(line_color=RED,marker_color=RED)
            fig.update_xaxes(dtick=1)
            graph(fig,"prevention-hours",height=340)
        st.caption("L'heure de première alerte BDIFF n'est ni l'heure exacte de départ du feu, ni l'heure de déclenchement d'un engin, ni l'heure d'arrivée des secours.")

    st.markdown("#### 3 · Interviennent-ils à temps ? Donnée encore manquante")
    st.warning("Impossible de mesurer un temps de réponse ou de qualifier une intervention de « tardive » avec BDIFF, IGN et la Météo des forêts seuls.")
    etapes=pd.DataFrame([
        {"Étape":"Début réel du feu","Horodatage":"Non disponible","Utilité":"Délai avant détection"},
        {"Étape":"Appel reçu au CTA / CODIS","Horodatage":"À demander au SDIS","Utilité":"Origine de la chaîne de traitement"},
        {"Étape":"Première alerte BDIFF","Horodatage":"Disponible si export brut ou Gold enrichi","Utilité":"Heure de première alerte enregistrée (pas la même garantie que CTA)"},
        {"Étape":"Transmission / engagement d'un engin","Horodatage":"À demander au SDIS","Utilité":"Délai de traitement et déclenchement"},
        {"Étape":"Départ du centre de secours","Horodatage":"À demander au SDIS","Utilité":"Délai de départ"},
        {"Étape":"Arrivée sur les lieux","Horodatage":"À demander au SDIS","Utilité":"Délai de trajet / délai global si appariement fiable"},
        {"Étape":"Maîtrise / extinction","Horodatage":"À demander au SDIS","Utilité":"Durée opérationnelle"},
    ])
    st.dataframe(etapes,hide_index=True,use_container_width=True)
    st.caption("Les horodatages doivent être définis avec le SDIS, appariés par identifiant de dossier et contrôlés (fuseau horaire, doublons, différences entre événements). Aucun seuil de délai acceptable n'est supposé.")
    with st.expander("KPI d'intervention à construire quand les données SDIS seront autorisées"):
        st.markdown("""
- **I01 — Délai de traitement** : transmission au centre moins réception initiale, pour les dossiers appariés.
- **I02 — Délai de départ** : départ de l'engin moins engagement, sur interventions documentées.
- **I03 — Délai d'arrivée** : arrivée sur site moins première réception, en indiquant le périmètre et les exclusions.
- **I04 — Distribution des délais** : médiane, 90e percentile, effectif valide et part manquante.
- **I05 — Détection / signalement** : délai entre détection horodatée et réception, seulement si les deux existent.

**Aucun de ces indicateurs n'est actuellement calculable de façon fiable.** Une carte des casernes et des routes aiderait à étudier les distances théoriques, mais ne prouve pas les temps d'arrivée.
""")

    st.markdown("#### 4 · Solutions concrètes à étudier avec le SDIS")
    propositions=pd.DataFrame([
        {"Piste":"Information préventive ciblée","Justification disponible":"Saisonnalité et proximité habitat-forêt","Validation / donnée manquante":"Canaux, audience, messages, impact réel"},
        {"Piste":"Surveillance renforcée lors de contextes météo défavorables","Justification disponible":"Danger départemental et événements historiques","Validation / donnée manquante":"Doctrine SDIS, IFM opérationnel, ressources, coût"},
        {"Piste":"Repérage préalable des accès aux massifs","Justification disponible":"Secteurs arborés et bâtiments proches","Validation / donnée manquante":"Pistes praticables, barrières, points d'eau et reconnaissance terrain"},
        {"Piste":"Suivi de la chaîne d'alerte","Justification disponible":"Heure de première alerte BDIFF","Validation / donnée manquante":"Journaux CTA/CODIS, engagements, départs, arrivées"},
    ])
    st.dataframe(propositions,hide_index=True,use_container_width=True)
    st.info("Ces pistes sont des hypothèses de prévention et d'amélioration de la connaissance opérationnelle, pas des consignes automatiques à appliquer en situation d'urgence.")

with tabs[5]:
    st.subheader("Sources, contrôles et interprétation")
    st.markdown("""
**Sources utilisées**
- **BDIFF 2021–2025** : incendies et surfaces forestières / totales (Gold local). Les surfaces et effectifs affichés sont recalculés après filtres.
- **IGN BD Forêt V2** : superficie boisée de référence ; K03 = 1 000 × surface classée forêt parcourue / superficie boisée, sur la période sélectionnée.
- **IGN BD TOPO 2026** : limites communales, empreintes et usages des bâtiments. Proximité calculée à 50, 100 ou 200 mètres.
- **INSEE 2023** : population municipale, non directement assimilable à la population exposée.
- **Classement réglementaire 2026** : indicateur de commune concernée, pas de périmètre réglementaire de chaque bâtiment.

**Précautions**
- Le K03 ne représente ni une prévision, ni une probabilité annuelle de départ de feu.
- Les indicateurs de proximité des bâtiments ne varient pas selon les années de feux filtrées : millésime des bâtiments 2026.
- Les niveaux météo sont départementaux, non spécifiques à une commune ; couverture temporelle partielle.
- La date de première alerte ne démontre ni l'heure exacte de départ ni la cause de l'incendie. Les temps d'intervention nécessitent les horodatages CTA/CODIS et les rapports d'engagement.
- Il n'y a **aucun classement national fiable** dans ce prototype. Pour comparer le 77 à la France, il faudra une base harmonisée tous départements confondus.
- La BD Forêt servant aux distances a été filtrée selon une définition exploratoire des formations arborées. Elle n'est pas nécessairement identique au périmètre du dénominateur forestier K03.
""")
    st.markdown("#### Cohérence des sources")
    st.write(f"Incendies dans les Gold : **{len(fires)}**, entre **{min_date}** et **{max_date}**.")
    st.write(f"Communes du tableau de proximité : **{len(territories)}**.")
    st.write(f"Communes avec effectifs historiques différents entre Gold et tableau territorial : **{old_count_diffs}**.")
    if old_count_diffs:
        st.warning("Recalculer le fichier territorial après alignement du corpus historique, avant de présenter un tableau de décision officiel.")
    st.download_button("Exporter les indicateurs des communes sélectionnées (CSV)",data=view_territories.to_csv(index=False).encode("utf-8-sig"),file_name="sdis77_indicateurs_filtres.csv",mime="text/csv",use_container_width=True)
