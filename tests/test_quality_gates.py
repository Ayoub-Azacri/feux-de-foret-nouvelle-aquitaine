"""Pytest Quality Gates Suite for SDIS 33 Silver Warehouse Layer.

Author: Youssef EL HAJJI (@Youssefelhajji49) - Quality & Compliance Lead
Target: feux_foret_nouvelle_aquitaine.duckdb
Description: Blocking validation gates enforcing data integrity, physical sensor
ranges, temporal completeness, and primary key uniqueness.
"""

from pathlib import Path
import duckdb
import pytest

DB_PATH = Path("feux_foret_nouvelle_aquitaine.duckdb")


@pytest.fixture(scope="module")
def db_conn():
    """Module-level DuckDB connection in read-only mode to prevent lock contention."""
    if not DB_PATH.exists():
        pytest.fail(f"DuckDB database file {DB_PATH} not found. Run pipeline build first.")
    conn = duckdb.connect(str(DB_PATH), read_only=True)
    yield conn
    conn.close()


def test_database_exists_and_connects(db_conn):
    """Verify DuckDB file is accessible and can execute basic queries."""
    result = db_conn.execute("SELECT 1 AS status;").fetchone()
    assert result[0] == 1


def test_silver_tables_exist(db_conn):
    """Verify all 4 required tables exist in the silver schema."""
    expected_tables = {
        "incendies_clean",
        "meteo_stations_clean",
        "vigilance_clean",
        "foret_essences_clean",
    }
    rows = db_conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'silver';"
    ).fetchall()
    actual_tables = {row[0] for row in rows}
    missing = expected_tables - actual_tables
    assert not missing, f"Missing Silver tables: {missing}"


def test_gate_r1_non_null_fire_attributes(db_conn):
    """Gate R1: Primary fire attributes must never be null or negative."""
    query = """
    SELECT COUNT(*) 
    FROM silver.incendies_clean
    WHERE id_incendie IS NULL
       OR date_alerte_utc IS NULL
       OR code_insee IS NULL
       OR surface_brulee_ha IS NULL
       OR surface_brulee_ha < 0;
    """
    anomaly_count = db_conn.execute(query).fetchone()[0]
    assert anomaly_count == 0, f"Gate R1 failed: {anomaly_count} invalid fire rows found."


def test_gate_r1_unique_fire_ids(db_conn):
    """Gate R1: Fire primary keys must be strictly unique."""
    query = """
    SELECT COUNT(*) FROM (
        SELECT id_incendie 
        FROM silver.incendies_clean 
        GROUP BY id_incendie 
        HAVING COUNT(*) > 1
    );
    """
    duplicate_count = db_conn.execute(query).fetchone()[0]
    assert duplicate_count == 0, f"Gate R1 failed: {duplicate_count} duplicate fire IDs."


def test_gate_r2_summer_temporal_completeness(db_conn):
    """Gate R2: Validate ISO 8601 UTC timestamps and presence of summer fire seasons."""
    # Check for invalid timestamp formats
    invalid_dates = db_conn.execute(
        "SELECT COUNT(*) FROM silver.incendies_clean WHERE TRY_CAST(date_alerte_utc AS TIMESTAMPTZ) IS NULL;"
    ).fetchone()[0]
    assert invalid_dates == 0, f"Gate R2 failed: {invalid_dates} unparseable fire timestamps."

    # Verify weather records cover summer season (June, July, August, September)
    summer_months = db_conn.execute(
        """
        SELECT DISTINCT EXTRACT(MONTH FROM timestamp_utc) AS m
        FROM silver.meteo_stations_clean
        ORDER BY m;
        """
    ).fetchall()
    months_present = {row[0] for row in summer_months}
    expected_summer = {6, 7, 8, 9}
    assert expected_summer.issubset(months_present), (
        f"Gate R2 failed: Missing summer months in weather observations. Found: {months_present}"
    )


def test_gate_r3_physical_sensor_plausibility(db_conn):
    """Gate R3: Sensor metrics must respect physical laws."""
    query = """
    SELECT COUNT(*) 
    FROM silver.meteo_stations_clean
    WHERE (temperature_c IS NOT NULL AND (temperature_c < -15.0 OR temperature_c > 55.0))
       OR (humidite_pct IS NOT NULL AND (humidite_pct < 0.0 OR humidite_pct > 100.0))
       OR (vitesse_vent_kmh IS NOT NULL AND vitesse_vent_kmh < 0.0);
    """
    anomaly_count = db_conn.execute(query).fetchone()[0]
    assert anomaly_count == 0, f"Gate R3 failed: {anomaly_count} physical sensor anomalies."


def test_gate_r4_vigilance_scale_conformity(db_conn):
    """Gate R4: Forest danger levels must conform to 1 (Vert) to 4 (Rouge)."""
    query = """
    SELECT COUNT(*) 
    FROM silver.vigilance_clean
    WHERE niveau_danger_j1 IS NULL
       OR niveau_danger_j1 NOT IN (1, 2, 3, 4);
    """
    anomaly_count = db_conn.execute(query).fetchone()[0]
    assert anomaly_count == 0, f"Gate R4 failed: {anomaly_count} invalid vigilance levels."


def test_silver_row_counts_thresholds(db_conn):
    """Verify minimal row counts across all cleaned Silver tables."""
    fires_count = db_conn.execute("SELECT COUNT(*) FROM silver.incendies_clean;").fetchone()[0]
    meteo_count = db_conn.execute("SELECT COUNT(*) FROM silver.meteo_stations_clean;").fetchone()[0]
    vigi_count = db_conn.execute("SELECT COUNT(*) FROM silver.vigilance_clean;").fetchone()[0]
    foret_count = db_conn.execute("SELECT COUNT(*) FROM silver.foret_essences_clean;").fetchone()[0]

    assert fires_count > 500, f"Expected > 500 fires in Gironde, got {fires_count}"
    assert meteo_count > 50000, f"Expected > 50k summer weather records, got {meteo_count}"
    assert vigi_count > 100, f"Expected > 100 vigilance days, got {vigi_count}"
    assert foret_count > 5, f"Expected > 5 forest essence categories, got {foret_count}"

