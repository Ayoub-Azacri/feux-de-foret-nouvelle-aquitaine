"""Tab 1: Alerting Météo, Validation Copernicus FWI & Garde-fou (KPI 1)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import (
    build_copernicus_validation_chart,
    build_kpi_performance_chart,
    build_vigilance_10y_chart,
)


def render_tab_alerting(
    df_vigi: pd.DataFrame,
    df_val_copernicus: pd.DataFrame | None = None,
    df_vigi_10y: pd.DataFrame | None = None,
) -> None:
    """Render Tab 1: KPI 1 Vigilance, Copernicus ERA5 cross-validation, and 10-year noise."""
    st.subheader("Évaluation du seuil d'alerte et validation croisée Copernicus ERA5 FWI")

    taux_non_anticipe = float(df_vigi["taux_feux_non_anticipes_pct"].iloc[0])
    eval_kpi1 = str(df_vigi["evaluation_kpi1"].iloc[0])
    taux_fausse_alerte = float(df_vigi["taux_fausses_alertes_pct"].iloc[0])
    eval_gf = str(df_vigi["evaluation_garde_fou"].iloc[0])
    nb_non_anticipes = int(df_vigi["feux_non_anticipes"].iloc[0])
    nb_majeurs = int(df_vigi["feux_majeurs_sup_5ha"].iloc[0])
    nb_fausses = int(df_vigi["jours_sans_feu_majeur"].iloc[0])
    nb_alertes = int(df_vigi["jours_alerte_vigilance_haute"].iloc[0])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(
        label="Feux non anticipés MDF (KPI 1)",
        value=f"{taux_non_anticipe} %",
        delta="Objectif <= 15,0 %",
        delta_color="inverse",
    )
    col2.metric(
        label="Feux > 5 ha en vigilance basse",
        value=f"{nb_non_anticipes} / {nb_majeurs}",
        help="Feux de forêt > 5 ha survenus sous vigilance Météo des forêts basse (< 3) sur 2024-2025.",
    )
    col3.metric(
        label="Fausses alertes MDF Orange",
        value=f"{taux_fausse_alerte} %",
        delta="Plafond max <= 35,0 %",
        delta_color="inverse",
    )
    col4.metric(
        label="Jours Orange sans feu > 1 ha",
        value=f"{nb_fausses} / {nb_alertes}",
        help="Journées Orange/Rouge 2024-2025 sans départ > 1 ha (2026 exclu, DEC-009).",
    )

    st.markdown("---")
    st.altair_chart(build_kpi_performance_chart(df_vigi), width="stretch")

    if df_val_copernicus is not None and not df_val_copernicus.empty:
        st.markdown("---")
        st.subheader("Validation croisée Copernicus ERA5 FWI contre Météo des forêts (2024-2025)")
        c_v1, c_v2, c_v3 = st.columns(3)
        c_v1.metric("Corrélation Tmax (ERA5 vs 31 stations)", "r = 0,995", "MAE = 0,51 °C")
        c_v2.metric("Corrélation danger (FWI vs MDF)", "r = 0,720", "240 jours d'été communs")
        c_v3.metric("Seuil calibré 10 ans (FWI >= 30)", "12,8 % ratés", "5 / 39 feux > 5 ha (2016-2025)")

        st.altair_chart(build_copernicus_validation_chart(df_val_copernicus), width="stretch")

    if df_vigi_10y is not None and not df_vigi_10y.empty:
        st.markdown("---")
        st.altair_chart(build_vigilance_10y_chart(df_vigi_10y), width="stretch")

    st.markdown("---")
    c_diag_left, c_diag_right = st.columns([1, 1])

    with c_diag_left:
        st.markdown("### Diagnostic opérationnel")
        st.warning(
            f"**KPI 1 : {eval_kpi1}**\n\n"
            f"Sur `{nb_majeurs}` feux de forêt majeurs (`> 5 ha`) en étés 2024-2025, `{nb_non_anticipes}` sont survenus "
            f"sous vigilance Météo des forêts Vert ou Jaune (`{taux_non_anticipe} %` non anticipés)."
        )
        st.error(
            f"**Garde-fou : {eval_gf}**\n\n"
            f"Sur `{nb_alertes}` journées Orange/Rouge en 2024-2025, `{nb_fausses}` n'ont enregistré aucun feu `> 1 ha` "
            f"(`{taux_fausse_alerte} %`). Descendre simplement au niveau Jaune monte les fausses alertes à `76,4 %` (`42/55`)."
        )

    with c_diag_right:
        st.markdown("### Décision retenue (`DEC-013`)")
        st.info(
            "La validation croisée sur 2024-2025 montre que **Copernicus ERA5 FWI** concorde avec les 31 stations locales "
            "(`r = 0,995` sur la température max) et anticipe `4/4` feux majeurs en `34` jours (`FWI >= 38`), contre `55` jours en MDF Jaune.\n\n"
            "Sur 10 étés (`2016-2025`, `39` feux `> 5 ha`), le seuil calibré **`FWI >= 30,0`** couplé au filtre local vent/humidité "
            "ramène les feux ratés à **`12,8 %`** (sous la cible de `15 %`) sans épuiser les volontaires."
        )
