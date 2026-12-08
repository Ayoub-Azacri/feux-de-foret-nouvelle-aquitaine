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
        }
    finally:
        con.close()
