"""Tab 2: Spatial Vulnerability by Massif, Gironde GPS Map & Top Communes (KPI 2)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import build_massifs_chart, build_top_communes_chart


def render_tab_massifs(df_massifs: pd.DataFrame, df_ranking: pd.DataFrame) -> None:
    """Render Tab 2: Massif vulnerability, Gironde GPS fire map, and commune ranking."""
    st.subheader("Vulnérabilité territoriale par zone de massif et interface WUI")

    st.altair_chart(build_massifs_chart(df_massifs), width="stretch")

    if {"latitude", "longitude"}.issubset(df_ranking.columns) and not df_ranking.empty:
        st.markdown("---")
        st.subheader("Carte GPS des communes sinistrées en Gironde (jointure `geo.api.gouv.fr`)")
        st.caption(
            "Chaque point correspond au centroïde officiel INSEE (`silver.communes_geo_clean`), "
            "relié à sa station Météo-France la plus proche (30 stations) et au point Copernicus ERA5 (`44,74° N, -0,68° O`)."
        )
        df_map = df_ranking[["latitude", "longitude", "surface_totale_ha"]].dropna().copy()
        df_map["size"] = (df_map["surface_totale_ha"].clip(lower=1.0) ** 0.5) * 45.0
        st.map(df_map, latitude="latitude", longitude="longitude", size="size", color="#e11d48")

    st.markdown("---")
    st.altair_chart(build_top_communes_chart(df_ranking, top_n=10), width="stretch")

    st.markdown("---")
    st.subheader("Classement exhaustif des communes sinistrées")

    cols = [
        "rang", "nom_commune", "zone_massif", "statut_wui",
        "total_feux", "surface_totale_ha", "plus_grand_feu_ha",
        "part_surface_departementale_pct",
    ]
    rename_map = {
        "rang": "Rang",
        "nom_commune": "Commune",
        "zone_massif": "Massif",
        "statut_wui": "Statut WUI",
        "total_feux": "Nombre de feux",
        "surface_totale_ha": "Surface brûlée (ha)",
        "plus_grand_feu_ha": "Plus grand feu (ha)",
        "part_surface_departementale_pct": "Part dép. (%)",
    }
    if "distance_copernicus_km" in df_ranking.columns:
        cols.insert(4, "distance_copernicus_km")
        rename_map["distance_copernicus_km"] = "Dist. Copernicus (km)"

    st.dataframe(
        df_ranking[cols].rename(columns=rename_map),
        hide_index=True,
        width="stretch",
    )
