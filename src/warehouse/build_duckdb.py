"""Build and execute the DuckDB analytical warehouse pipeline.

Executes modular SQL scripts in sequential order:
1. scripts/init_database.sql (Schema initialization)
2. scripts/bronze/ (DDL & raw ingestion)
3. scripts/silver/ (DDL & standardized transformations)
4. scripts/gold/ (Dimensional star schema)
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys
import time

import duckdb

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("warehouse")


def run_sql_file(con: duckdb.DuckDBPyConnection, sql_path: Path) -> None:
    """Read and execute a SQL script file.

    Args:
        con: Active DuckDB connection.
        sql_path: Path to the SQL file.
    """
    logger.info("Executing %s", sql_path.as_posix())
    sql_content = sql_path.read_text(encoding="utf-8")
    con.execute(sql_content)


def build_warehouse(
    db_path: Path = Path("feux_foret_nouvelle_aquitaine.duckdb"),
    layer: str = "all",
    scripts_dir: Path = Path("scripts"),
) -> bool:
    """Build warehouse layers sequentially.

    Args:
        db_path: Path to target DuckDB file.
        layer: Target layer to build ('bronze', 'silver', 'gold', 'all').
        scripts_dir: Directory containing SQL scripts.

    Returns:
        True on successful execution, False otherwise.
    """
    start_total = time.time()
    logger.info("Connecting to DuckDB database: %s", db_path.as_posix())
    con = duckdb.connect(str(db_path))

    try:
        # Step 1: Initialize database schemas
        init_sql = scripts_dir / "init_database.sql"
        if init_sql.exists():
            run_sql_file(con, init_sql)

        # Step 2: Bronze layer
        if layer in ("bronze", "all"):
            logger.info("=== Loading Bronze Layer ===")
            bronze_dir = scripts_dir / "bronze"
            ddl_file = bronze_dir / "ddl_bronze.sql"
            load_file = bronze_dir / "load_bronze.sql"

            if ddl_file.exists():
                run_sql_file(con, ddl_file)
            if load_file.exists():
                run_sql_file(con, load_file)

            # Print Bronze row counts
            tables = [
                "raw_bdiff",
                "raw_meteo_forets",
                "raw_meteo_stations",
                "raw_bdforet",
                "raw_copernicus_fwi",
                "raw_communes_geo",
            ]
            logger.info("--- Bronze Layer Summary (6 Authority Sources) ---")
            for tbl in tables:
                cnt = con.execute(f"SELECT COUNT(*) FROM bronze.{tbl};").fetchone()[0]
                logger.info("Table bronze.%s: %d rows", tbl, cnt)

        # Step 3: Silver layer (if requested and scripts exist)
        if layer in ("silver", "all"):
            silver_dir = scripts_dir / "silver"
            ddl_file = silver_dir / "ddl_silver.sql"
            load_file = silver_dir / "load_silver.sql"

            if ddl_file.exists() and load_file.exists():
                logger.info("=== Loading Silver Layer ===")
                run_sql_file(con, ddl_file)
                run_sql_file(con, load_file)

            # Print Silver summary
            tables = [
                "incendies_clean",
                "meteo_stations_clean",
                "vigilance_clean",
                "foret_essences_clean",
                "copernicus_fwi_jour",
                "communes_geo_clean",
            ]
            logger.info("--- Silver Layer Summary (6 Cleaned Tables) ---")
            for tbl in tables:
                cnt = con.execute(f"SELECT COUNT(*) FROM silver.{tbl};").fetchone()[0]
                logger.info("Table silver.%s: %d rows", tbl, cnt)

        # Step 4: Gold layer (if requested and scripts exist)
        if layer in ("gold", "all"):
            gold_dir = scripts_dir / "gold"
            ddl_file = gold_dir / "ddl_gold.sql"
            load_file = gold_dir / "load_gold.sql"
            views_file = gold_dir / "views_gold.sql"

            if ddl_file.exists():
                logger.info("=== Loading Gold Layer ===")
                run_sql_file(con, ddl_file)
            if load_file.exists():
                run_sql_file(con, load_file)
            if views_file.exists():
                logger.info("=== Creating Gold Analytical Views ===")
                run_sql_file(con, views_file)

            # Print Gold summary
            tables = [
                "dim_calendrier",
                "dim_communes",
                "dim_meteo",
                "fait_feux",
            ]
            logger.info("--- Gold Layer Summary (Star Schema) ---")
            for tbl in tables:
                cnt = con.execute(f"SELECT COUNT(*) FROM gold.{tbl};").fetchone()[0]
                logger.info("Table gold.%s: %d rows", tbl, cnt)

            # Print Gold views summary
            views = [
                "v_kpi_vigilance",
                "v_kpi_massifs",
                "v_kpi_horaires",
                "v_kpi_communes_ranking",
                "v_kpi_bilan_annuel",
                "v_kpi_dynamique_mensuelle",
                "v_validation_copernicus_mdf",
                "v_kpi_vigilance_10y",
                "v_kpi_semaine_weekend",
                "v_kpi_fwi_simulation",
            ]
            logger.info("--- Gold Analytical Views Summary (10 Views) ---")
            for vw in views:
                cnt = con.execute(f"SELECT COUNT(*) FROM gold.{vw};").fetchone()[0]
                logger.info("View gold.%s: %d rows", vw, cnt)

        elapsed = time.time() - start_total
        logger.info("Warehouse build finished successfully in %.2f seconds.", elapsed)
        return True

    except Exception as exc:
        logger.error("Error executing warehouse pipeline: %s", exc)
        return False
    finally:
        con.close()


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Build DuckDB analytical warehouse layers."
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=Path("feux_foret_nouvelle_aquitaine.duckdb"),
        help="Target DuckDB file path",
    )
    parser.add_argument(
        "--layer",
        choices=["bronze", "silver", "gold", "all"],
        default="all",
        help="Warehouse layer to execute (default: all)",
    )
    parser.add_argument(
        "--scripts-dir",
        type=Path,
        default=Path("scripts"),
        help="Path to scripts directory (default: scripts)",
    )

    args = parser.parse_args()
    success = build_warehouse(
        db_path=args.db_path,
        layer=args.layer,
        scripts_dir=args.scripts_dir,
    )
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
