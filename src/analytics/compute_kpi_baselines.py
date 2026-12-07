"""Compute verified KPI baselines, sensitivity, medians, and comparator stats.

Read-only analytics script for the SDIS 33 DuckDB warehouse
(`feux_foret_nouvelle_aquitaine.duckdb`) supporting Issue #66.
"""

from pathlib import Path
import duckdb


DB_PATH = Path(__file__).resolve().parents[2] / "feux_foret_nouvelle_aquitaine.duckdb"
COMPARATOR_DEPS = ("33", "40", "24", "47")


def compute_vigilance_sensitivity(con: duckdb.DuckDBPyConnection) -> list[dict]:
    """Compare alert threshold N=3 (Orange) against N=2 (Jaune) on summer fires."""
    results = []
    for threshold, label in ((3, "Orange (N=3)"), (2, "Jaune (N=2)")):
        query = f"""
        WITH summer_fires AS (
            SELECT f.id_incendie, f.surface_brulee_ha, m.niveau_danger_mdf
            FROM gold.fait_feux f
            JOIN gold.dim_calendrier d ON f.date_jour = d.date_jour
            JOIN gold.dim_meteo m
              ON f.station_id = m.station_id AND f.date_jour = m.date_jour
            WHERE d.est_ete = TRUE
        ),
        alert_days AS (
            SELECT d.date_jour
            FROM gold.dim_meteo m
            JOIN gold.dim_calendrier d ON m.date_jour = d.date_jour
            WHERE d.est_ete = TRUE
              AND m.niveau_danger_mdf >= {threshold}
              AND d.annee IN (
                  SELECT DISTINCT EXTRACT(YEAR FROM date_jour)::INTEGER FROM gold.fait_feux
              )
            GROUP BY d.date_jour
        ),
        fires_over_1ha AS (
            SELECT date_jour, COUNT(*) FILTER (WHERE surface_brulee_ha > 1.0) AS nb_sup_1ha
            FROM gold.fait_feux
            GROUP BY date_jour
        )
        SELECT
            (SELECT COUNT(*) FROM summer_fires) AS summer_total,
            (SELECT COUNT(*) FROM summer_fires WHERE surface_brulee_ha > 5.0) AS major_5ha,
            (SELECT COUNT(*) FROM summer_fires
             WHERE surface_brulee_ha > 5.0 AND niveau_danger_mdf < {threshold}) AS missed,
            (SELECT COUNT(*) FROM alert_days) AS alert_days,
            (SELECT COUNT(*) FROM alert_days a
             LEFT JOIN fires_over_1ha f ON a.date_jour = f.date_jour
             WHERE COALESCE(f.nb_sup_1ha, 0) = 0) AS false_alerts
        """
        summer_total, major_5ha, missed, alert_days, false_alerts = con.sql(query).fetchall()[0]
        missed_pct = round(missed / major_5ha * 100.0, 2) if major_5ha else 0.0
        false_pct = round(false_alerts / alert_days * 100.0, 2) if alert_days else 0.0
        results.append(
            {
                "label": label,
                "summer_total": summer_total,
                "major_5ha": major_5ha,
                "missed": missed,
                "missed_pct": missed_pct,
                "alert_days": alert_days,
                "false_alerts": false_alerts,
                "false_pct": false_pct,
            }
        )
    return results


def compute_annual_robust_stats(con: duckdb.DuckDBPyConnection) -> list[tuple]:
    """Return annual fire counts, mean, median, max, and total burned area."""
    return con.sql(
        """
        SELECT
            d.annee,
            COUNT(*) AS n_fires,
            ROUND(AVG(f.surface_brulee_ha), 3) AS mean_ha,
            ROUND(MEDIAN(f.surface_brulee_ha), 3) AS median_ha,
            ROUND(MAX(f.surface_brulee_ha), 2) AS max_ha,
            ROUND(SUM(f.surface_brulee_ha), 1) AS total_ha
        FROM gold.fait_feux f
        JOIN gold.dim_calendrier d ON f.date_jour = d.date_jour
        GROUP BY d.annee
        ORDER BY d.annee
        """
    ).fetchall()


def compute_hourly_breakdown(con: duckdb.DuckDBPyConnection) -> list[tuple]:
    """Return hourly fire counts and burned surface shares from gold.v_kpi_horaires."""
    return con.sql(
        """
        SELECT tranche_horaire, nb_feux, part_feux_pct, surface_totale_ha, part_surface_pct
        FROM gold.v_kpi_horaires
        """
    ).fetchall()


def compute_comparator_departments(con: duckdb.DuckDBPyConnection) -> list[tuple]:
    """Compare Gironde (33) against Nouvelle-Aquitaine control departments (40, 24, 47)."""
    deps_sql = ", ".join(f"'{d}'" for d in COMPARATOR_DEPS)
    return con.sql(
        f"""
        WITH parsed AS (
            SELECT
                CAST("Année" AS INTEGER) AS annee,
                LPAD(TRIM("Département"), 2, '0') AS dep,
                TRY_CAST(REPLACE(TRIM("Surface parcourue (m2)"), ',', '.') AS DOUBLE) / 10000.0 AS surf_ha,
                TRY_CAST(SUBSTRING(TRIM("Date de première alerte"), 6, 2) AS INTEGER) AS mois
            FROM bronze.raw_bdiff
        )
        SELECT
            dep,
            annee,
            COUNT(*) AS n_summer,
            COUNT(*) FILTER (WHERE surf_ha > 5.0) AS major_5ha,
            ROUND(SUM(surf_ha), 1) AS total_ha,
            ROUND(AVG(surf_ha), 3) AS mean_ha,
            ROUND(MEDIAN(surf_ha), 3) AS median_ha
        FROM parsed
        WHERE dep IN ({deps_sql}) AND mois IN (6, 7, 8, 9)
        GROUP BY dep, annee
        ORDER BY dep, annee
        """
    ).fetchall()


def main() -> None:
    """Run all Session 3 KPI baseline and comparator audits in read-only mode."""
    if not DB_PATH.exists():
        raise FileNotFoundError(f"DuckDB warehouse not found: {DB_PATH}")

    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        fire_years = [
            r[0]
            for r in con.sql(
                "SELECT DISTINCT EXTRACT(YEAR FROM date_jour)::INTEGER AS y "
                "FROM gold.fait_feux ORDER BY y"
            ).fetchall()
        ]
        mdf_years = [
            r[0]
            for r in con.sql(
                "SELECT DISTINCT EXTRACT(YEAR FROM date_jour)::INTEGER AS y "
                "FROM gold.dim_meteo WHERE niveau_danger_mdf >= 2 ORDER BY y"
            ).fetchall()
        ]
        excluded_years = sorted(set(mdf_years) - set(fire_years))
        print(f"=== 0. Temporal Overlap Audit (BDIFF={fire_years}, MDF={mdf_years}) ===")
        if excluded_years:
            print(f"Excluded MDF-only years without BDIFF fires: {excluded_years}")

        print("\n=== 1. Vigilance Sensitivity (N=3 Orange vs N=2 Jaune, BDIFF ∩ MDF) ===")
        for row in compute_vigilance_sensitivity(con):
            print(
                f"{row['label']}: summer_N={row['summer_total']}, "
                f"missed={row['missed']}/{row['major_5ha']} ({row['missed_pct']}%), "
                f"false_alerts={row['false_alerts']}/{row['alert_days']} ({row['false_pct']}%)"
            )

        print("\n=== 2. Annual Burned Area: Mean vs Median (Gironde 33) ===")
        for annee, n_fires, mean_ha, median_ha, max_ha, total_ha in compute_annual_robust_stats(con):
            print(
                f"{annee}: N={n_fires}, mean={mean_ha} ha, median={median_ha} ha, "
                f"max={max_ha} ha, total={total_ha} ha"
            )

        print("\n=== 3. Hourly Thermal Peak (gold.v_kpi_horaires) ===")
        for slot, n_fires, pct_fires, area_ha, pct_area in compute_hourly_breakdown(con):
            print(f"{slot}: N={n_fires} ({pct_fires}%), surface={area_ha} ha ({pct_area}%)")

        print("\n=== 4. Ex-Ante Comparator Departments (June-Sept, bronze.raw_bdiff) ===")
        for dep, annee, n_summer, maj_5ha, total_ha, mean_ha, median_ha in compute_comparator_departments(con):
            print(
                f"Dep {dep} ({annee}): N={n_summer}, >5ha={maj_5ha}, "
                f"total={total_ha} ha, mean={mean_ha} ha, median={median_ha} ha"
            )
    finally:
        con.close()


if __name__ == "__main__":
    main()
