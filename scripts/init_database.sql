/*
=============================================================
Create Database Schemas for Medallion Architecture
=============================================================
Script Purpose:
    This script initializes the three core schemas in the
    analytical warehouse 'feux_foret_nouvelle_aquitaine.duckdb':
    - bronze: Raw ingested data exactly as collected from sources.
    - silver: Cleaned, validated, typed, and UTC standardized data.
    - gold  : Star schema dimensional models for decision support and dataviz.
=============================================================
*/

CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;
