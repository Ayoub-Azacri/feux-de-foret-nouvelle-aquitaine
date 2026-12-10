"""Tab 4: 10-Year Multi-Year Trajectory, Inter-Annual Noise & Warehouse Audit (KPI 4)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import build_bilan_chart, build_mensuel_chart


def render_tab_bilan(
    df_bilan: pd.DataFrame,
    df_mensuel: pd.DataFrame | None = None,
    df_vigi_10y: pd.DataFrame | None = None,
) -> None:
    """Render Tab 4: 10-year trends (2016-2025), monthly dynamics, and noise summary."""
    st.subheader("Trajectoire 10 ans des feux de forêt en Gironde (2016-2025)")

    total_feux = int(df_bilan["nb_feux"].sum())
    surface_totale = float(df_bilan["surface_totale_brulee_ha"].sum())
    surface_mediane_annuelle = float(df_bilan["surface_totale_brulee_ha"].median())
    ecart_type_feux = float(df_bilan["nb_feux"].std()) if len(df_bilan) > 1 else 0.0

    surface_2022 = float(
        df_bilan.loc[df_bilan["annee"] == 2022, "surface_totale_brulee_ha"].sum()
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Feux de forêt (2016-2025)", f"{total_feux:,}".replace(",", " "), "10 années BDIFF")
    k2.metric(
        "Surface totale brûlée",
        f"{surface_totale:,.1f} ha".replace(",", " "),
        f"dont 2022 : {surface_2022:,.1f} ha".replace(",", " "),
    )
    k3.metric("Surface annuelle médiane", f"{surface_mediane_annuelle:,.1f} ha".replace(",", " "), "Statistique robuste")
    k4.metric("Bruit inter-annuel (écart-type)", f"± {ecart_type_feux:.1f} feux/an", "Variabilité naturelle")

    st.markdown("---")
    st.altair_chart(build_bilan_chart(df_bilan), width="stretch")

    st.markdown("---")
    if df_mensuel is not None and not df_mensuel.empty:
        st.altair_chart(build_mensuel_chart(df_mensuel), width="stretch")
        st.markdown("---")

    st.subheader("Indicateurs pluriannuels consolidés (`DEC-013`)")
    st.info(
        "**Extension 10 ans (`2016-2025`, `DEC-013`) :** L'intégration automatisée de l'archive BDIFF (`1 380` feux de forêt en Gironde) "
        "et de Copernicus ERA5 FWI (`3 653` jours) permet désormais de mesurer un vrai bruit inter-annuel sur 10 étés (`100,3 ± 55,0` feux d'été, "
        "médiane estivale de `94,8 ha` contre une moyenne de `2 992,9 ha` écrasée par la crise de 2022)."
    )

    st.dataframe(
        df_bilan.rename(
            columns={
                "annee": "Année",
                "nb_feux": "Total feux",
                "nb_communes_touchees": "Communes touchées",
                "surface_totale_brulee_ha": "Surface totale (ha)",
                "surface_foret_perdue_ha": "Forêt détruite (ha)",
                "surface_moyenne_ha": "Moyenne par feu (ha)",
                "plus_grand_feu_ha": "Plus grand feu (ha)",
            }
        ),
        hide_index=True,
        width="stretch",
    )

    if df_vigi_10y is not None and not df_vigi_10y.empty:
        with st.expander("Voir le détail des 10 étés (Copernicus FWI High+ vs feux BDIFF)"):
            st.dataframe(
                df_vigi_10y.rename(
                    columns={
                        "annee": "Année",
                        "total_feux_estivaux": "Feux d'été",
                        "feux_majeurs_sup_5ha": "Feux > 5 ha",
                        "feux_sup_5ha_non_anticipes": "Ratés (FWI < High)",
                        "taux_non_anticipes_pct": "Taux ratés (%)",
                        "jours_fwi_high_plus": "Jours FWI High+",
                        "jours_fausses_alertes": "Fausses alertes (j)",
                        "taux_fausses_alertes_pct": "Fausses alertes (%)",
                        "surface_estivale_ha": "Surface été (ha)",
                    }
                ),
                hide_index=True,
                width="stretch",
            )
