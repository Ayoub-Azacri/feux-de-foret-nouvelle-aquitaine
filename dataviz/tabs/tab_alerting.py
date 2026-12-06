"""Tab 1: Alerting Météo & Garde-fou de Sur-mobilisation (KPI 1)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import (
    build_kpi_performance_chart,
    build_confusion_matrix_chart,
)


def render_tab_alerting(df_vigi: pd.DataFrame) -> None:
    """Render Tab 1: KPI 1 Vigilance & Safeguard analysis with visual decision charts."""
    st.subheader("Évaluation du seuil Météo des forêts et prévention de l'épuisement opérationnel")

    col1, col2, col3, col4 = st.columns(4)

    taux_non_anticipe = df_vigi["taux_feux_non_anticipes_pct"].iloc[0]
    eval_kpi1 = df_vigi["evaluation_kpi1"].iloc[0]
    taux_fausse_alerte = df_vigi["taux_fausses_alertes_pct"].iloc[0]
    eval_gf = df_vigi["evaluation_garde_fou"].iloc[0]

    col1.metric(
        label="Taux feux non anticipés (KPI 1)",
        value=f"{taux_non_anticipe} %",
        delta="Objectif <= 15.0 %",
        delta_color="inverse",
    )
    col2.metric(
        label="Feux majeurs en vigilance basse",
        value=f"{int(df_vigi['feux_non_anticipes'].iloc[0])} / {int(df_vigi['feux_majeurs_sup_5ha'].iloc[0])}",
        help="Feux > 5 ha survenus sous vigilance Météo des forêts basse (< 3).",
    )
    col3.metric(
        label="Taux fausses alertes (Garde-fou)",
        value=f"{taux_fausse_alerte} %",
        delta="Plafond max <= 35.0 %",
        delta_color="inverse",
    )
    col4.metric(
        label="Jours haute alerte sans feu",
        value=f"{int(df_vigi['jours_sans_feu_majeur'].iloc[0])} / {int(df_vigi['jours_alerte_vigilance_haute'].iloc[0])}",
        help="Journées Orange/Rouge où aucun feu > 1 ha n'a été enregistré.",
    )

    st.markdown("---")

    # 1 visuel prioritaire en pleine largeur, détail en dessous
    st.altair_chart(build_kpi_performance_chart(df_vigi), width="stretch")

    st.markdown("---")

    c_m_left, c_m_box, c_m_right = st.columns([1, 5, 1])
    with c_m_box:
        st.altair_chart(build_confusion_matrix_chart())

    st.markdown("---")

    c_diag_left, c_diag_right = st.columns([1, 1])

    with c_diag_left:
        st.markdown("### Diagnostic opérationnel")
        st.warning(
            f"**KPI 1 : {eval_kpi1}**\n\n"
            "Sur 5 feux majeurs (> 5 ha) observés en été, 4 sont survenus alors que l'alerte préventive était en niveau "
            "Vert ou Jaune. Le seuil actuel rate 80 % des gros sinistres."
        )
        st.error(
            f"**Garde-fou : {eval_gf}**\n\n"
            f"Sur 19 journées d'alerte Orange/Rouge, 16 n'ont enregistré aucun départ > 1 ha. Le taux de fausse alerte "
            f"atteint **{taux_fausse_alerte} %**, entraînant une fatigue inutile et un surcoût d'astreinte non justifié."
        )

    with c_diag_right:
        st.markdown("### Décision opérationnelle recommandée")
        st.info(
            "Abaisser le seuil au niveau Jaune sur l'ensemble du département ferait dépasser 90 % de fausses alertes, "
            "épuisant les équipages avant les semaines critiques d'août.\n\n"
            "La réponse équilibrée consiste à moduler l'alerte selon le terrain : déclencher le prépositionnement renforcé "
            "uniquement lorsque le risque météo touche un massif de pinède ou une commune à forte interface forêt-habitat."
        )
