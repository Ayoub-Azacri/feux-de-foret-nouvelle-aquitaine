"""Automated ingestion pipeline for raw authority datasets (Bronze layer).

Downloads datasets for:
1. BDIFF - Wildfire incident history (2022-2026).
2. Météo des forêts - Daily forest fire danger levels (2024-2026).
3. Météo-France - Hourly meteorological stations for Gironde (2020-2026).
4. IGN BD Forêt V2 - Forest vegetation classification for Gironde.
"""

from __future__ import annotations

import argparse
import logging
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

DATA_SOURCES = {
    "bdiff": [
        {
            "name": "BDIFF Wildfire Incidents (2022-2026)",
            "url": "https://bdiff.agriculture.gouv.fr/incendies/zip",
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


def download_file(
    url: str,
    target_path: Path,
    verify_ssl: bool = True,
    force: bool = False,
    extract_zip: bool = False,
    extract_7z: bool = False,
) -> bool:
    """Download a remote file into the target directory with idempotency and atomic rename.

    Args:
        url: Remote HTTP(S) URL.
        target_path: Destination file path.
        verify_ssl: Whether to verify SSL certificates.
        force: If True, redownload even if target file already exists.
        extract_zip: If True and file is a zip archive, extract contents to target directory.
        extract_7z: If True and file is a 7z archive, extract contents to target directory.

    Returns:
        True if download or existence verification succeeds, False otherwise.
    """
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
        # Initial handshake for portals that set session cookies
        session.headers.update(
            {"User-Agent": "Mozilla/5.0 (compatible; SDIS33-DataPipeline/1.0)"}
        )

        with session.get(url, stream=True, timeout=90, verify=verify_ssl) as response:
            response.raise_for_status()
            with open(temp_path, "wb") as output_file:
                for chunk in response.iter_content(chunk_size=65536):
                    if chunk:
                        output_file.write(chunk)

        # Atomic replacement to guarantee file integrity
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
        # Check if already extracted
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
    """Execute ingestion for configured data sources.

    Args:
        raw_dir: Path to Bronze raw data directory.
        selected_source: Name of source group or 'all'.
        force: Whether to overwrite existing files.

    Returns:
        True if all requested downloads succeeded, False if any failed.
    """
    raw_dir.mkdir(parents=True, exist_ok=True)
    all_success = True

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
        choices=["all", "bdiff", "mdf", "meteo", "bdforet"],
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
    else:
        logger.error("One or more sources failed to download.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
