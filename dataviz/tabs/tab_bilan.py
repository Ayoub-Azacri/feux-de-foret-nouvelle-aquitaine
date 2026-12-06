"""Tab 4: Multi-Year Trajectory and Warehouse Audit (KPI 4)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import build_bilan_chart, build_mensuel_chart


def render_tab_bilan(df_bilan: pd.DataFrame, df_mensuel: pd.DataFrame | None = None) -> None:
    """Render Tab 4: Multi-year trends, monthly dynamics, and consolidated indicators."""
    st.subheader("Trajectoire pluriannuelle des feux")

    # 1. Trajectoire pluriannuelle officielle (2024 vs 2025)
    st.altair_chart(build_bilan_chart(df_bilan), width="stretch")

    st.markdown("---")

    # 2. Dynamique infra-annuelle estivale (pic d'août)
    if df_mensuel is not None and not df_mensuel.empty:
        st.altair_chart(build_mensuel_chart(df_mensuel), width="stretch")
        st.markdown("---")

    st.subheader("Indicateurs pluriannuels consolidés")

    st.info(
        "**Cohérence opérationnelle et scalabilité (Décision DEC-007) :** "
        "Le benchmark pluriannuel couvre l'ère officielle de la Météo des forêts (2024-2025), garantissant 100 % de données réelles "
        "sans approximation ni seuil simulé. Il met en évidence le contraste entre l'été humide 2024 (13,4 ha) et la campagne 2025 (231,4 ha). "
        "L'entrepôt DuckDB est pré-câblé pour agréger instantanément le millésime 2026 dès sa consolidation ministérielle."
    )

    st.dataframe(
        df_bilan.rename(columns={
            "annee": "Année",
            "nb_feux": "Total feux",
            "nb_communes_touchees": "Communes touchées",
            "surface_totale_brulee_ha": "Surface totale (ha)",
            "surface_foret_perdue_ha": "Forêt détruite (ha)",
            "surface_moyenne_ha": "Moyenne par feu (ha)",
            "plus_grand_feu_ha": "Plus grand feu (ha)",
        }),
        hide_index=True,
        width="stretch",
    )

