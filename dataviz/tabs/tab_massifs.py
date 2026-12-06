"""Tab 2: Spatial Vulnerability by Massif and Top Communes Ranking (KPI 2)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import build_massifs_chart, build_top_communes_chart


def render_tab_massifs(df_massifs: pd.DataFrame, df_ranking: pd.DataFrame) -> None:
    """Render Tab 2: Massif vulnerability and ranking with visual charts."""
    st.subheader("Vulnérabilité territoriale par zone de massif et interface WUI")

    # 1 visuel prioritaire en pleine largeur, détail en dessous
    st.altair_chart(build_massifs_chart(df_massifs), width="stretch")

    st.markdown("---")

    st.altair_chart(build_top_communes_chart(df_ranking, top_n=10), width="stretch")

    st.markdown("---")
    st.subheader("Classement exhaustif des communes sinistrées")

    st.dataframe(
        df_ranking[[
            "rang", "nom_commune", "zone_massif", "statut_wui", "total_feux", "surface_totale_ha",
            "plus_grand_feu_ha", "part_surface_departementale_pct"
        ]].rename(columns={
            "rang": "Rang",
            "nom_commune": "Commune",
            "zone_massif": "Massif",
            "statut_wui": "Statut WUI",
            "total_feux": "Nombre de feux",
            "surface_totale_ha": "Surface brûlée (ha)",
            "plus_grand_feu_ha": "Plus grand feu (ha)",
            "part_surface_departementale_pct": "Part dép. (%)",
        }),
        hide_index=True,
        width="stretch",
    )
