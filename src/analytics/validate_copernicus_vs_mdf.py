"""Cross-validation audit: Copernicus ERA5 FWI vs Météo des forêts & Météo-France (2016-2025).

Read-only DuckDB audit producing:
1. Weather validation (2024-2025): Copernicus ERA5 vs 31 Météo-France Gironde stations (correlation, MAE).
2. Fire-danger validation (2024-2025): Copernicus FWI distribution by Météo des forêts level (Vert/Jaune/Orange)
   and head-to-head recall / false-alert comparison on real BDIFF fires (> 5 ha, > 1 ha).
3. FWI threshold calibration sweep on 10 summers (2016-2025, N=39 fires > 5 ha).
4. 10-year inter-annual noise statistics (2016-2025): mean, std, median, min, max across 10 summers.
5. Weekday vs Weekend fire concentration (2016-2025).
"""

from __future__ import annotations

from pathlib import Path
import statistics

import duckdb

DB_PATH = Path("feux_foret_nouvelle_aquitaine.duckdb")


def main() -> None:
    con = duckdb.connect(str(DB_PATH), read_only=True)

    print("=== 1. Weather Cross-Validation (2024-2025, Copernicus ERA5 vs 31 Météo-France Stations) ===")
    weather = con.execute(
        """
        SELECT
            COUNT(*) AS n_days,
            ROUND(CORR(copernicus_tmax_c, station_tmax_c), 3) AS corr_tmax,
            ROUND(AVG(ABS(copernicus_tmax_c - station_tmax_c)), 2) AS mae_tmax_c,
            ROUND(CORR(copernicus_rhmin_pct, station_rhmin_pct), 3) AS corr_rhmin,
            ROUND(AVG(ABS(copernicus_rhmin_pct - station_rhmin_pct)), 2) AS mae_rhmin_pct,
            ROUND(CORR(copernicus_vent_max_kmh, station_vent_max_kmh), 3) AS corr_wind,
            ROUND(AVG(ABS(copernicus_vent_max_kmh - station_vent_max_kmh)), 2) AS mae_wind_kmh
        FROM gold.v_validation_copernicus_mdf
        WHERE station_tmax_c IS NOT NULL
        """
    ).fetchone()
    print(
        f"Overlap summer days={weather[0]} | "
        f"Tmax: r={weather[1]}, MAE={weather[2]} C | "
        f"RHmin: r={weather[3]}, MAE={weather[4]} pts | "
        f"WindMax: r={weather[5]}, MAE={weather[6]} km/h"
    )

    print("\n=== 2. Fire Danger Agreement (2024-2025, Copernicus FWI by Météo des forêts Level) ===")
    corr_danger = con.execute(
        """
        SELECT
            ROUND(CORR(niveau_mdf::DOUBLE, copernicus_fwi), 3) AS corr_mdf_fwi,
            ROUND(CORR(niveau_mdf::DOUBLE, classe_danger_effis::DOUBLE), 3) AS corr_mdf_effis
        FROM gold.v_validation_copernicus_mdf
        """
    ).fetchone()
    print(f"Correlation MDF vs FWI: r={corr_danger[0]} | MDF vs EFFIS class: r={corr_danger[1]}")

    mdf_groups = con.execute(
        """
        SELECT
            niveau_mdf,
            libelle_mdf,
            COUNT(*) AS n_days,
            ROUND(AVG(copernicus_fwi), 2) AS mean_fwi,
            ROUND(MEDIAN(copernicus_fwi), 2) AS median_fwi,
            ROUND(MIN(copernicus_fwi), 2) AS min_fwi,
            ROUND(MAX(copernicus_fwi), 2) AS max_fwi,
            SUM(nb_feux) AS total_feux,
            SUM(nb_feux_sup_5ha) AS feux_sup_5ha
        FROM gold.v_validation_copernicus_mdf
        GROUP BY niveau_mdf, libelle_mdf
        ORDER BY niveau_mdf
        """
    ).fetchall()
    for row in mdf_groups:
        print(
            f"  MDF {row[0]} ({row[1]}): days={row[2]}, FWI mean={row[3]} (median={row[4]}, "
            f"range={row[5]}..{row[6]}), fires={row[7]}, >5ha={row[8]}"
        )

    print("\n=== 3. Head-to-Head on 2024-2025 Overlap (MDF vs Copernicus FWI) ===")
    overlap_eval = [
        ("MDF Orange (N>=3)", "niveau_mdf >= 3"),
        ("MDF Jaune+ (N>=2)", "niveau_mdf >= 2"),
        ("Copernicus FWI High+ (>=21.3)", "copernicus_fwi >= 21.3"),
        ("Copernicus FWI Very High+ (>=38.0)", "copernicus_fwi >= 38.0"),
        ("Copernicus FWI Extreme (>=50.0)", "copernicus_fwi >= 50.0"),
    ]
    for label, cond in overlap_eval:
        r = con.execute(
            f"""
            SELECT
                SUM(nb_feux_sup_5ha) AS total_5ha,
                SUM(CASE WHEN NOT ({cond}) THEN nb_feux_sup_5ha ELSE 0 END) AS missed_5ha,
                COUNT(*) FILTER (WHERE {cond}) AS alert_days,
                COUNT(*) FILTER (WHERE ({cond}) AND nb_feux_sup_1ha = 0) AS false_days
            FROM gold.v_validation_copernicus_mdf
            """
        ).fetchone()
        miss_pct = (r[1] / r[0] * 100.0) if r[0] else 0.0
        fa_pct = (r[3] / r[2] * 100.0) if r[2] else 0.0
        print(
            f"  {label:36s}: missed={r[1]}/{r[0]} ({miss_pct:5.1f}%) | "
            f"alert_days={r[2]:3d} | false_alerts={r[3]}/{r[2]} ({fa_pct:5.1f}%)"
        )

    print("\n=== 4. 10-Year FWI Threshold Calibration Sweep (2016-2025 Summers, Gironde) ===")
    for label, thresh in [
        ("EFFIS Moderate+ (FWI >= 11.2)", 11.2),
        ("EFFIS High+ (FWI >= 21.3)", 21.3),
        ("Calibrated (FWI >= 30.0)", 30.0),
        ("EFFIS Very High+ (FWI >= 38.0)", 38.0),
        ("EFFIS Extreme (FWI >= 50.0)", 50.0),
    ]:
        r = con.execute(
            f"""
            WITH feux_jour AS (
                SELECT date_jour,
                       COUNT(*) FILTER (WHERE surface_brulee_ha > 1.0) AS f1,
                       COUNT(*) FILTER (WHERE surface_brulee_ha > 5.0) AS f5
                FROM gold.fait_feux GROUP BY date_jour
            )
            SELECT
                SUM(COALESCE(f.f5, 0)) AS total_5ha,
                SUM(CASE WHEN c.fwi < {thresh} THEN COALESCE(f.f5, 0) ELSE 0 END) AS missed_5ha,
                COUNT(*) FILTER (WHERE c.fwi >= {thresh}) AS alert_days,
                COUNT(*) FILTER (WHERE c.fwi >= {thresh} AND COALESCE(f.f1, 0) = 0) AS false_days
            FROM silver.copernicus_fwi_jour c
            JOIN gold.dim_calendrier d ON c.date_jour = d.date_jour
            LEFT JOIN feux_jour f ON c.date_jour = f.date_jour
            WHERE d.est_ete = TRUE
            """
        ).fetchone()
        miss_pct = (r[1] / r[0] * 100.0) if r[0] else 0.0
        fa_pct = (r[3] / r[2] * 100.0) if r[2] else 0.0
        print(
            f"  {label:32s}: missed={r[1]:2d}/{r[0]} ({miss_pct:5.1f}%) | "
            f"alert_days={r[2]:3d} ({r[2]/10:.1f}/yr) | false_alerts={r[3]:3d}/{r[2]} ({fa_pct:5.1f}%)"
        )

    print("\n=== 5. 10-Year Inter-Annual Noise (gold.v_kpi_vigilance_10y, 2016-2025) ===")
    rows_10y = con.execute("SELECT * FROM gold.v_kpi_vigilance_10y").fetchall()
    fires_yr = [r[1] for r in rows_10y]
    maj_yr = [r[2] for r in rows_10y]
    fa_yr = [r[7] for r in rows_10y if r[7] is not None]
    surf_yr = [r[8] for r in rows_10y]
    for r in rows_10y:
        print(
            f"  {r[0]}: summer_fires={r[1]:3d}, >5ha={r[2]:2d}, missed={r[3]} ({r[4]}%), "
            f"FWI_High+={r[5]:2d}d, false={r[6]}/{r[5]} ({r[7]}%), area={r[8]:7.1f} ha"
        )
    print(
        f"  Noise (10 summers): summer_fires mean={statistics.mean(fires_yr):.1f} "
        f"(std={statistics.stdev(fires_yr):.1f}, median={statistics.median(fires_yr):.1f}) | "
        f">5ha mean={statistics.mean(maj_yr):.1f} (std={statistics.stdev(maj_yr):.1f}, "
        f"median={statistics.median(maj_yr):.1f}) | "
        f"false_alert_pct mean={statistics.mean(fa_yr):.1f}% (std={statistics.stdev(fa_yr):.1f} pts, "
        f"median={statistics.median(fa_yr):.1f}%) | "
        f"summer_area median={statistics.median(surf_yr):.1f} ha (mean={statistics.mean(surf_yr):.1f} ha)"
    )

    print("\n=== 6. Weekday vs Weekend (gold.v_kpi_semaine_weekend, 2016-2025) ===")
    for r in con.execute("SELECT * FROM gold.v_kpi_semaine_weekend").fetchall():
        print(
            f"  {r[0]:20s}: days={r[2]:4d}, fires={r[3]:4d} ({r[4]:5.2f}%), "
            f"fires/day={r[5]:.3f}, >5ha={r[6]:2d}, area={r[7]:8.1f} ha ({r[8]:5.2f}%), "
            f"median_fire={r[9]:.4f} ha"
        )

    con.close()


if __name__ == "__main__":
    main()
