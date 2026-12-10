"""SDIS 33 Wildfire Decision Support Dashboard.

Main Streamlit Application Coordinator.
Author: SDIS 33 Data Engineering & Analytics Team
Framework: Streamlit & DuckDB OLAP
Standards: Modular KISS Architecture, Kimball Dimensional Modeling (Gold Views)
Academic Reference: Titre RNCP 36209 Niveau 7 · Master MD5 (UE01.B / UE01.C)
"""

from __future__ import annotations

from pathlib import Path
import sys

# Ensure project root is in sys.path when running from any directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from dataviz.data_loader import load_gold_views, DEFAULT_DB_PATH
from dataviz.tabs.tab_alerting import render_tab_alerting
from dataviz.tabs.tab_massifs import render_tab_massifs
from dataviz.tabs.tab_horaires import render_tab_horaires
from dataviz.tabs.tab_bilan import render_tab_bilan
from dataviz.tabs.tab_roi import render_tab_roi

# -----------------------------------------------------------------------------
# Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="SDIS 33 · Décision Feux de Forêt",
    page_icon="🌲",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# High-Legibility Executive Visual Standard
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Executive High-Legibility Visual System */
    div[data-testid="stMetricValue"] {
        font-size: 2.1rem !important;
        font-weight: 800 !important;
        color: #0f172a !important;
        letter-spacing: -0.02em !important;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        color: #1e293b !important;
    }
    div[data-testid="stMetricDelta"] {
        font-size: 0.92rem !important;
        font-weight: 700 !important;
    }
    h1 {
        font-size: 2.1rem !important;
        font-weight: 800 !important;
        color: #0f172a !important;
    }
    h2, h3 {
        font-size: 1.35rem !important;
        font-weight: 700 !important;
        color: #0f172a !important;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        padding-top: 8px !important;
        padding-bottom: 8px !important;
    }
    .stMarkdown p, .stMarkdown li {
        font-size: 1.02rem !important;
        line-height: 1.55 !important;
        color: #1e293b !important;
    }
    .stAlert p {
        font-size: 0.98rem !important;
        line-height: 1.5 !important;
    }
    div[data-testid="stVegaLiteChart"] {
        padding-top: 14px !important;
        overflow: visible !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Data Loading
# -----------------------------------------------------------------------------
views = load_gold_views(DEFAULT_DB_PATH)
df_vigi = views["vigilance"]
df_massifs = views["massifs"]
df_horaires = views["horaires"]
df_ranking = views["ranking"]
df_bilan = views["bilan"]
df_mensuel = views.get("mensuel")
df_val_copernicus = views.get("validation_copernicus")
df_vigi_10y = views.get("vigilance_10y")
df_semaine_weekend = views.get("semaine_weekend")
df_fwi_sim = views.get("fwi_simulation")

# -----------------------------------------------------------------------------
# Sidebar: Operational Filters & Governance Context
# -----------------------------------------------------------------------------
st.sidebar.title("SDIS 33 · Gironde")
st.sidebar.markdown("**Système d'Aide à la Décision**  \n*Campagne feux de forêt 2027*")

st.sidebar.markdown("---")
st.sidebar.subheader("Filtres opérationnels")

all_massifs = ["Tous"] + sorted(df_massifs["zone_massif"].unique().tolist())
selected_massif = st.sidebar.selectbox("Zone de massif forestier :", all_massifs)

all_wui = ["Tous"] + sorted(df_massifs["statut_wui"].unique().tolist())
selected_wui = st.sidebar.selectbox("Interface forêt-habitat (WUI) :", all_wui)
st.sidebar.caption("Filtre l'analyse territoriale (Onglet 2 : massifs et communes)")

st.sidebar.markdown("---")
st.sidebar.subheader("Gouvernance & Référentiel")
st.sidebar.markdown("""
* **Décideur :** Directeur départemental du SDIS 33
* **Entrepôt :** DuckDB OLAP (Schéma en étoile)
* **Temps de réponse :** < 10 ms (vues Gold)
* **Sources officielles :** BDIFF (2016-2025), Copernicus ERA5 FWI, Météo-France, IGN BD Forêt V2
* **Certification :** RNCP 36209 Niveau 7
""")

# Filtering
filtered_massifs = df_massifs.copy()
filtered_ranking = df_ranking.copy()

if selected_massif != "Tous":
    filtered_massifs = filtered_massifs[filtered_massifs["zone_massif"] == selected_massif]
    filtered_ranking = filtered_ranking[filtered_ranking["zone_massif"] == selected_massif]

if selected_wui != "Tous":
    filtered_massifs = filtered_massifs[filtered_massifs["statut_wui"] == selected_wui]
    filtered_ranking = filtered_ranking[filtered_ranking["statut_wui"] == selected_wui]

# -----------------------------------------------------------------------------
# Header & Modular Tab Routing
# -----------------------------------------------------------------------------
st.title("SDIS 33 : Système d'aide à la décision feux de forêt")
st.markdown("""
**Arbitrage stratégique 2027 :** Réviser le seuil de déclenchement du dispositif d'alerte renforcée (Météo des forêts) 
et réaligner les vacations de garde sur le pic thermique (16h-20h heure française) pour éviter la sur-mobilisation inutile.
""")

tab_alerting, tab_massifs, tab_horaires, tab_bilan, tab_roi = st.tabs([
    "Alerte et vigilance (KPI 1)",
    "Vulnérabilité spatiale (KPI 2)",
    "Pic horaire et semaine (KPI 3)",
    "Trajectoire 10 ans (KPI 4)",
    "ROI et décision 2027",
])

with tab_alerting:
    render_tab_alerting(df_vigi, df_val_copernicus, df_vigi_10y)

with tab_massifs:
    render_tab_massifs(filtered_massifs, filtered_ranking)

with tab_horaires:
    render_tab_horaires(df_horaires, df_semaine_weekend)

with tab_bilan:
    render_tab_bilan(df_bilan, df_mensuel, df_vigi_10y)

with tab_roi:
    render_tab_roi(df_fwi_sim)
