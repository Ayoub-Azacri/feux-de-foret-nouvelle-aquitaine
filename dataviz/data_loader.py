"""Data access layer for SDIS 33 Streamlit Dashboard.

Connects to DuckDB OLAP warehouse in read-only mode and caches Gold views.
"""

from __future__ import annotations

from pathlib import Path
import duckdb
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "feux_foret_nouvelle_aquitaine.duckdb"


@st.cache_data(ttl=3600)
def load_gold_views(db_file: Path = DEFAULT_DB_PATH) -> dict[str, pd.DataFrame]:
    """Load pre-computed Gold analytical views from DuckDB.

    Args:
        db_file: Path to DuckDB file.

    Returns:
        Dictionary of DataFrames mapped by view name.
    """
    if not db_file.exists():
        st.error(f"Fichier DuckDB introuvable : {db_file}. Lancez python -m src.main.")
        st.stop()

    con = duckdb.connect(str(db_file), read_only=True)
    try:
        return {
            "vigilance": con.execute("SELECT * FROM gold.v_kpi_vigilance;").df(),
            "massifs": con.execute("SELECT * FROM gold.v_kpi_massifs;").df(),
            "horaires": con.execute("SELECT * FROM gold.v_kpi_horaires;").df(),
            "ranking": con.execute("SELECT * FROM gold.v_kpi_communes_ranking;").df(),
            "bilan": con.execute("SELECT * FROM gold.v_kpi_bilan_annuel;").df(),
            "mensuel": con.execute("SELECT * FROM gold.v_kpi_dynamique_mensuelle;").df(),
            "validation_copernicus": con.execute(
                "SELECT * FROM gold.v_validation_copernicus_mdf;"
            ).df(),
            "vigilance_10y": con.execute(
                "SELECT * FROM gold.v_kpi_vigilance_10y;"
            ).df(),
            "semaine_weekend": con.execute(
                "SELECT * FROM gold.v_kpi_semaine_weekend;"
            ).df(),
            "fwi_simulation": _load_fwi_simulation(con),
        }
    finally:
        con.close()


def _load_fwi_simulation(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Load daily summer FWI + fire counts from Gold view (with safe Silver/Gold fallback)."""
    try:
        return con.execute("SELECT * FROM gold.v_kpi_fwi_simulation;").df()
    except duckdb.CatalogException:
        return con.execute(
            """
            WITH feux_jour AS (
                SELECT
                    date_jour,
                    COUNT(*) AS nb_feux,
                    COUNT(*) FILTER (WHERE surface_brulee_ha > 5.0) AS nb_feux_sup_5ha
                FROM gold.fait_feux
                GROUP BY date_jour
            )
            SELECT
                c.date_jour,
                d.annee,
                c.fwi,
                COALESCE(f.nb_feux, 0) AS nb_feux,
                COALESCE(f.nb_feux_sup_5ha, 0) AS nb_feux_sup_5ha
            FROM silver.copernicus_fwi_jour c
            JOIN gold.dim_calendrier d ON c.date_jour = d.date_jour
            LEFT JOIN feux_jour f ON c.date_jour = f.date_jour
            WHERE d.est_ete = TRUE
              AND d.annee BETWEEN 2016 AND 2025
              AND c.fwi IS NOT NULL
            ORDER BY c.date_jour ASC;
            """
        ).df()
