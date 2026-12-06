"""Tab 3: Thermal Peak & Staffing Shift Optimization (KPI 3)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import build_horaires_chart


def render_tab_horaires(df_horaires: pd.DataFrame) -> None:
    """Render Tab 3: Shift hours and peak heat analysis."""
    st.subheader("Concentration horaire des départs de feu et aménagement des plannings de garde")

    c_pic1, c_pic2, c_pic3 = st.columns(3)
    row_pic = df_horaires[df_horaires["tranche_horaire"].str.contains("Pic thermique")].iloc[0]

    c_pic1.metric(
        "Feux en pic thermique (14h-18h)",
        f"{int(row_pic['nb_feux'])} feux",
        f"{row_pic['part_feux_pct']} % du total",
    )
    c_pic2.metric(
        "Surface détruite en pic thermique",
        f"{row_pic['surface_totale_ha']} ha",
        f"{row_pic['part_surface_pct']} % de la surface",
    )
    c_pic3.metric(
        "Conditions météo moyennes",
        f"{row_pic['temp_max_moyenne_c']} °C",
        f"Vent moyen: {row_pic['vent_max_moyen_kmh']} km/h",
    )

    st.markdown("---")

    # 1 visuel prioritaire en pleine largeur, décision en dessous
    st.altair_chart(build_horaires_chart(df_horaires), width="stretch")

    st.markdown("---")
    st.subheader("Organisation opérationnelle des astreintes et vacations")
    st.info(
        "**Recommandation SDIS 33 :** La plage de 4 heures entre 14h et 18h UTC concentre **59,1 % des surfaces détruites** de l'été.\n\n"
        "Les plannings des sapeurs-pompiers professionnels et volontaires doivent être décalés vers un créneau renforcé 12h - 20h UTC. "
        "Garantir 90 % de présence des équipages au centre de secours sur ce pic thermique permet d'attaquer tout départ de feu naissant "
        "en moins de 10 minutes, avant qu'il n'atteigne le seuil d'emballement de 5 hectares."
    )
