"""Tab 3: Thermal Peak, Weekday vs Weekend & Staffing Shift Optimization (KPI 3)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import build_horaires_chart, build_semaine_weekend_chart


def render_tab_horaires(
    df_horaires: pd.DataFrame,
    df_semaine_weekend: pd.DataFrame | None = None,
) -> None:
    """Render Tab 3: Shift hours, peak heat analysis, and weekday vs weekend breakdown."""
    st.subheader("Concentration horaire des départs de feu et aménagement des plannings de garde")

    c_pic1, c_pic2, c_pic3 = st.columns(3)
    row_pic = df_horaires[df_horaires["tranche_horaire"].str.contains("Pic thermique")].iloc[0]

    c_pic1.metric(
        "Feux en pic thermique (16h-20h)",
        f"{int(row_pic['nb_feux'])} feux",
        f"{row_pic['part_feux_pct']} % du total",
    )
    c_pic2.metric(
        "Surface détruite en pic thermique",
        f"{row_pic['surface_totale_ha']:,.1f} ha",
        f"{row_pic['part_surface_pct']} % de la surface",
    )
    c_pic3.metric(
        "Conditions météo moyennes",
        f"{row_pic['temp_max_moyenne_c']} °C",
        f"Vent moyen: {row_pic['vent_max_moyen_kmh']} km/h",
    )

    st.markdown("---")
    st.altair_chart(build_horaires_chart(df_horaires), width="stretch")

    if df_semaine_weekend is not None and not df_semaine_weekend.empty:
        st.markdown("---")
        with st.expander(
            "Vérification complémentaire : y a-t-il un effet week-end ? (2016-2025, 10 ans)",
            expanded=False,
        ):
            st.caption(
                "Conclusion : la fréquence quotidienne est quasi identique en semaine (0,380 feu/j) et le week-end "
                "(0,373 feu/j), ce qui confirme la nécessité de maintenir la garde décalée 7 jours sur 7."
            )
            row_sem = df_semaine_weekend[df_semaine_weekend["est_weekend"] == False].iloc[0]  # noqa: E712
            row_wk = df_semaine_weekend[df_semaine_weekend["est_weekend"] == True].iloc[0]  # noqa: E712

            cw1, cw2, cw3 = st.columns(3)
            cw1.metric(
                "Fréquence en semaine (Lun-Ven)",
                f"{row_sem['feux_par_jour']:.3f} feu/jour",
                f"{int(row_sem['nb_feux'])} feux ({row_sem['part_feux_pct']} %)",
            )
            cw2.metric(
                "Fréquence le week-end (Sam-Dim)",
                f"{row_wk['feux_par_jour']:.3f} feu/jour",
                f"{int(row_wk['nb_feux'])} feux ({row_wk['part_feux_pct']} %)",
            )
            cw3.metric(
                "Part des surfaces brûlées en semaine",
                f"{row_sem['part_surface_pct']} %",
                f"{row_sem['surface_totale_ha']:,.1f} ha (dont crise 2022)",
            )

            st.altair_chart(build_semaine_weekend_chart(df_semaine_weekend), width="stretch")

    st.markdown("---")
    st.subheader("Organisation opérationnelle des astreintes et vacations")
    st.info(
        f"**Recommandation SDIS 33 :** En heure française d'été, la plage `16h-20h` concentre **{row_pic['part_feux_pct']} % des départs** "
        f"et **{row_pic['part_surface_pct']} % des surfaces brûlées** (et `98,8 %` des surfaces sur l'ensemble `12h-20h`). Par ailleurs, sur 10 ans (`2016-2025`), "
        "les feux démarrent au même rythme quotidien en semaine (`0,380` feu/jour) que le week-end (`0,373` feu/jour), avec `97,32 %` des surfaces brûlées "
        "initiées du lundi au vendredi.\n\n"
        "Les vacations de garde postée doivent donc être décalées sur le créneau **`12h-20h` (heure locale, 7j/7)** "
        "pour pré-positionner les camions dès midi et attaquer les départs naissants en moins de 10 minutes."
    )
