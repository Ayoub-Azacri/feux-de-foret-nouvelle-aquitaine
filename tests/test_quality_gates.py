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
        "copernicus_fwi_jour",
        "communes_geo_clean",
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


# =============================================================================
# Gold Layer Star Schema Tests (Ticket #52 · Youssef Dekhail)
# =============================================================================

def test_gold_tables_exist(db_conn):
    """Verify all 4 required tables exist in the gold schema."""
    expected_tables = {
        "fait_feux",
        "dim_communes",
        "dim_calendrier",
        "dim_meteo",
    }
    rows = db_conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'gold';"
    ).fetchall()
    actual_tables = {row[0] for row in rows}
    missing = expected_tables - actual_tables
    assert not missing, f"Missing Gold tables: {missing}"


def test_gate_g1_referential_integrity(db_conn):
    """Gate G1: 100% of fires must join cleanly to communes, calendar, and meteo."""
    orphan_communes = db_conn.execute(
        """
        SELECT COUNT(*) 
        FROM gold.fait_feux f 
        LEFT JOIN gold.dim_communes c ON f.code_insee = c.code_insee 
        WHERE c.code_insee IS NULL;
        """
    ).fetchone()[0]
    assert orphan_communes == 0, f"Gate G1 failed: {orphan_communes} orphan fires without commune."

    orphan_calendar = db_conn.execute(
        """
        SELECT COUNT(*) 
        FROM gold.fait_feux f 
        LEFT JOIN gold.dim_calendrier d ON f.date_jour = d.date_jour 
        WHERE d.date_jour IS NULL;
        """
    ).fetchone()[0]
    assert orphan_calendar == 0, f"Gate G1 failed: {orphan_calendar} orphan fires without calendar date."

    orphan_meteo = db_conn.execute(
        """
        SELECT COUNT(*) 
        FROM gold.fait_feux f 
        LEFT JOIN gold.dim_meteo m 
          ON f.station_id = m.station_id 
         AND f.date_jour = m.date_jour 
        WHERE m.station_id IS NULL;
        """
    ).fetchone()[0]
    assert orphan_meteo == 0, f"Gate G1 failed: {orphan_meteo} orphan fires without weather match."


def test_gate_g2_primary_key_uniqueness(db_conn):
    """Gate G2: Primary keys in fact and dimensions must be unique."""
    for table, pk in [
        ("gold.fait_feux", "id_incendie"),
        ("gold.dim_communes", "code_insee"),
        ("gold.dim_calendrier", "date_jour"),
    ]:
        dups = db_conn.execute(
            f"SELECT COUNT(*) FROM (SELECT {pk} FROM {table} GROUP BY {pk} HAVING COUNT(*) > 1);"
        ).fetchone()[0]
        assert dups == 0, f"Gate G2 failed: {dups} duplicate PKs in {table}."

    # Composite PK on dim_meteo
    meteo_dups = db_conn.execute(
        """
        SELECT COUNT(*) FROM (
            SELECT station_id, date_jour 
            FROM gold.dim_meteo 
            GROUP BY station_id, date_jour 
            HAVING COUNT(*) > 1
        );
        """
    ).fetchone()[0]
    assert meteo_dups == 0, f"Gate G2 failed: {meteo_dups} duplicate PKs in gold.dim_meteo."


def test_gold_star_schema_analytical_performance(db_conn):
    """Verify that a complex analytical join across fact and all 3 dimensions runs in sub-second time."""
    import time

    start_time = time.perf_counter()
    query = """
    SELECT 
        c.zone_massif,
        d.annee,
        COUNT(f.id_incendie) AS nb_feux,
        ROUND(SUM(f.surface_brulee_ha), 1) AS surface_totale_ha,
        ROUND(AVG(m.temperature_max_c), 1) AS temp_max_moyenne,
        ROUND(AVG(m.vitesse_vent_max_kmh), 1) AS vent_max_moyen
    FROM gold.fait_feux f
    JOIN gold.dim_communes c ON f.code_insee = c.code_insee
    JOIN gold.dim_calendrier d ON f.date_jour = d.date_jour
    JOIN gold.dim_meteo m ON f.station_id = m.station_id AND f.date_jour = m.date_jour
    GROUP BY c.zone_massif, d.annee
    ORDER BY surface_totale_ha DESC;
    """
    rows = db_conn.execute(query).fetchall()
    duration_ms = (time.perf_counter() - start_time) * 1000.0

    assert len(rows) > 0, "Analytical query returned 0 rows."
    assert duration_ms < 100.0, f"Query took {duration_ms:.2f} ms (expected < 100 ms)."


def test_gold_analytical_views_exist_and_populated(db_conn):
    """Verify that all 5 pre-computed Gold analytical views exist and return consistent data."""
    import time

    expected_views = {
        "v_kpi_vigilance",
        "v_kpi_massifs",
        "v_kpi_horaires",
        "v_kpi_communes_ranking",
        "v_kpi_bilan_annuel",
        "v_kpi_dynamique_mensuelle",
        "v_validation_copernicus_mdf",
        "v_kpi_vigilance_10y",
        "v_kpi_semaine_weekend",
    }
    rows = db_conn.execute(
        "SELECT table_name FROM information_schema.views WHERE table_schema = 'gold';"
    ).fetchall()
    actual_views = {row[0] for row in rows}
    missing = expected_views - actual_views
    assert not missing, f"Missing Gold analytical views: {missing}"

    start_perf = time.perf_counter()

    # 1. v_kpi_vigilance
    vigi = db_conn.execute("SELECT * FROM gold.v_kpi_vigilance;").fetchall()
    assert len(vigi) == 1, "Expected exactly 1 row for v_kpi_vigilance"

    # 2. v_kpi_massifs
    massifs = db_conn.execute("SELECT * FROM gold.v_kpi_massifs;").fetchall()
    assert len(massifs) > 0, "v_kpi_massifs returned 0 rows"

    # 3. v_kpi_horaires
    horaires = db_conn.execute("SELECT * FROM gold.v_kpi_horaires;").fetchall()
    assert len(horaires) == 4, f"Expected 4 shift windows in v_kpi_horaires, got {len(horaires)}"

    # 4. v_kpi_communes_ranking
    top_commune = db_conn.execute(
        "SELECT rang, nom_commune, surface_totale_ha FROM gold.v_kpi_communes_ranking WHERE rang = 1;"
    ).fetchone()
    assert top_commune is not None, "v_kpi_communes_ranking must return rank 1"
    assert top_commune[0] == 1, f"Expected rank 1, got {top_commune[0]}"

    # 5. v_kpi_bilan_annuel
    bilan = db_conn.execute("SELECT * FROM gold.v_kpi_bilan_annuel;").fetchall()
    assert len(bilan) > 0, "v_kpi_bilan_annuel returned 0 rows"

    # 6. v_kpi_dynamique_mensuelle
    mensuel = db_conn.execute("SELECT * FROM gold.v_kpi_dynamique_mensuelle;").fetchall()
    assert len(mensuel) == 4, f"Expected 4 summer months in v_kpi_dynamique_mensuelle, got {len(mensuel)}"

    total_duration_ms = (time.perf_counter() - start_perf) * 1000.0
    assert total_duration_ms < 100.0, f"Querying all 6 views took {total_duration_ms:.2f} ms (expected < 100 ms)"


# =============================================================================
# Copernicus ERA5 FWI, 10-Year BDIFF, and Weekend Gates (Ticket #72)
# =============================================================================

def test_gate_r5_copernicus_fwi_completeness_and_bounds(db_conn):
    """Gate R5: Copernicus ERA5 FWI covers all 3,653 days (2016-2025) within physical bounds."""
    count = db_conn.execute("SELECT COUNT(*) FROM silver.copernicus_fwi_jour;").fetchone()[0]
    assert count == 3653, f"Expected 3,653 daily Copernicus rows (2016-2025), got {count}"

    anomalies = db_conn.execute(
        """
        SELECT COUNT(*)
        FROM silver.copernicus_fwi_jour
        WHERE fwi < 0.0
           OR ffmc < 0.0 OR ffmc > 101.0
           OR classe_danger_effis NOT IN (1, 2, 3, 4, 5, 6);
        """
    ).fetchone()[0]
    assert anomalies == 0, f"Gate R5 failed: {anomalies} out-of-bounds Copernicus FWI rows."


def test_gate_g3_copernicus_validation_and_10y_views(db_conn):
    """Gate G3: Cross-validation (2024-2025), 10-year vigilance, and weekday/weekend views are valid."""
    val_count = db_conn.execute("SELECT COUNT(*) FROM gold.v_validation_copernicus_mdf;").fetchone()[0]
    assert val_count >= 200, f"Expected >= 200 overlap days in v_validation_copernicus_mdf, got {val_count}"

    y10_count = db_conn.execute("SELECT COUNT(*) FROM gold.v_kpi_vigilance_10y;").fetchone()[0]
    assert y10_count == 10, f"Expected 10 annual summer rows (2016-2025), got {y10_count}"

    wk_count = db_conn.execute("SELECT COUNT(*) FROM gold.v_kpi_semaine_weekend;").fetchone()[0]
    assert wk_count == 2, f"Expected 2 rows (Semaine / Week-end), got {wk_count}"


def test_gate_r6_spatial_bridge_geo_communes(db_conn):
    """Gate R6: Official Gironde spatial bridge (geo.api.gouv.fr) covers 534 communes with valid GPS."""
    geo_count = db_conn.execute("SELECT COUNT(*) FROM silver.communes_geo_clean;").fetchone()[0]
    assert geo_count >= 530, f"Expected >= 530 Gironde communes in communes_geo_clean, got {geo_count}"

    out_of_box = db_conn.execute(
        """
        SELECT COUNT(*)
        FROM silver.communes_geo_clean
        WHERE latitude < 44.1 OR latitude > 45.7
           OR longitude < -1.4 OR longitude > 0.4;
        """
    ).fetchone()[0]
    assert out_of_box == 0, f"Gate R6 failed: {out_of_box} communes outside Gironde GPS bounding box."

    null_dim = db_conn.execute(
        "SELECT COUNT(*) FROM gold.dim_communes WHERE latitude IS NULL OR longitude IS NULL;"
    ).fetchone()[0]
    assert null_dim == 0, f"Gate R6 failed: {null_dim} communes in gold.dim_communes missing GPS."


