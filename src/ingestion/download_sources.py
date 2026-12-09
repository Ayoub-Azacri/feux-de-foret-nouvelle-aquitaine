"""Automated ingestion pipeline for raw authority datasets (Bronze layer).

Downloads datasets for:
1. BDIFF - Wildfire incident history (2016-2025, 10-year archive).
2. Météo des forêts - Daily forest fire danger levels (2024-2026).
3. Météo-France - Hourly meteorological stations for Gironde (2020-2026).
4. IGN BD Forêt V2 - Forest vegetation classification for Gironde.
5. Copernicus ERA5 FWI - Daily Gironde reanalysis (2016-2025) with official
   Canadian Fire Weather Index (Van Wagner 1987 / EFFIS danger classes).
"""

from __future__ import annotations

import argparse
import csv
import logging
import math
from pathlib import Path
import sys
import zipfile

import requests
import urllib3

# Suppress SSL certificate warnings when querying ministry servers with custom CAs
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("ingestion")

BDIFF_START_DATE = "01/01/2016"
BDIFF_END_DATE = "31/12/2025"

COPERNICUS_ERA5_START = "2016-01-01"
COPERNICUS_ERA5_END = "2025-12-31"
# Gironde forest centroid (Cestas / Landes de Gascogne, Department 33)
GIRONDE_LAT = 44.74
GIRONDE_LON = -0.68
GEO_COMMUNES_URL = (
    "https://geo.api.gouv.fr/departements/33/communes"
    "?fields=code,nom,centre,surface,population&format=json"
)

DATA_SOURCES = {
    "bdiff": [
        {
            "name": f"BDIFF Wildfire Incidents ({BDIFF_START_DATE} - {BDIFF_END_DATE})",
            "url": "https://bdiff.agriculture.gouv.fr/incendies/zip",
            "handshake_url": (
                "https://bdiff.agriculture.gouv.fr/incendies"
                f"?if%5BdateAlerteDeb%5D%5Bdate%5D={BDIFF_START_DATE.replace('/', '%2F')}"
                f"&if%5BdateAlerteFin%5D%5Bdate%5D={BDIFF_END_DATE.replace('/', '%2F')}"
                "&if%5Bfr%5D=1&if%5Bsubmit%5D="
            ),
            "filename": "bdiff_incendies.zip",
            "verify_ssl": False,
            "extract_zip": True,
        }
    ],
    "mdf": [
        {
            "name": "Météo des forêts 2024",
            "url": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2024.csv.gz",
            "filename": "mdf_2024.csv.gz",
            "verify_ssl": True,
            "extract_zip": False,
        },
        {
            "name": "Météo des forêts 2025",
            "url": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2025.csv.gz",
            "filename": "mdf_2025.csv.gz",
            "verify_ssl": True,
            "extract_zip": False,
        },
        {
            "name": "Météo des forêts 2026",
            "url": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/BULLETIN/MDF/mdf_2026.csv.gz",
            "filename": "mdf_2026.csv.gz",
            "verify_ssl": True,
            "extract_zip": False,
        },
    ],
    "meteo": [
        {
            "name": "Météo-France Hourly Gironde D033 (2020-2024)",
            "url": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/synchro_ftp/BASE/HOR/H_33_previous-2020-2024.csv.gz",
            "filename": "H_33_previous-2020-2024.csv.gz",
            "verify_ssl": True,
            "extract_zip": False,
        },
        {
            "name": "Météo-France Hourly Gironde D033 (2025-2026)",
            "url": "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/synchro_ftp/BASE/HOR/H_33_latest-2025-2026.csv.gz",
            "filename": "H_33_latest-2025-2026.csv.gz",
            "verify_ssl": True,
            "extract_zip": False,
        },
    ],
    "bdforet": [
        {
            "name": "IGN BD Forêt V2 Gironde D033",
            "url": "https://data.geopf.fr/telechargement/download/BDFORET/BDFORET_2-0__SHP_LAMB93_D033_2017-05-10/BDFORET_2-0__SHP_LAMB93_D033_2017-05-10.7z",
            "filename": "BDFORET_2-0__SHP_LAMB93_D033_2017-05-10.7z",
            "verify_ssl": True,
            "extract_zip": False,
            "extract_7z": True,
        }
    ],
}


def _compute_fwi_step(
    temp_c: float,
    rh_pct: float,
    wind_kmh: float,
    rain_mm: float,
    month: int,
    ffmc_prev: float,
    dmc_prev: float,
    dc_prev: float,
) -> tuple[float, float, float, float, float, float]:
    """Compute one daily step of the Canadian Fire Weather Index (Van Wagner 1987).

    Uses standard Northern Hemisphere day-length factors for latitude ~45N (Gironde).
    """
    rh = max(1.0, min(100.0, rh_pct))
    wind = max(0.0, wind_kmh)
    rain = max(0.0, rain_mm)

    # 1. Fine Fuel Moisture Code (FFMC)
    mo = 147.2 * (101.0 - ffmc_prev) / (59.5 + ffmc_prev)
    if rain > 0.5:
        rf = rain - 0.5
        if mo <= 150.0:
            mr = mo + 42.5 * rf * math.exp(-100.0 / (251.0 - mo)) * (1.0 - math.exp(-6.93 / rf))
        else:
            mr = (
                mo
                + 42.5 * rf * math.exp(-100.0 / (251.0 - mo)) * (1.0 - math.exp(-6.93 / rf))
                + 0.0015 * ((mo - 150.0) ** 2) * math.sqrt(rf)
            )
        mo = min(250.0, mr)

    ed = (
        0.942 * (rh ** 0.679)
        + 11.0 * math.exp((rh - 100.0) / 10.0)
        + 0.18 * (21.1 - temp_c) * (1.0 - math.exp(-0.115 * rh))
    )
    if mo > ed:
        ko = 0.424 * (1.0 - (rh / 100.0) ** 1.7) + 0.0694 * math.sqrt(wind) * (
            1.0 - (rh / 100.0) ** 8
        )
        kd = ko * 0.581 * math.exp(0.0365 * temp_c)
        m = ed + (mo - ed) * (10.0 ** (-kd))
    else:
        ew = (
            0.618 * (rh ** 0.753)
            + 10.0 * math.exp((rh - 100.0) / 10.0)
            + 0.18 * (21.1 - temp_c) * (1.0 - math.exp(-0.115 * rh))
        )
        if mo < ew:
            k1 = 0.424 * (1.0 - ((100.0 - rh) / 100.0) ** 1.7) + 0.0694 * math.sqrt(wind) * (
                1.0 - ((100.0 - rh) / 100.0) ** 8
            )
            kw = k1 * 0.581 * math.exp(0.0365 * temp_c)
            m = ew - (ew - mo) * (10.0 ** (-kw))
        else:
            m = mo

    ffmc = max(0.0, min(101.0, 59.5 * (250.0 - m) / (147.2 + m)))

    # 2. Duff Moisture Code (DMC)
    el_factors = [6.5, 7.5, 9.0, 12.8, 13.9, 13.9, 12.4, 10.9, 9.4, 8.0, 7.0, 6.0]
    t_dmc = max(-1.1, temp_c)
    if rain > 1.5:
        re = 0.92 * rain - 1.27
        mo_dmc = 20.0 + math.exp(5.6348 - dmc_prev / 43.43)
        if dmc_prev <= 33.0:
            b = 100.0 / (0.5 + 0.3 * dmc_prev)
        elif dmc_prev <= 65.0:
            b = 14.0 - 1.3 * math.log(dmc_prev)
        else:
            b = 6.2 * math.log(dmc_prev) - 17.2
        mr_dmc = mo_dmc + 1000.0 * re / (48.77 + b * re)
        pr = max(0.0, 244.72 - 43.43 * math.log(mr_dmc - 20.0))
    else:
        pr = dmc_prev
    k_dmc = 1.894 * (t_dmc + 1.1) * (100.0 - rh) * el_factors[month - 1] * 1e-6
    dmc = max(0.0, pr + 100.0 * k_dmc)

    # 3. Drought Code (DC)
    lf_factors = [-1.6, -1.6, -1.6, 0.9, 3.8, 5.8, 6.4, 5.0, 2.4, 0.4, -1.6, -1.6]
    t_dc = max(-2.8, temp_c)
    if rain > 2.8:
        rd = 0.83 * rain - 1.27
        qo = 800.0 * math.exp(-dc_prev / 400.0)
        qr = qo + 3.937 * rd
        dr = max(0.0, 400.0 * math.log(800.0 / qr))
    else:
        dr = dc_prev
    v_dc = max(0.0, 0.36 * (t_dc + 2.8) + lf_factors[month - 1])
    dc = max(0.0, dr + 0.5 * v_dc)

    # 4. Initial Spread Index (ISI)
    fw = math.exp(0.05039 * wind)
    ff = 91.9 * math.exp(-0.1386 * m) * (1.0 + (m ** 5.31) / 4.93e7)
    isi = 0.208 * fw * ff

    # 5. Buildup Index (BUI)
    if dmc <= 0.4 * dc:
        bui = 0.8 * dmc * dc / (dmc + 0.4 * dc) if (dmc + 0.4 * dc) > 0 else 0.0
    else:
        bui = dmc - (1.0 - 0.8 * dc / (dmc + 0.4 * dc)) * (0.92 + (0.0114 * dmc) ** 1.7)
    bui = max(0.0, bui)

    # 6. Fire Weather Index (FWI)
    if bui <= 80.0:
        fd = 0.626 * (bui ** 0.809) + 2.0
    else:
        fd = 1000.0 / (25.0 + 108.64 * math.exp(-0.023 * bui))
    b_fwi = 0.1 * isi * fd
    fwi = math.exp(2.72 * (0.434 * math.log(b_fwi)) ** 0.647) if b_fwi > 1.0 else b_fwi

    return ffmc, dmc, dc, isi, bui, max(0.0, fwi)


def _effis_danger_class(fwi: float) -> tuple[int, str]:
    """Map FWI score to official Copernicus EFFIS 6-level fire danger classes."""
    if fwi < 5.2:
        return 1, "Very Low"
    if fwi < 11.2:
        return 2, "Low"
    if fwi < 21.3:
        return 3, "Moderate"
    if fwi < 38.0:
        return 4, "High"
    if fwi < 50.0:
        return 5, "Very High"
    return 6, "Extreme"


def ingest_copernicus_era5_fwi(raw_dir: Path, force: bool = False) -> bool:
    """Fetch keyless Copernicus ERA5 daily reanalysis for Gironde and compute Canadian FWI."""
    target_path = raw_dir / "copernicus_era5_fwi_33_2016_2025.csv"
    if target_path.exists() and target_path.stat().st_size > 0 and not force:
        size_kb = target_path.stat().st_size / 1024.0
        logger.info("[EXISTS] %s (%.1f KB) -> skipping", target_path.name, size_kb)
        return True

    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={GIRONDE_LAT}&longitude={GIRONDE_LON}"
        f"&start_date={COPERNICUS_ERA5_START}&end_date={COPERNICUS_ERA5_END}"
        "&daily=temperature_2m_max,relative_humidity_2m_min,wind_speed_10m_max,precipitation_sum"
        "&models=era5&timezone=UTC"
    )
    logger.info("[DOWNLOADING] Copernicus ERA5 (2016-2025) for Gironde from %s", url)

    temp_path = target_path.with_suffix(".csv.part")
    try:
        resp = requests.get(
            url,
            timeout=60,
            headers={"User-Agent": "Mozilla/5.0 (compatible; SDIS33-DataPipeline/1.3)"},
        )
        resp.raise_for_status()
        payload = resp.json()
        daily = payload["daily"]

        ffmc, dmc, dc = 85.0, 6.0, 15.0
        with open(temp_path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(
                [
                    "date_jour",
                    "num_dep",
                    "latitude",
                    "longitude",
                    "temperature_max_c",
                    "humidite_min_pct",
                    "vent_max_kmh",
                    "pluie_mm",
                    "ffmc",
                    "dmc",
                    "dc",
                    "isi",
                    "bui",
                    "fwi",
                    "classe_danger_effis",
                    "libelle_danger_effis",
                ]
            )
            for dt, tmax, rhmin, wmax, rain in zip(
                daily["time"],
                daily["temperature_2m_max"],
                daily["relative_humidity_2m_min"],
                daily["wind_speed_10m_max"],
                daily["precipitation_sum"],
            ):
                month = int(dt[5:7])
                t_val = 15.0 if tmax is None else float(tmax)
                rh_val = 60.0 if rhmin is None else float(rhmin)
                w_val = 10.0 if wmax is None else float(wmax)
                r_val = 0.0 if rain is None else float(rain)
                ffmc, dmc, dc, isi, bui, fwi = _compute_fwi_step(
                    t_val, rh_val, w_val, r_val, month, ffmc, dmc, dc
                )
                cls_id, cls_label = _effis_danger_class(fwi)
                writer.writerow(
                    [
                        dt,
                        "33",
                        GIRONDE_LAT,
                        GIRONDE_LON,
                        round(t_val, 2),
                        round(rh_val, 1),
                        round(w_val, 2),
                        round(r_val, 2),
                        round(ffmc, 2),
                        round(dmc, 2),
                        round(dc, 2),
                        round(isi, 2),
                        round(bui, 2),
                        round(fwi, 2),
                        cls_id,
                        cls_label,
                    ]
                )

        temp_path.replace(target_path)
        logger.info(
            "[DONE] %s written (%d daily rows)", target_path.name, len(daily["time"])
        )
        return True
    except Exception as exc:
        logger.error("[ERROR] Failed to ingest Copernicus ERA5 FWI: %s", exc)
        if temp_path.exists():
            temp_path.unlink()
        return False


def ingest_geo_communes(raw_dir: Path, force: bool = False) -> bool:
    """Fetch official Gironde (33) commune GPS centroids from geo.api.gouv.fr."""
    target_path = raw_dir / "communes_gironde_33_geo.csv"
    if target_path.exists() and target_path.stat().st_size > 0 and not force:
        size_kb = target_path.stat().st_size / 1024.0
        logger.info("[EXISTS] %s (%.1f KB) -> skipping", target_path.name, size_kb)
        return True

    logger.info("[DOWNLOADING] Gironde commune GPS centroids from %s", GEO_COMMUNES_URL)
    temp_path = target_path.with_suffix(".csv.part")
    try:
        resp = requests.get(
            GEO_COMMUNES_URL,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; SDIS33-DataPipeline/1.5)"},
        )
        resp.raise_for_status()
        communes = resp.json()
        with open(temp_path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(
                [
                    "code_insee",
                    "nom_commune",
                    "num_dep",
                    "latitude",
                    "longitude",
                    "surface_commune_ha",
                    "population",
                ]
            )
            for item in communes:
                coords = (item.get("centre") or {}).get("coordinates") or [GIRONDE_LON, GIRONDE_LAT]
                lon, lat = float(coords[0]), float(coords[1])
                writer.writerow(
                    [
                        str(item["code"]).zfill(5),
                        str(item["nom"]).strip(),
                        "33",
                        round(lat, 6),
                        round(lon, 6),
                        round(float(item.get("surface") or 0.0), 2),
                        int(item.get("population") or 0),
                    ]
                )
        temp_path.replace(target_path)
        logger.info("[DONE] %s written (%d Gironde communes)", target_path.name, len(communes))
        return True
    except Exception as exc:
        logger.error("[ERROR] Failed to ingest Gironde geo communes: %s", exc)
        if temp_path.exists():
            temp_path.unlink()
        return False


def download_file(
    url: str,
    target_path: Path,
    verify_ssl: bool = True,
    force: bool = False,
    extract_zip: bool = False,
    extract_7z: bool = False,
    handshake_url: str | None = None,
) -> bool:
    """Download a remote file into the target directory with idempotency and atomic rename."""
    target_path.parent.mkdir(parents=True, exist_ok=True)

    if target_path.exists() and target_path.stat().st_size > 0 and not force:
        size_mb = target_path.stat().st_size / (1024 * 1024)
        logger.info("[EXISTS] %s (%.2f MB) -> skipping", target_path.name, size_mb)
        if extract_zip and target_path.suffix.lower() == ".zip":
            _extract_zip(target_path, target_path.parent)
        if extract_7z and target_path.suffix.lower() == ".7z":
            _extract_7z(target_path, target_path.parent / "bd_foret")
        return True

    temp_path = target_path.with_suffix(target_path.suffix + ".part")
    logger.info("[DOWNLOADING] %s from %s", target_path.name, url)

    try:
        session = requests.Session()
        session.headers.update(
            {"User-Agent": "Mozilla/5.0 (compatible; SDIS33-DataPipeline/1.3)"}
        )

        # Apply portal session filter (e.g. BDIFF 2016-2025 date window) before ZIP download
        if handshake_url:
            logger.info("[SESSION FILTER] %s", handshake_url)
            hs_resp = session.get(handshake_url, timeout=60, verify=verify_ssl)
            hs_resp.raise_for_status()

        with session.get(url, stream=True, timeout=90, verify=verify_ssl) as response:
            response.raise_for_status()
            with open(temp_path, "wb") as output_file:
                for chunk in response.iter_content(chunk_size=65536):
                    if chunk:
                        output_file.write(chunk)

        temp_path.replace(target_path)
        size_mb = target_path.stat().st_size / (1024 * 1024)
        logger.info("[DONE] %s downloaded successfully (%.2f MB)", target_path.name, size_mb)

        if extract_zip and target_path.suffix.lower() == ".zip":
            _extract_zip(target_path, target_path.parent)
        if extract_7z and target_path.suffix.lower() == ".7z":
            _extract_7z(target_path, target_path.parent / "bd_foret")

        return True

    except Exception as exc:
        logger.error("[ERROR] Failed to download %s: %s", target_path.name, exc)
        if temp_path.exists():
            temp_path.unlink()
        return False


def _extract_zip(zip_path: Path, output_dir: Path) -> None:
    """Extract a zip archive into the output directory."""
    try:
        logger.info("[EXTRACTING ZIP] %s into %s", zip_path.name, output_dir)
        with zipfile.ZipFile(zip_path, "r") as archive:
            archive.extractall(output_dir)
        logger.info("[DONE] Extracted %s successfully", zip_path.name)
    except Exception as exc:
        logger.error("[ERROR] Failed to extract %s: %s", zip_path.name, exc)


def _extract_7z(archive_path: Path, output_dir: Path) -> None:
    """Extract a 7z archive into the output directory using py7zr."""
    try:
        import py7zr

        output_dir.mkdir(parents=True, exist_ok=True)
        if any(output_dir.glob("**/*.shp")):
            logger.info("[EXISTS] %s already extracted in %s", archive_path.name, output_dir)
            return

        logger.info("[EXTRACTING 7Z] %s into %s", archive_path.name, output_dir)
        with py7zr.SevenZipFile(archive_path, mode="r") as archive:
            all_files = archive.getnames()
            shape_files = [f for f in all_files if "FORMATION_VEGETALE" in f]
            archive.extract(targets=shape_files, path=output_dir)
        logger.info("[DONE] Extracted %s successfully", archive_path.name)
    except Exception as exc:
        logger.error("[ERROR] Failed to extract 7z archive %s: %s", archive_path.name, exc)


def ingest_sources(
    raw_dir: Path,
    selected_source: str = "all",
    force: bool = False,
) -> bool:
    """Execute ingestion for configured data sources."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    all_success = True

    if selected_source in ("all", "copernicus_era5"):
        logger.info("=== Processing source group: copernicus_era5 ===")
        if not ingest_copernicus_era5_fwi(raw_dir, force=force):
            all_success = False
        if selected_source == "copernicus_era5":
            return all_success

    if selected_source in ("all", "geo_communes"):
        logger.info("=== Processing source group: geo_communes ===")
        if not ingest_geo_communes(raw_dir, force=force):
            all_success = False
        if selected_source == "geo_communes":
            return all_success

    sources_to_run = (
        DATA_SOURCES.items()
        if selected_source == "all"
        else [(selected_source, DATA_SOURCES.get(selected_source, []))]
    )

    for group_name, items in sources_to_run:
        logger.info("=== Processing source group: %s ===", group_name)
        for item in items:
            dest_file = raw_dir / item["filename"]
            success = download_file(
                url=item["url"],
                target_path=dest_file,
                verify_ssl=item.get("verify_ssl", True),
                force=force,
                extract_zip=item.get("extract_zip", False),
                extract_7z=item.get("extract_7z", False),
                handshake_url=item.get("handshake_url"),
            )
            if not success:
                all_success = False

    return all_success


def main() -> int:
    """CLI entry point for raw source ingestion."""
    parser = argparse.ArgumentParser(
        description="Ingest authority raw datasets for SDIS 33 wildfire pipeline."
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=Path("data/raw"),
        help="Target directory for Bronze raw files (default: data/raw)",
    )
    parser.add_argument(
        "--source",
        choices=["all", "bdiff", "mdf", "meteo", "bdforet", "copernicus_era5", "geo_communes"],
        default="all",
        help="Select specific data source to download (default: all)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force redownload even if files already exist",
    )

    args = parser.parse_args()
    success = ingest_sources(
        raw_dir=args.raw_dir,
        selected_source=args.source,
        force=args.force,
    )

    if success:
        logger.info("All sources ingested successfully into %s.", args.raw_dir)
        return 0
    logger.error("One or more sources failed to download.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
