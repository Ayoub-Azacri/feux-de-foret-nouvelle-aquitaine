"""Tab 5: Provisional ROI, Payback & Sensitivity Simulator (2027-2029)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dataviz.components.charts import build_roi_cashflow_chart
from src.analytics.compute_roi_scenarios import evaluate_scenario

OFFICIAL_SCENARIOS = {
    "Prudent": {
        "initial_cost": 8000.0,
        "recurring_cost": 3000.0,
        "hidden_cost": 1500.0,
        "truck_days_full": 20.0,
        "cost_per_truck_day": 280.64,
        "year1_ramp": 0.50,
    },
    "Central": {
        "initial_cost": 6000.0,
        "recurring_cost": 2500.0,
        "hidden_cost": 1000.0,
        "truck_days_full": 40.0,
        "cost_per_truck_day": 368.00,
        "year1_ramp": 0.50,
    },
    "Optimiste": {
        "initial_cost": 4500.0,
        "recurring_cost": 2000.0,
        "hidden_cost": 700.0,
        "truck_days_full": 60.0,
        "cost_per_truck_day": 368.00,
        "year1_ramp": 0.75,
    },
}


def _format_payback(payback_year: int | None) -> str:
    """Format payback year into readable French label."""
    if payback_year is None:
        return "> 3 ans"
    return f"Année {payback_year} ({2026 + payback_year})"


def render_tab_roi() -> None:
    """Render Tab 5: Interactive 3-year provisional ROI and breakeven sensitivity."""
    st.subheader("Chiffrage financier et rentabilité de la recommandation prioritaire (2027-2029)")
    st.markdown(
        "Simulation du **Rang 1 (correcteur local `FWI >= 30` + vent/humidité + gardes `12h-20h`)** "
        "sur 3 ans (`2027-2029`), directement reliée à `src/analytics/compute_roi_scenarios.py` et `kpi/04_classement_et_roi.md`."
    )

    selected_name = st.radio(
        "Scénario de référence :",
        options=list(OFFICIAL_SCENARIOS.keys()),
        index=1,
        horizontal=True,
    )
    base = OFFICIAL_SCENARIOS[selected_name]

    col_s1, col_s2 = st.columns(2)
    truck_days = col_s1.slider(
        "Journées-camions évitées par an en rythme de croisière (hypothèse critique : 17,93)",
        min_value=10,
        max_value=80,
        value=int(base["truck_days_full"]),
        step=2,
    )
    cost_per_day = col_s2.slider(
        "Coût d'une journée-camion SPV (plancher légal : 280,64 EUR ; mixte : 368 EUR)",
        min_value=280.0,
        max_value=450.0,
        value=float(base["cost_per_truck_day"]),
        step=4.0,
    )

    res = evaluate_scenario(
        initial_cost=base["initial_cost"],
        recurring_cost=base["recurring_cost"],
        hidden_cost=base["hidden_cost"],
        truck_days_full=float(truck_days),
        cost_per_truck_day=float(cost_per_day),
        year1_ramp=base["year1_ramp"],
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Coût total (3 ans)", f"{res['total_cost']:,.0f} EUR".replace(",", " "), "Init + récurrent + caché")
    m2.metric("Bénéfice cumulé (3 ans)", f"{res['total_benefit']:,.0f} EUR".replace(",", " "), f"{truck_days} camions-j/an")
    m3.metric(
        "Solde net & ROI (3 ans)",
        f"{res['roi_pct']:+.1f} %",
        f"{res['net_3y']:+,.0f} EUR".replace(",", " "),
    )
    m4.metric("Délai de retour (Payback)", _format_payback(res["payback_year"]), "Seuil critique : 17,93 j/an")

    st.markdown("---")
    df_cf = pd.DataFrame(
        [
            {
                "annee": y["year"],
                "cout_eur": y["cost"],
                "benefice_eur": y["benefit"],
                "net_annuel_eur": y["net"],
                "cumul_net_eur": y["cumulative"],
            }
            for y in res["schedule"]
        ]
    )
    st.altair_chart(build_roi_cashflow_chart(df_cf), width="stretch")

    st.markdown("---")
    c_left, c_right = st.columns([1.45, 1])
    with c_left:
        st.markdown("### Synthèse des 3 scénarios officiels")
        rows = []
        for name, params in OFFICIAL_SCENARIOS.items():
            r = evaluate_scenario(**params)
            rows.append(
                {
                    "Scénario": name,
                    "Coût 3 ans (EUR)": f"{r['total_cost']:,.0f}".replace(",", " "),
                    "Bénéfice 3 ans (EUR)": f"{r['total_benefit']:,.0f}".replace(",", " "),
                    "Net (EUR)": f"{r['net_3y']:+,.0f}".replace(",", " "),
                    "ROI (%)": f"{r['roi_pct']:+.1f} %",
                    "Payback": _format_payback(r["payback_year"]),
                }
            )
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

    with c_right:
        st.markdown("### Hypothèse critique et marge de sécurité")
        st.success(
            "**Point mort (`ROI = 0 %`) :** le projet reste rentable dès que le filtre local évite au moins "
            "**`17,93` journées-camions par an** (soit `-55,2 %` sous l'hypothèse centrale de `40` journées-camions/an).\n\n"
            "Même au plancher légal strict de `280,64 EUR/jour` (`8,77 EUR/h`, arrêté ministériel SPV), "
            "le plafond empirique de gains atteint `56 128 EUR/an` (`73 600 EUR/an` en équipage mixte)."
        )
