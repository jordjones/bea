# BEA Data Directory

This directory contains Bureau of Economic Analysis (BEA) economic data.

## Structure

- `metadata/` - Indices, catalogs, and tracking files
- `national/` - National-level economic data (GDP, income, assets)
- `regional/` - State, county, and metro area data
- `industry/` - Industry-level GDP and input-output tables
- `international/` - Trade, investment, and multinational data
- `processed/` - Pre-processed datasets for quick analysis
- `latest/` - Most recent data for each indicator
- `raw/` - Raw API responses (optional)
- `backups/` - Backup archives
- `logs/` - Download and update logs

## Usage

See the main repository README and documentation for usage instructions.

## Updates

Check `metadata/last_update.json` for data freshness.
Run update scripts to refresh data.

## Size

Total size varies based on download tier:
- Tier 1 (Core): ~150 MB
- Tiers 1-4 (Standard): ~700 MB
- All Tiers (Complete): ~1.2 GB

---
Created: 2026-01-27
