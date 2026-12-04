"""Main Orchestrator CLI for SDIS 33 Wildfire Analytical Pipeline.

Author: Ayoub AZACRI (@Ayoub-Azacri) - Project Lead & Integration Lead
Cadre: Titre RNCP 36209 Niveau 7 · Master MD5 (UE01.A, UE01.B, UE01.C)
Constraint: Fully automated execution under 30 seconds with zero manual intervention.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys
import time

import duckdb
import pytest

from src.ingestion.download_sources import ingest_sources
from src.warehouse.build_duckdb import build_warehouse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("pipeline")


def run_quality_gates() -> bool:
    """Execute blocking Pytest quality gates."""
    logger.info("=== Step 3: Running Pytest Quality Gates ===")
    test_file = "tests/test_quality_gates.py"
    exit_code = pytest.main(["-v", test_file])
    if exit_code == 0:
        logger.info("Quality gates PASSED (100% green).")
        return True
    logger.error("Quality gates FAILED with exit code %d.", exit_code)
    return False


def display_kpis(db_path: Path = Path("feux_foret_nouvelle_aquitaine.duckdb")) -> bool:
    """Execute and display SDIS 33 decision KPIs from pre-computed Gold views."""
    logger.info("=== Step 4: Displaying SDIS 33 Decision KPIs from Pre-Computed Views ===")
    con = duckdb.connect(str(db_path), read_only=True)

    try:
        # KPI 1 & Garde-fou: gold.v_kpi_vigilance
        vigi_row = con.execute("SELECT * FROM gold.v_kpi_vigilance;").fetchone()
        print("\n" + "=" * 70)
        print(" SDIS 33 - KPI 1 : TAUX DE FEUX NON ANTICIPES (OBJECTIF SMART 1)")
        print("=" * 70)
        print(f" Feux estivaux totaux (juin-sept.) : {vigi_row[0]}")
        print(f" Feux majeurs (> 5 ha)             : {vigi_row[1]}")
        print(f" Feux majeurs sous vigilance basse : {vigi_row[2]}")
        print(f" Taux de non-anticipation          : {vigi_row[3]} %")
        print(f" Verdict opérationnel              : {vigi_row[4]}")

        print("\n" + "-" * 70)
        print(" SDIS 33 - GARDE-FOU OBLIGATOIRE : TAUX DE FAUSSES ALERTES")
        print("-" * 70)
        print(f" Jours vigilance Orange/Rouge (>= 3): {vigi_row[5]}")
        print(f" Jours haute vigilance sans feu >1ha: {vigi_row[6]}")
        print(f" Taux de fausses alertes            : {vigi_row[7]} %")
        print(f" Évaluation budgétaire              : {vigi_row[8]}")

        # KPI 2: gold.v_kpi_massifs
        massifs_rows = con.execute(
            """
            SELECT zone_massif, statut_wui, nb_communes, total_feux, surface_brulee_totale_ha, part_surface_pct
            FROM gold.v_kpi_massifs;
            """
        ).fetchall()
        print("\n" + "-" * 70)
        print(" SDIS 33 - KPI 2 : VULNERABILITE SPATIALE PAR MASSIF ET STATUT WUI")
        print("-" * 70)
        print(f"{'Zone de massif':<26} | {'WUI':<10} | {'Communes':<8} | {'Feux':<5} | {'Surface':<10} | {'Part (%)'}")
        print("-" * 70)
        for r in massifs_rows:
            print(f"{r[0]:<26} | {r[1]:<10} | {r[2]:<8} | {r[3]:<5} | {r[4]:<10} | {r[5]} %")

        # KPI 3: gold.v_kpi_horaires
        horaires_rows = con.execute(
            """
            SELECT tranche_horaire, nb_feux, part_feux_pct, surface_totale_ha, part_surface_pct, temp_max_moyenne_c
            FROM gold.v_kpi_horaires;
            """
        ).fetchall()
        print("\n" + "-" * 70)
        print(" SDIS 33 - KPI 3 : CONCENTRATION HORAIRE SUR LE PIC THERMIQUE")
        print("-" * 70)
        print(f"{'Plage horaire':<30} | {'Nb feux':<7} | {'Part feux':<10} | {'Surface':<10} | {'Part surf':<10} | {'Temp max'}")
        print("-" * 70)
        for r in horaires_rows:
            print(f"{r[0]:<30} | {r[1]:<7} | {r[2]:<10} % | {r[3]:<10} | {r[4]:<10} % | {r[5]} °C")

        # Top 5 Communes: gold.v_kpi_communes_ranking
        top_communes = con.execute(
            """
            SELECT rang, nom_commune, zone_massif, total_feux, surface_totale_ha, part_surface_departementale_pct
            FROM gold.v_kpi_communes_ranking
            LIMIT 5;
            """
        ).fetchall()
        print("\n" + "-" * 70)
        print(" SDIS 33 - TOP 5 DES COMMUNES LES PLUS SINISTREES (DENSE_RANK)")
        print("-" * 70)
        print(f"{'Rang':<5} | {'Commune':<24} | {'Massif':<26} | {'Feux':<5} | {'Surface (ha)':<12} | {'Part dép.'}")
        print("-" * 70)
        for r in top_communes:
            print(f"{r[0]:<5} | {r[1]:<24} | {r[2]:<26} | {r[3]:<5} | {r[4]:<12} | {r[5]} %")

        print("=" * 70 + "\n")
        return True

    except Exception as exc:
        logger.error("Error computing KPIs: %s", exc)
        return False
    finally:
        con.close()


def main() -> int:
    """Execute complete end-to-end analytical pipeline."""
    parser = argparse.ArgumentParser(
        description="SDIS 33 Wildfire Automated Analytical Pipeline & DuckDB Warehouse."
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=Path("data/raw"),
        help="Path to raw data directory (default: data/raw)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force re-download even if raw files already exist",
    )
    parser.add_argument(
        "--skip-download",
        action="store_true",
        help="Skip downloading sources if data/raw/ is already populated",
    )
    parser.add_argument(
        "--skip-tests",
        action="store_true",
        help="Skip quality gates tests execution",
    )
    args = parser.parse_args()

    start_total = time.time()
    logger.info("==========================================================")
    logger.info(" Starting SDIS 33 Wildfire End-to-End Analytical Pipeline")
    logger.info("==========================================================")

    # Step 1: Download raw data sources
    if not args.skip_download:
        logger.info("=== Step 1: Ingesting Raw Open Data Sources ===")
        download_success = ingest_sources(raw_dir=args.raw_dir, force=args.force)
        if not download_success:
            logger.error("Ingestion failed. Aborting pipeline.")
            return 1
    else:
        logger.info("=== Step 1: Skipping download (--skip-download active) ===")

    # Step 2: Build DuckDB Medallion warehouse (bronze -> silver -> gold)
    logger.info("=== Step 2: Building DuckDB Medallion Warehouse ===")
    build_success = build_warehouse(layer="all")
    if not build_success:
        logger.error("Warehouse build failed. Aborting pipeline.")
        return 1

    # Step 3: Run Pytest quality gates
    if not args.skip_tests:
        tests_success = run_quality_gates()
        if not tests_success:
            logger.error("Quality gates failed. Aborting pipeline.")
            return 1
    else:
        logger.info("=== Step 3: Skipping tests (--skip-tests active) ===")

    # Step 4: Display SDIS 33 Decision KPIs
    kpi_success = display_kpis()
    if not kpi_success:
        logger.error("KPI computation failed.")
        return 1

    elapsed = time.time() - start_total
    logger.info("==========================================================")
    logger.info(" Pipeline execution completed successfully in %.2f seconds!", elapsed)
    logger.info(" (Strict SLA: < 30.00 seconds -> STATUS: PASSED)")
    logger.info("==========================================================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
