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
        offset=16,
        subtitleFontSize=13,
        subtitleColor="#475569",
        subtitlePadding=6,
    ).configure_view(
        strokeWidth=0,
    ).properties(
        padding={"top": 24, "bottom": 12, "left": 10, "right": 24},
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
            alt.datum.tranche_horaire == "16h - 20h (Pic thermique)",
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

    pic_rows = df[df["tranche_horaire"].str.contains("Pic thermique")]
    pic_pct = float(pic_rows["part_surface_pct"].iloc[0]) if not pic_rows.empty else 0.0
    pic_pct_str = f"{pic_pct:.1f}".replace(".", ",")

    chart = (bars + text).properties(
        title=alt.TitleParams(
            text=f"Pic thermique (16h-20h heure française) : {pic_pct_str} % des surfaces détruites",
            subtitle="Surfaces brûlées par tranche horaire d'été (rouge = créneau critique, garde 12h-20h = 98,8 %)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=alt.Step(55),
    )

    return _apply_typography(chart)


def build_mensuel_chart(df_mensuel: pd.DataFrame) -> alt.Chart:
    """Build monthly bar chart of fire severity across summer seasons with dynamic peak."""
    peak_idx = df_mensuel["surface_totale_brulee_ha"].idxmax()
    peak_mois = str(df_mensuel.loc[peak_idx, "mois_fr"])
    peak_pct = float(df_mensuel.loc[peak_idx, "part_surface_estivale_pct"])
    peak_pct_str = f"{peak_pct:.1f}".replace(".", ",")

    base = alt.Chart(df_mensuel)

    bars = base.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=64).encode(
        x=alt.X(
            "mois_fr:N",
            title="Mois estival (2016-2025)",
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
            alt.datum.mois_fr == peak_mois,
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
        fontSize=15,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("mois_fr:N", sort=["Juin", "Juillet", "Août", "Septembre"]),
        y=alt.Y("surface_totale_brulee_ha:Q"),
        text=alt.Text("surface_totale_brulee_ha:Q", format=".1f"),
    )

    chart = (bars + labels).properties(
        title=alt.TitleParams(
            text=f"Dynamique estivale (2016-2025) : pic majeur en {peak_mois.lower()} ({peak_pct_str} %)",
            subtitle=f"Surfaces brûlées (ha) par mois d'été (rouge = mois le plus destructeur avec {peak_pct_str} % de la surface)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=340,
    )

    return _apply_typography(chart)


def build_bilan_chart(df_bilan: pd.DataFrame) -> alt.Chart:
    """Build 10-year comparison chart of burned forest area with high legibility."""
    bars = alt.Chart(df_bilan).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=36).encode(
        x=alt.X(
            "annee:O",
            title="Année",
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=0,
                labelFontSize=14,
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
                labelFontWeight="bold",
            ),
        ),
        color=alt.condition(
            alt.datum.annee == 2022,
            alt.value("#e11d48"),
            alt.value("#0284c7"),
        ),
        tooltip=[
            alt.Tooltip("annee:O", title="Année"),
            alt.Tooltip("nb_feux:Q", title="Feux de forêt"),
            alt.Tooltip("surface_totale_brulee_ha:Q", title="Surface totale (ha)", format=",.1f"),
            alt.Tooltip("surface_foret_perdue_ha:Q", title="Forêt détruite (ha)", format=",.1f"),
        ],
    )

    labels = alt.Chart(df_bilan).mark_text(
        dy=-12,
        fontSize=13,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("annee:O"),
        y=alt.Y("surface_totale_brulee_ha:Q"),
        text=alt.Text("surface_totale_brulee_ha:Q", format=".0f"),
    )

    chart = (bars + labels).properties(
        title=alt.TitleParams(
            text="Trajectoire 10 ans (2016-2025) : surfaces brûlées en Gironde",
            subtitle="Surfaces totales brûlées (ha) par année (crise 2022 mise en évidence en rouge)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=340,
    )

    return _apply_typography(chart)


def build_copernicus_validation_chart(df_val: pd.DataFrame) -> alt.Chart:
    """Build boxplot/bar summary of Copernicus FWI distribution by Météo des forêts level."""
    summary = (
        df_val.groupby(["niveau_mdf", "libelle_mdf"], as_index=False)
        .agg(
            fwi_median=("copernicus_fwi", "median"),
            fwi_mean=("copernicus_fwi", "mean"),
            jours=("date_jour", "count"),
            feux_sup_5ha=("nb_feux_sup_5ha", "sum"),
        )
        .sort_values("niveau_mdf")
    )

    bars = alt.Chart(summary).mark_bar(size=54, cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
        x=alt.X(
            "libelle_mdf:N",
            sort=["Vert", "Jaune", "Orange", "Rouge"],
            title="Niveau Météo des forêts (2024-2025)",
        ),
        y=alt.Y("fwi_median:Q", title="Score FWI Copernicus médian"),
        color=alt.Color(
            "libelle_mdf:N",
            scale=alt.Scale(
                domain=["Vert", "Jaune", "Orange", "Rouge"],
                range=["#16a34a", "#f59e0b", "#ea580c", "#dc2626"],
            ),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("libelle_mdf:N", title="Vigilance MDF"),
            alt.Tooltip("jours:Q", title="Jours d'été"),
            alt.Tooltip("fwi_median:Q", title="FWI médian", format=".2f"),
            alt.Tooltip("fwi_mean:Q", title="FWI moyen", format=".2f"),
            alt.Tooltip("feux_sup_5ha:Q", title="Feux > 5 ha"),
        ],
    )

    labels = alt.Chart(summary).mark_text(
        dy=-12,
        fontSize=15,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("libelle_mdf:N", sort=["Vert", "Jaune", "Orange", "Rouge"]),
        y=alt.Y("fwi_median:Q"),
        text=alt.Text("fwi_median:Q", format=".1f"),
    )

    chart = (bars + labels).properties(
        title=alt.TitleParams(
            text="Validation croisée (2024-2025) : FWI Copernicus médian par niveau Météo des forêts",
            subtitle="Corrélation r = 0,720 sur 240 jours d'été communs (météo Tmax r = 0,995 face aux 31 stations)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=320,
    )
    return _apply_typography(chart)


def build_vigilance_10y_chart(df_10y: pd.DataFrame) -> alt.Chart:
    """Build 10-summer chart showing total summer fires and major fires > 5 ha (2016-2025)."""
    bars = alt.Chart(df_10y).mark_bar(size=34, cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#0284c7").encode(
        x=alt.X("annee:O", title="Été (juin à septembre)"),
        y=alt.Y("total_feux_estivaux:Q", title="Feux de forêt estivaux"),
        tooltip=[
            alt.Tooltip("annee:O", title="Année"),
            alt.Tooltip("total_feux_estivaux:Q", title="Feux d'été"),
            alt.Tooltip("feux_majeurs_sup_5ha:Q", title="Feux > 5 ha"),
            alt.Tooltip("feux_sup_5ha_non_anticipes:Q", title="Ratés (FWI < High)"),
            alt.Tooltip("jours_fwi_high_plus:Q", title="Jours FWI High+"),
            alt.Tooltip("taux_fausses_alertes_pct:Q", title="Fausses alertes (%)"),
        ],
    )

    labels = alt.Chart(df_10y).mark_text(
        dy=-10,
        fontSize=13,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("annee:O"),
        y=alt.Y("total_feux_estivaux:Q"),
        text=alt.Text("total_feux_estivaux:Q"),
    )

    chart = (bars + labels).properties(
        title=alt.TitleParams(
            text="Bruit inter-annuel sur 10 étés (2016-2025) : feux de forêt estivaux en Gironde",
            subtitle="Moyenne 100,3 ± 55,0 feux/été (médiane 101,0) et 39 feux > 5 ha (seulement 2 ratés sous FWI High+)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=320,
    )
    return _apply_typography(chart)


def build_semaine_weekend_chart(df_wk: pd.DataFrame) -> alt.Chart:
    """Build weekday vs weekend comparison chart (daily ignition rate & burned area share)."""
    bars = alt.Chart(df_wk).mark_bar(size=64, cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
        x=alt.X("periode_semaine:N", title="Période de la semaine (2016-2025)"),
        y=alt.Y("feux_par_jour:Q", title="Feux moyens par jour calendaire", scale=alt.Scale(domain=[0, 0.5])),
        color=alt.Color(
            "periode_semaine:N",
            scale=alt.Scale(
                domain=["Semaine (Lun-Ven)", "Week-end (Sam-Dim)"],
                range=["#0284c7", "#f59e0b"],
            ),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("periode_semaine:N", title="Période"),
            alt.Tooltip("nb_feux:Q", title="Nombre de feux"),
            alt.Tooltip("part_feux_pct:Q", title="Part des feux (%)"),
            alt.Tooltip("feux_par_jour:Q", title="Feux / jour", format=".3f"),
            alt.Tooltip("surface_totale_ha:Q", title="Surface brûlée (ha)", format=",.1f"),
            alt.Tooltip("part_surface_pct:Q", title="Part de surface (%)"),
        ],
    )

    labels = alt.Chart(df_wk).mark_text(
        dy=-12,
        fontSize=15,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("periode_semaine:N"),
        y=alt.Y("feux_par_jour:Q"),
        text=alt.Text("feux_par_jour:Q", format=".3f"),
    )

    chart = (bars + labels).properties(
        title=alt.TitleParams(
            text="Semaine contre week-end (2016-2025) : fréquence quotidienne identique",
            subtitle="0,380 feu/jour en semaine vs 0,373 le week-end ; 97,32 % des surfaces brûlées ont démarré en semaine",
            fontSize=16,
            fontWeight="bold",
        ),
        height=310,
    )
    return _apply_typography(chart)


def build_roi_cashflow_chart(df_cashflow: pd.DataFrame) -> alt.Chart:
    """Build 3-year cumulative net cashflow chart (2027-2029) showing Year 2 payback."""
    min_val = min(float(df_cashflow["cumul_net_eur"].min()), 0.0)
    max_val = max(float(df_cashflow["cumul_net_eur"].max()), 0.0)
    pad_low = min_val - max(abs(min_val) * 0.65, 3500.0)
    pad_high = max_val + max(abs(max_val) * 0.2, 3500.0)

    bars = alt.Chart(df_cashflow).mark_bar(size=60, cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
        x=alt.X("annee:O", title="Horizon budgétaire (2027-2029)"),
        y=alt.Y(
            "cumul_net_eur:Q",
            title="Solde net cumulé (EUR)",
            scale=alt.Scale(domain=[pad_low, pad_high]),
        ),
        color=alt.condition(
            alt.datum.cumul_net_eur >= 0,
            alt.value("#16a34a"),
            alt.value("#e11d48"),
        ),
        tooltip=[
            alt.Tooltip("annee:O", title="Année"),
            alt.Tooltip("cout_eur:Q", title="Coût (EUR)", format=",.0f"),
            alt.Tooltip("benefice_eur:Q", title="Bénéfice (EUR)", format=",.0f"),
            alt.Tooltip("net_annuel_eur:Q", title="Net annuel (EUR)", format=",.0f"),
            alt.Tooltip("cumul_net_eur:Q", title="Cumul net (EUR)", format=",.0f"),
        ],
    )

    zero_rule = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(
        color="#0f172a", strokeDash=[6, 4], strokeWidth=2
    ).encode(y="y:Q")

    labels_pos = (
        alt.Chart(df_cashflow)
        .transform_filter(alt.datum.cumul_net_eur >= 0)
        .mark_text(dy=-12, fontSize=15, fontWeight="bold", color="#0f172a")
        .encode(
            x=alt.X("annee:O"),
            y=alt.Y("cumul_net_eur:Q"),
            text=alt.Text("cumul_net_eur:Q", format="+,.0f"),
        )
    )

    labels_neg = (
        alt.Chart(df_cashflow)
        .transform_filter(alt.datum.cumul_net_eur < 0)
        .mark_text(dy=16, fontSize=15, fontWeight="bold", color="#9f1239")
        .encode(
            x=alt.X("annee:O"),
            y=alt.Y("cumul_net_eur:Q"),
            text=alt.Text("cumul_net_eur:Q", format="+,.0f"),
        )
    )

    chart = (bars + zero_rule + labels_pos + labels_neg).properties(
        title=alt.TitleParams(
            text="Échéancier financier cumulé sur 3 ans (EUR)",
            subtitle="Passage au-dessus du point mort (0 EUR) dès l'année 2 en scénario Central",
            fontSize=16,
            fontWeight="bold",
        ),
        height=340,
    )
    return _apply_typography(chart)


def build_avant_apres_fwi_chart(
    baseline_fa_days_yr: float,
    chosen_fa_days_yr: float,
    fwi_threshold: int,
    missed_pct: float,
) -> alt.Chart:
    """Build Before vs After false-alert comparison chart reacting live to the FWI slider."""
    reduction_pct = (
        round((baseline_fa_days_yr - chosen_fa_days_yr) / baseline_fa_days_yr * 100.0, 1)
        if baseline_fa_days_yr > 0
        else 0.0
    )
    after_label = f"APRÈS (FWI >= {fwi_threshold})"
    after_color = "#0284c7" if missed_pct <= 15.0 else "#f59e0b"

    df_ba = pd.DataFrame(
        [
            {"etape": "AVANT (Jaune / FWI >= 15)", "jours_fa_an": round(baseline_fa_days_yr, 1)},
            {"etape": after_label, "jours_fa_an": round(chosen_fa_days_yr, 1)},
        ]
    )

    y_max = max(baseline_fa_days_yr * 1.28, 10.0)
    bars = alt.Chart(df_ba).mark_bar(size=64, cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
        x=alt.X(
            "etape:N",
            title="Comparatif 10 étés (2016-2025)",
            sort=["AVANT (Jaune / FWI >= 15)", after_label],
            axis=alt.Axis(labelAngle=0, labelLimit=0),
        ),
        y=alt.Y(
            "jours_fa_an:Q",
            title="Jours de fausses alertes / été",
            scale=alt.Scale(domain=[0, y_max]),
        ),
        color=alt.Color(
            "etape:N",
            scale=alt.Scale(
                domain=["AVANT (Jaune / FWI >= 15)", after_label],
                range=["#e11d48", after_color],
            ),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("etape:N", title="Configuration"),
            alt.Tooltip("jours_fa_an:Q", title="Fausses alertes (j/été)", format=".1f"),
        ],
    )

    labels = alt.Chart(df_ba).mark_text(
        dy=-12,
        fontSize=15,
        fontWeight="bold",
        color="#0f172a",
    ).encode(
        x=alt.X("etape:N", sort=["AVANT (Jaune / FWI >= 15)", after_label]),
        y=alt.Y("jours_fa_an:Q"),
        text=alt.Text("jours_fa_an:Q", format=".1f"),
    )

    chart = (bars + labels).properties(
        title=alt.TitleParams(
            text=f"Avant vs Après : -{reduction_pct:.0f} % de fausses alertes par été",
            subtitle=f"Gros feux non anticipés : {missed_pct:.1f} % (cible sécurité <= 15 %)",
            fontSize=16,
            fontWeight="bold",
        ),
        height=340,
    )
    return _apply_typography(chart)


def build_avant_apres_annual_chart(
    df_fwi_sim: pd.DataFrame,
    fwi_threshold: int,
    missed_pct: float,
) -> alt.Chart:
    """Build 10-year grouped Before vs After false-alert chart (2016-2025) reacting to FWI slider."""
    after_label = f"APRÈS (FWI >= {fwi_threshold})"
    after_color = "#0284c7" if missed_pct <= 15.0 else "#f59e0b"
    before_label = "AVANT (Jaune / FWI >= 15)"

    rows = []
    for annee, grp in df_fwi_sim.groupby("annee"):
        fa_before = int(((grp["fwi"] >= 15.0) & (grp["nb_feux"] == 0)).sum())
        fa_after = int(((grp["fwi"] >= fwi_threshold) & (grp["nb_feux"] == 0)).sum())
        red_pct = round((fa_before - fa_after) / fa_before * 100.0, 0) if fa_before > 0 else 0.0
        red_label = f"-{int(red_pct)}%"
        rows.append(
            {
                "annee": int(annee),
                "etape": before_label,
                "jours_fa": fa_before,
                "variation": red_label,
                "label_in": str(fa_before),
                "label_after": "",
            }
        )
        rows.append(
            {
                "annee": int(annee),
                "etape": after_label,
                "jours_fa": fa_after,
                "variation": red_label,
                "label_in": "",
                "label_after": red_label,
            }
        )

    df_yr = pd.DataFrame(rows)
    y_max = max(float(df_yr["jours_fa"].max()) * 1.22, 10.0) if not df_yr.empty else 50.0

    bars = (
        alt.Chart(df_yr)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("annee:O", title="Été (2016-2025)", axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("etape:N", sort=[before_label, after_label]),
            y=alt.Y(
                "jours_fa:Q",
                title="Jours de fausses alertes",
                scale=alt.Scale(domain=[0, y_max]),
            ),
            color=alt.Color(
                "etape:N",
                title=None,
                scale=alt.Scale(
                    domain=[before_label, after_label],
                    range=["#e11d48", after_color],
                ),
                legend=alt.Legend(orient="top", direction="horizontal", labelFontSize=13, labelLimit=0),
            ),
            tooltip=[
                alt.Tooltip("annee:O", title="Année"),
                alt.Tooltip("etape:N", title="Configuration"),
                alt.Tooltip("jours_fa:Q", title="Jours de fausses alertes"),
                alt.Tooltip("variation:N", title="Baisse fausses alertes"),
            ],
        )
    )

    labels_red_white = (
        alt.Chart(df_yr)
        .transform_filter(alt.datum.label_in != "")
        .mark_text(dy=14, fontSize=12, fontWeight="bold", color="#ffffff")
        .encode(
            x=alt.X("annee:O"),
            xOffset=alt.XOffset("etape:N", sort=[before_label, after_label]),
            y=alt.Y("jours_fa:Q"),
            text=alt.Text("label_in:N"),
        )
    )

    labels_blue_pct = (
        alt.Chart(df_yr)
        .transform_filter(alt.datum.label_after != "")
        .mark_text(dy=-8, fontSize=11.5, fontWeight="bold", color=after_color)
        .encode(
            x=alt.X("annee:O"),
            xOffset=alt.XOffset("etape:N", sort=[before_label, after_label]),
            y=alt.Y("jours_fa:Q"),
            text=alt.Text("label_after:N"),
        )
    )

    chart = (bars + labels_red_white + labels_blue_pct).properties(
        title=alt.TitleParams(
            text=f"Détail année par année (2016-2025) : Avant vs Après (FWI >= {fwi_threshold})",
            subtitle="Jours de fausses alertes (en blanc dans la barre rouge) et baisse en % au-dessus de la barre bleue",
            fontSize=15,
            fontWeight="bold",
        ),
        height=330,
    )
    return _apply_typography(chart)
