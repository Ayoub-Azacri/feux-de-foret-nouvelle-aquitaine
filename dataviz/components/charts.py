"""Reusable Altair chart builders for SDIS 33 Dashboard.

Executive high-legibility typography standard:
- Minimum 16px bold for axis titles and chart headers
- Minimum 14px bold for tick labels and categories
- Minimum 14px bold for legends and tooltips
- Direct data labels on bars >= 15px bold
- Zero label truncation (labelLimit=0) and zero rotated text (labelAngle=0)
"""

from __future__ import annotations

import altair as alt
import pandas as pd


def _apply_typography(chart: alt.Chart) -> alt.Chart:
    """Enforce executive high-legibility typography floor across all visuals."""
    return chart.configure_axis(
        labelAngle=0,
        labelLimit=0,
        labelFontSize=14,
        labelFontWeight="bold",
        titleFontSize=16,
        titleFontWeight="bold",
        titlePadding=16,
        labelColor="#0f172a",
        titleColor="#0f172a",
        gridColor="#f1f5f9",
    ).configure_axisY(
        titlePadding=20,
        labelPadding=16,
    ).configure_legend(
        labelLimit=0,
        labelFontSize=14,
        labelFontWeight="bold",
        titleFontSize=15,
        titleFontWeight="bold",
        titleColor="#0f172a",
        labelColor="#0f172a",
        symbolSize=150,
    ).configure_title(
        fontSize=17,
        fontWeight="bold",
        color="#0f172a",
        anchor="start",
        subtitleFontSize=13,
        subtitleColor="#475569",
        subtitlePadding=6,
    ).configure_view(
        strokeWidth=0,
    )


def build_kpi_performance_chart(df_vigi: pd.DataFrame) -> alt.Chart:
    """Build comparison chart of actual metrics vs target thresholds with large text."""
    data = pd.DataFrame([
        {
            "indicateur": "Fausses alertes (Garde-fou)",
            "taux": float(df_vigi["taux_fausses_alertes_pct"].iloc[0]),
            "seuil": 35.0,
            "statut": "Sur-mobilisation (> 35%)",
            "couleur": "#f59e0b",
        },
        {
            "indicateur": "Feux non anticipés (KPI 1)",
            "taux": float(df_vigi["taux_feux_non_anticipes_pct"].iloc[0]),
            "seuil": 15.0,
            "statut": "Alerte (> 15%)",
            "couleur": "#e11d48",
        },
    ])

    base = alt.Chart(data).encode(
        y=alt.Y(
            "indicateur:N",
            title=None,
            scale=alt.Scale(paddingInner=0.55, paddingOuter=0.35),
            axis=alt.Axis(
                labelAngle=0,
                labelFontSize=15,
                labelFontWeight="bold",
                labelLimit=0,
                labelPadding=18,
            ),
        ),
    )

    bars = base.mark_bar(height=28, cornerRadiusTopRight=6, cornerRadiusBottomRight=6).encode(
        x=alt.X(
            "taux:Q",
            title="Taux constaté (%)",
            scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(labelAngle=0, labelFontSize=14, titleFontSize=16, titleFontWeight="bold", labelLimit=0),
        ),
        color=alt.Color("couleur:N", scale=None),
        tooltip=[
            alt.Tooltip("indicateur:N", title="Indicateur"),
            alt.Tooltip("taux:Q", title="Constaté (%)"),
            alt.Tooltip("seuil:Q", title="Seuil toléré (%)"),
            alt.Tooltip("statut:N", title="Verdict"),
        ],
    )

    targets = base.mark_tick(
        color="#15803d",
        thickness=5,
        size=44,
    ).encode(
        x=alt.X("seuil:Q"),
        tooltip=[alt.Tooltip("seuil:Q", title="Seuil limite cible (%)")],
    )

    text = base.mark_text(
        align="left",
        baseline="middle",
        dx=14,
        fontSize=15,
        fontWeight="bold",
    ).encode(
        x=alt.X("taux:Q"),
        text=alt.Text("taux:Q", format=".1f"),
    )

    chart = (bars + targets + text).properties(
        title=alt.TitleParams(
            text="Écart critique aux seuils départementaux autorisés",
            subtitle="Taux constaté (%) face au seuil maximal toléré (trait vert vertical)",
            fontSize=17,
            fontWeight="bold",
        ),
        height=alt.Step(70),
    )

    return _apply_typography(chart)


def build_confusion_matrix_chart() -> alt.Chart:
    """Build a visual 2x2 decision matrix heatmap with large, legible numbers."""
    matrix_data = pd.DataFrame([
        {
            "vigilance": "Vigilance haute (>= 3)",
            "gravite": "Feu majeur (> 5 ha)",
            "nb": 1,
            "title_line": "Vrai Positif",
            "sub_line": "1 cas (20%)",
        },
        {
            "vigilance": "Vigilance basse (< 3)",
            "gravite": "Feu majeur (> 5 ha)",
            "nb": 4,
            "title_line": "Faux Négatif",
            "sub_line": "4 cas majeurs (80%)",
        },
        {
            "vigilance": "Vigilance haute (>= 3)",
            "gravite": "Feu ordinaire (<= 5 ha)",
            "nb": 18,
            "title_line": "Faux Positif",
            "sub_line": "18 alertes sans feu",
        },
        {
            "vigilance": "Vigilance basse (< 3)",
            "gravite": "Feu ordinaire (<= 5 ha)",
            "nb": 398,
            "title_line": "Vrai Négatif",
            "sub_line": "398 feux ordinaires",
        },
    ])

    base = alt.Chart(matrix_data).mark_rect(cornerRadius=8, stroke="#ffffff", strokeWidth=4).encode(
        x=alt.X(
            "gravite:N",
            title="Gravité réelle du feu observé",
            scale=alt.Scale(paddingInner=0.08),
            axis=alt.Axis(
                labelAngle=0,
                labelFontSize=15,
                titleFontSize=16,
                labelFontWeight="bold",
                titleFontWeight="bold",
                labelLimit=0,
                labelPadding=12,
            ),
        ),
        y=alt.Y(
            "vigilance:N",
            title=None,
            sort="-y",
            scale=alt.Scale(paddingInner=0.08),
            axis=alt.Axis(
                labelAngle=0,
                labelFontSize=15,
                labelFontWeight="bold",
                labelLimit=0,
                labelPadding=24,
            ),
        ),
        color=alt.Color("nb:Q", scale=alt.Scale(scheme="blues"), legend=None),
        tooltip=[
            alt.Tooltip("vigilance:N", title="Vigilance"),
            alt.Tooltip("gravite:N", title="Gravité"),
            alt.Tooltip("title_line:N", title="Verdict"),
            alt.Tooltip("sub_line:N", title="Détail"),
            alt.Tooltip("nb:Q", title="Nombre de cas"),
        ],
    )

    t1 = alt.Chart(matrix_data).mark_text(
        dy=-11,
        fontSize=17,
        fontWeight="bold",
    ).encode(
        x=alt.X("gravite:N"),
        y=alt.Y("vigilance:N", sort="-y"),
        text=alt.Text("title_line:N"),
        color=alt.condition(alt.datum.nb > 100, alt.value("#ffffff"), alt.value("#0f172a")),
    )

    t2 = alt.Chart(matrix_data).mark_text(
        dy=14,
        fontSize=14,
        fontWeight="bold",
    ).encode(
        x=alt.X("gravite:N"),
        y=alt.Y("vigilance:N", sort="-y"),
        text=alt.Text("sub_line:N"),
        color=alt.condition(alt.datum.nb > 100, alt.value("#e2e8f0"), alt.value("#334155")),
    )

    chart = (base + t1 + t2).properties(
        title=alt.TitleParams(
            text="Matrice de décision : Météo des forêts face à la gravité réelle",
            subtitle="Croisement de la prévision quotidienne avec la taille réelle des feux (4 feux majeurs ratés)",
            fontSize=17,
            fontWeight="bold",
        ),
        width=alt.Step(270),
        height=alt.Step(105),
    )

    return _apply_typography(chart)


def build_massifs_chart(df: pd.DataFrame) -> alt.Chart:
    """Build horizontal stacked bar chart of burned surface by massif and WUI."""
    chart = alt.Chart(df).mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, height=28).encode(
        y=alt.Y(
            "zone_massif:N",
            title=None,
            sort="-x",
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=14,
                labelFontWeight="bold",
                labelPadding=16,
            ),
        ),
        x=alt.X(
            "surface_brulee_totale_ha:Q",
            title="Surface totale brûlée (ha)",
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=14,
                titleFontSize=16,
                labelFontWeight="bold",
            ),
        ),
        color=alt.Color(
            "statut_wui:N",
            title="Interface WUI",
            scale=alt.Scale(scheme="tableau10"),
        ),
        tooltip=[
            alt.Tooltip("zone_massif:N", title="Massif"),
            alt.Tooltip("statut_wui:N", title="Statut WUI"),
            alt.Tooltip("total_feux:Q", title="Nombre de feux"),
            alt.Tooltip("surface_brulee_totale_ha:Q", title="Surface (ha)"),
            alt.Tooltip("part_surface_pct:Q", title="Part départementale (%)"),
        ],
    ).properties(
        title=alt.TitleParams(
            text="Répartition spatiale : concentration majeure en Entre-deux-Mers et Haute-Gironde",
            subtitle="Surfaces totales brûlées (ha) selon l'exposition forêt-habitat",
            fontSize=16,
            fontWeight="bold",
        ),
        height=alt.Step(55),
    )

    return _apply_typography(chart)


def build_top_communes_chart(df_ranking: pd.DataFrame, top_n: int = 10) -> alt.Chart:
    """Build horizontal bar chart of top vulnerable communes with large typography."""
    df_top = df_ranking.head(top_n).copy()
    chart = alt.Chart(df_top).mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, height=22).encode(
        y=alt.Y(
            "nom_commune:N",
            title=None,
            sort="-x",
            axis=alt.Axis(
                labelAngle=0,
                labelFontSize=14,
                labelFontWeight="bold",
                labelLimit=0,
                labelPadding=16,
            ),
        ),
        x=alt.X(
            "surface_totale_ha:Q",
            title="Surface brûlée (ha)",
            axis=alt.Axis(
                labelAngle=0,
                labelFontSize=14,
                titleFontSize=16,
                labelFontWeight="bold",
                labelLimit=0,
            ),
        ),
        color=alt.Color("zone_massif:N", title="Massif", scale=alt.Scale(scheme="category10")),
        tooltip=[
            alt.Tooltip("nom_commune:N", title="Commune"),
            alt.Tooltip("zone_massif:N", title="Massif"),
            alt.Tooltip("surface_totale_ha:Q", title="Surface (ha)"),
            alt.Tooltip("total_feux:Q", title="Nombre de feux"),
            alt.Tooltip("part_surface_departementale_pct:Q", title="Part dép. (%)"),
        ],
    ).properties(
        title=alt.TitleParams(
            text="Top 10 Communes : hyper-concentration des dégâts",
            subtitle="Classement par surface totale détruite (ha)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=alt.Step(36),
    )

    return _apply_typography(chart)


def build_horaires_chart(df: pd.DataFrame) -> alt.Chart:
    """Build horizontal bar chart of fire concentration across shift hours with large text."""
    base = alt.Chart(df).encode(
        y=alt.Y(
            "tranche_horaire:N",
            title=None,
            sort="-x",
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=14,
                labelFontWeight="bold",
                labelPadding=16,
            ),
        ),
    )

    bars = base.mark_bar(height=28, cornerRadiusTopRight=4, cornerRadiusBottomRight=4).encode(
        x=alt.X(
            "surface_totale_ha:Q",
            title="Surface totale brûlée (ha)",
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=14,
                titleFontSize=16,
                labelFontWeight="bold",
            ),
        ),
        color=alt.condition(
            alt.datum.tranche_horaire == "14h - 18h UTC (Pic thermique)",
            alt.value("#e11d48"),
            alt.value("#0284c7"),
        ),
        tooltip=[
            alt.Tooltip("tranche_horaire:N", title="Plage"),
            alt.Tooltip("nb_feux:Q", title="Feux"),
            alt.Tooltip("part_feux_pct:Q", title="Part feux (%)"),
            alt.Tooltip("surface_totale_ha:Q", title="Surface (ha)"),
            alt.Tooltip("part_surface_pct:Q", title="Part surface (%)"),
            alt.Tooltip("temp_max_moyenne_c:Q", title="Temp max (°C)"),
        ],
    )

    text = base.mark_text(
        align="left",
        baseline="middle",
        dx=12,
        fontSize=15,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("surface_totale_ha:Q"),
        text=alt.Text("surface_totale_ha:Q", format=".1f"),
    )

    chart = (bars + text).properties(
        title=alt.TitleParams(
            text="Pic thermique (14h-18h UTC) : 59,1 % des surfaces détruites",
            subtitle="Surfaces brûlées par vacation opérationnelle (rouge = créneau critique à renforcer)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=alt.Step(55),
    )

    return _apply_typography(chart)


def build_mensuel_chart(df_mensuel: pd.DataFrame) -> alt.Chart:
    """Build monthly bar chart of fire severity across summer campaign with large typography."""
    base = alt.Chart(df_mensuel)

    bars = base.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=64).encode(
        x=alt.X(
            "mois_fr:N",
            title="Mois de la campagne estivale 2025",
            sort=["Juin", "Juillet", "Août", "Septembre"],
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=15,
                titleFontSize=16,
                labelFontWeight="bold",
                titleFontWeight="bold",
                labelPadding=12,
            ),
        ),
        y=alt.Y(
            "surface_totale_brulee_ha:Q",
            title="Surface brûlée (ha)",
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=14,
                titleFontSize=16,
                labelFontWeight="bold",
            ),
        ),
        color=alt.condition(
            alt.datum.mois_fr == "Août",
            alt.value("#e11d48"),
            alt.value("#0284c7"),
        ),
        tooltip=[
            alt.Tooltip("mois_fr:N", title="Mois"),
            alt.Tooltip("nb_feux:Q", title="Nombre de feux"),
            alt.Tooltip("surface_totale_brulee_ha:Q", title="Surface totale (ha)"),
            alt.Tooltip("surface_foret_perdue_ha:Q", title="Forêt détruite (ha)"),
            alt.Tooltip("part_surface_estivale_pct:Q", title="Part estivale (%)"),
        ],
    )

    labels = base.mark_text(
        dy=-14,
        fontSize=16,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("mois_fr:N", sort=["Juin", "Juillet", "Août", "Septembre"]),
        y=alt.Y("surface_totale_brulee_ha:Q"),
        text=alt.Text("surface_totale_brulee_ha:Q", format=".1f"),
    )

    chart = (bars + labels).properties(
        title=alt.TitleParams(
            text="Dynamique saisonnière 2025 : concentration extrême sur le mois d'août",
            subtitle="Surfaces brûlées (ha) par mois estival (rouge = pic critique avec 60,1 % de la surface détruite)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=340,
    )

    return _apply_typography(chart)


def build_bilan_chart(df_bilan: pd.DataFrame) -> alt.Chart:
    """Build comparison chart of fires and burned forest with large typography."""
    bars = alt.Chart(df_bilan).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=64).encode(
        x=alt.X(
            "annee:O",
            title="Campagne estivale",
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=15,
                titleFontSize=16,
                labelFontWeight="bold",
                titleFontWeight="bold",
                labelPadding=12,
            ),
        ),
        y=alt.Y(
            "surface_totale_brulee_ha:Q",
            title=None,
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=14,
                labelFontWeight="bold",
            ),
        ),
        color=alt.condition(
            alt.datum.annee == 2025,
            alt.value("#e11d48"),
            alt.value("#0284c7"),
        ),
        tooltip=[
            alt.Tooltip("annee:O", title="Année"),
            alt.Tooltip("nb_feux:Q", title="Feux"),
            alt.Tooltip("surface_totale_brulee_ha:Q", title="Surface totale (ha)"),
            alt.Tooltip("surface_foret_perdue_ha:Q", title="Forêt détruite (ha)"),
        ],
    )

    labels = alt.Chart(df_bilan).mark_text(
        dy=-14,
        fontSize=16,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("annee:O"),
        y=alt.Y("surface_totale_brulee_ha:Q"),
        text=alt.Text("surface_totale_brulee_ha:Q", format=".1f"),
    )

    chart = (bars + labels).properties(
        title=alt.TitleParams(
            text="Trajectoire pluriannuelle officielle : variabilité des saisons 2024 et 2025",
            subtitle="Surfaces totales brûlées (ha) par campagne estivale (ère officielle Météo des forêts)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=320,
    )

    return _apply_typography(chart)
