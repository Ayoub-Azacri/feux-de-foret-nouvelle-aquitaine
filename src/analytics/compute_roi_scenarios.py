"""Compute empirical DuckDB benefit ceiling, 3-year ROI schedule, and sensitivity.

Read-only analytics script for the SDIS 33 DuckDB warehouse
(`feux_foret_nouvelle_aquitaine.duckdb`) supporting Issue #69.
"""

from pathlib import Path
import duckdb


DB_PATH = Path(__file__).resolve().parents[2] / "feux_foret_nouvelle_aquitaine.duckdb"
SPV_LEGAL_FLOOR_EUR_PER_HOUR = 8.77
SPV_MIXED_CREW_EUR_PER_HOUR = 11.50
CREW_SIZE = 4
SHIFT_HOURS = 8
TRUCKS_PER_ALERT_DAY = 10


def query_empirical_ceiling(con: duckdb.DuckDBPyConnection) -> dict:
    """Compute annual false-alert ceiling on the common BDIFF x MDF overlap."""
    query = """
    WITH alert_days AS (
        SELECT d.annee, d.date_jour, MAX(m.niveau_danger_mdf) AS max_mdf
        FROM gold.dim_meteo m
        JOIN gold.dim_calendrier d ON m.date_jour = d.date_jour
        WHERE d.est_ete = TRUE
          AND d.annee IN (
              SELECT DISTINCT EXTRACT(YEAR FROM date_jour)::INTEGER FROM gold.fait_feux
          )
        GROUP BY d.annee, d.date_jour
    ),
    fires_over_1ha AS (
        SELECT date_jour, COUNT(*) FILTER (WHERE surface_brulee_ha > 1.0) AS nb_sup_1ha
        FROM gold.fait_feux
        GROUP BY date_jour
    )
    SELECT
        COUNT(DISTINCT a.annee) AS n_summers,
        COUNT(*) FILTER (WHERE a.max_mdf >= 3 AND COALESCE(f.nb_sup_1ha, 0) = 0) AS orange_false,
        COUNT(*) FILTER (WHERE a.max_mdf >= 2 AND COALESCE(f.nb_sup_1ha, 0) = 0) AS jaune_false
    FROM alert_days a
    LEFT JOIN fires_over_1ha f ON a.date_jour = f.date_jour
    """
    n_summers, orange_false, jaune_false = con.sql(query).fetchall()[0]
    jaune_false_per_yr = jaune_false / n_summers
    truck_day_floor = CREW_SIZE * SHIFT_HOURS * SPV_LEGAL_FLOOR_EUR_PER_HOUR
    truck_day_mixed = CREW_SIZE * SHIFT_HOURS * SPV_MIXED_CREW_EUR_PER_HOUR
    return {
        "n_summers": n_summers,
        "orange_false_per_yr": orange_false / n_summers,
        "jaune_false_per_yr": jaune_false_per_yr,
        "truck_day_floor": truck_day_floor,
        "truck_day_mixed": truck_day_mixed,
        "ceiling_mixed_eur_yr": jaune_false_per_yr * TRUCKS_PER_ALERT_DAY * truck_day_mixed,
        "ceiling_floor_eur_yr": jaune_false_per_yr * TRUCKS_PER_ALERT_DAY * truck_day_floor,
    }


def evaluate_scenario(
    initial_cost: float,
    recurring_cost: float,
    hidden_cost: float,
    truck_days_full: float,
    cost_per_truck_day: float,
    year1_ramp: float,
) -> dict:
    """Compute 3-year cashflow schedule, cumulative net, ROI, and payback year."""
    annual_opex = recurring_cost + hidden_cost
    full_benefit = truck_days_full * cost_per_truck_day
    costs = [initial_cost + annual_opex, annual_opex, annual_opex]
    benefits = [full_benefit * year1_ramp, full_benefit, full_benefit]

    schedule = []
    cumulative = 0.0
    payback_year = None
    for idx, (c, b) in enumerate(zip(costs, benefits), start=1):
        net = b - c
        cumulative += net
        if payback_year is None and cumulative >= 0:
            payback_year = idx
        schedule.append(
            {
                "year": 2026 + idx,
                "cost": round(c, 2),
                "benefit": round(b, 2),
                "net": round(net, 2),
                "cumulative": round(cumulative, 2),
            }
        )

    total_cost = sum(costs)
    total_benefit = sum(benefits)
    roi_pct = (total_benefit - total_cost) / total_cost * 100.0
    return {
        "total_cost": round(total_cost, 2),
        "total_benefit": round(total_benefit, 2),
        "net_3y": round(total_benefit - total_cost, 2),
        "roi_pct": round(roi_pct, 1),
        "payback_year": payback_year,
        "schedule": schedule,
    }


def compute_breakeven_sensitivity() -> list[dict]:
    """Vary one parameter at a time from Central to find ROI = 0% thresholds."""
    initial = 6000.0
    annual_opex = 3500.0
    truck_days = 40.0
    rate = 368.0
    total_cost = initial + 3.0 * annual_opex
    total_benefit = 2.5 * truck_days * rate

    td_be = total_cost / (2.5 * rate)
    rate_be = total_cost / (2.5 * truck_days)
    init_be = total_benefit - 3.0 * annual_opex
    opex_be = (total_benefit - initial) / 3.0

    return [
        {
            "parameter": "truck_days_full (avoided truck-days/yr)",
            "status": "hypothese",
            "central": truck_days,
            "breakeven": round(td_be, 2),
            "delta_pct": round((td_be - truck_days) / truck_days * 100.0, 1),
        },
        {
            "parameter": "cost_per_truck_day (EUR/day)",
            "status": "estime (floor 280.64)",
            "central": rate,
            "breakeven": round(rate_be, 2),
            "delta_pct": round((rate_be - rate) / rate * 100.0, 1),
        },
        {
            "parameter": "annual_opex (recurring + hidden EUR/yr)",
            "status": "estime",
            "central": annual_opex,
            "breakeven": round(opex_be, 2),
            "delta_pct": round((opex_be - annual_opex) / annual_opex * 100.0, 1),
        },
        {
            "parameter": "initial_cost (deployment + training EUR)",
            "status": "estime",
            "central": initial,
            "breakeven": round(init_be, 2),
            "delta_pct": round((init_be - initial) / initial * 100.0, 1),
        },
    ]


def main() -> None:
    """Print empirical DuckDB benefit ceiling, 3 ROI scenarios, and sensitivity."""
    if not DB_PATH.exists():
        raise FileNotFoundError(f"DuckDB warehouse not found: {DB_PATH}")

    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        ceiling = query_empirical_ceiling(con)
    finally:
        con.close()

    print("=== 1. Empirical Annual Benefit Ceiling (DuckDB 2024-2025) ===")
    print(
        f"Summers={ceiling['n_summers']} | Orange false={ceiling['orange_false_per_yr']:.1f} d/yr | "
        f"Jaune false={ceiling['jaune_false_per_yr']:.1f} d/yr"
    )
    print(
        f"Ceiling (10 trucks): {ceiling['ceiling_mixed_eur_yr']:,.2f} EUR/yr (mixed 368 EUR/d) | "
        f"{ceiling['ceiling_floor_eur_yr']:,.2f} EUR/yr (legal floor 280.64 EUR/d)"
    )

    scenarios = [
        ("Prudent", (8000.0, 3000.0, 1500.0, 20.0, 280.64, 0.5)),
        ("Central", (6000.0, 2500.0, 1000.0, 40.0, 368.00, 0.5)),
        ("Optimiste", (4500.0, 2000.0, 700.0, 60.0, 368.00, 0.75)),
    ]
    print("\n=== 2. Three-Year ROI Scenarios (2027-2029) ===")
    for name, params in scenarios:
        res = evaluate_scenario(*params)
        pb = f"Year {res['payback_year']}" if res["payback_year"] else "> 3 years"
        print(
            f"{name}: Cost={res['total_cost']:,.2f} EUR | Benefit={res['total_benefit']:,.2f} EUR | "
            f"Net={res['net_3y']:+,.2f} EUR | ROI={res['roi_pct']:+.1f}% | Payback={pb}"
        )
        if name == "Central":
            for row in res["schedule"]:
                print(
                    f"  {row['year']}: cost={row['cost']:,.2f} | benefit={row['benefit']:,.2f} | "
                    f"net={row['net']:+,.2f} | cum={row['cumulative']:+,.2f}"
                )

    print("\n=== 3. One-Parameter Sensitivity (Breakeven ROI = 0%) ===")
    for item in compute_breakeven_sensitivity():
        print(
            f"{item['parameter']} [{item['status']}]: central={item['central']} -> "
            f"breakeven={item['breakeven']} ({item['delta_pct']:+.1f}%)"
        )
    print("Critical hypothesis: truck_days_full (status=hypothese, flips at 17.93 truck-days/yr, -55.2%)")


if __name__ == "__main__":
    main()
