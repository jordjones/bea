#!/usr/bin/env python3
"""
Setup BEA Data Directory Structure
Creates the optimal directory structure for storing BEA data locally
"""

import os
from pathlib import Path
import json
from datetime import datetime

def create_directory_structure(base_path='bea_data'):
    """Create the complete directory structure"""

    print("=" * 80)
    print("BEA DATA STRUCTURE SETUP")
    print("=" * 80)

    directories = [
        # Metadata
        'metadata',

        # National data
        'national/nipa/annual/gdp',
        'national/nipa/annual/income',
        'national/nipa/annual/expenditures',
        'national/nipa/quarterly/gdp',
        'national/nipa/quarterly/income',
        'national/nipa/quarterly/expenditures',
        'national/nipa/monthly',

        'national/ni_underlying/annual',
        'national/ni_underlying/quarterly',

        'national/fixed_assets/equipment',
        'national/fixed_assets/structures',
        'national/fixed_assets/intellectual_property',

        # Regional data
        'regional/income/state/annual/by_state',
        'regional/income/county/annual/by_state',
        'regional/income/metro/annual',

        'regional/product/state/total_gdp',
        'regional/product/state/by_industry/by_state',
        'regional/product/metro',

        # Industry data
        'industry/gdp_by_industry/annual/by_industry',
        'industry/gdp_by_industry/quarterly/by_industry',

        'industry/underlying_gdp/annual',

        'industry/input_output/benchmark_years/2017',
        'industry/input_output/benchmark_years/2012',
        'industry/input_output/benchmark_years/2007',
        'industry/input_output/annual',

        # International data
        'international/transactions/annual/by_indicator',
        'international/transactions/annual/by_country',
        'international/transactions/quarterly/by_indicator',
        'international/transactions/quarterly/by_country',
        'international/transactions/quarterly_sa',

        'international/investment_position/annual',
        'international/investment_position/quarterly',

        'international/services_trade/by_service_type',
        'international/services_trade/by_country',

        'international/mne/outward/by_country',
        'international/mne/outward/by_industry',
        'international/mne/inward/by_country',
        'international/mne/inward/by_industry',

        # Raw and processed
        'raw/nipa',
        'raw/regional',
        'raw/international',
        'raw/industry',

        'processed/timeseries',
        'processed/panels',
        'processed/exports',

        # Backups and logs
        'backups',
        'logs',
        'latest',
    ]

    created_count = 0
    for directory in directories:
        full_path = Path(base_path) / directory
        full_path.mkdir(parents=True, exist_ok=True)
        created_count += 1
        if created_count % 10 == 0:
            print(f"  Created {created_count} directories...")

    print(f"\n✓ Created {created_count} directories")

    return base_path

def create_index_files(base_path='bea_data'):
    """Create initial index and metadata files"""

    print("\nCreating index files...")

    # Main datasets catalog
    datasets_catalog = {
        "last_updated": datetime.now().isoformat(),
        "version": "1.0",
        "total_datasets": 13,
        "datasets": [
            {
                "name": "NIPA",
                "description": "National Income and Product Accounts",
                "tables": 251,
                "frequencies": ["A", "Q", "M"],
                "year_range": "1929-2024",
                "local_path": "national/nipa/",
                "estimated_size_mb": 75,
                "priority": 1,
                "status": "not_downloaded"
            },
            {
                "name": "NIUnderlyingDetail",
                "description": "National Income Underlying Detail",
                "tables": 150,
                "frequencies": ["A", "Q"],
                "year_range": "1929-2024",
                "local_path": "national/ni_underlying/",
                "estimated_size_mb": 50,
                "priority": 3,
                "status": "not_downloaded"
            },
            {
                "name": "RegionalIncome",
                "description": "Regional Personal Income",
                "geographies": 3200,
                "frequencies": ["A"],
                "year_range": "1969-2024",
                "local_path": "regional/income/",
                "estimated_size_mb": 150,
                "priority": 2,
                "status": "not_downloaded"
            },
            {
                "name": "RegionalProduct",
                "description": "Regional GDP",
                "geographies": 400,
                "frequencies": ["A"],
                "year_range": "1997-2024",
                "local_path": "regional/product/",
                "estimated_size_mb": 75,
                "priority": 2,
                "status": "not_downloaded"
            },
            {
                "name": "GDPbyIndustry",
                "description": "GDP by Industry",
                "industries": 104,
                "frequencies": ["A", "Q"],
                "year_range": "1947-2024",
                "local_path": "industry/gdp_by_industry/",
                "estimated_size_mb": 40,
                "priority": 1,
                "status": "not_downloaded"
            },
            {
                "name": "ITA",
                "description": "International Transactions",
                "indicators": 879,
                "countries": 131,
                "frequencies": ["A", "Q", "QSA"],
                "year_range": "1960-2024",
                "local_path": "international/transactions/",
                "estimated_size_mb": 150,
                "priority": 4,
                "status": "not_downloaded"
            },
            {
                "name": "IIP",
                "description": "International Investment Position",
                "components": 100,
                "frequencies": ["A", "Q"],
                "year_range": "1976-2024",
                "local_path": "international/investment_position/",
                "estimated_size_mb": 40,
                "priority": 4,
                "status": "not_downloaded"
            },
            {
                "name": "FixedAssets",
                "description": "Fixed Assets",
                "tables": 109,
                "frequencies": ["A"],
                "year_range": "1925-2024",
                "local_path": "national/fixed_assets/",
                "estimated_size_mb": 75,
                "priority": 3,
                "status": "not_downloaded"
            },
            {
                "name": "InputOutput",
                "description": "Input-Output Tables",
                "tables": 15,
                "frequencies": ["Benchmark"],
                "year_range": "1997-2024",
                "local_path": "industry/input_output/",
                "estimated_size_mb": 75,
                "priority": 5,
                "status": "not_downloaded"
            },
            {
                "name": "MNE",
                "description": "Multinational Enterprises",
                "countries": 100,
                "industries": 40,
                "frequencies": ["A"],
                "year_range": "1999-2024",
                "local_path": "international/mne/",
                "estimated_size_mb": 75,
                "priority": 5,
                "status": "not_downloaded"
            }
        ]
    }

    # Save datasets catalog
    catalog_path = Path(base_path) / 'metadata' / 'datasets_catalog.json'
    with open(catalog_path, 'w') as f:
        json.dump(datasets_catalog, f, indent=2)
    print(f"  ✓ Created: {catalog_path}")

    # Last update tracking
    last_update = {
        "initialized": datetime.now().isoformat(),
        "datasets": {}
    }

    update_path = Path(base_path) / 'metadata' / 'last_update.json'
    with open(update_path, 'w') as f:
        json.dump(last_update, f, indent=2)
    print(f"  ✓ Created: {update_path}")

    # Download progress tracking
    progress = {
        "status": "initialized",
        "tier_completed": 0,
        "total_tiers": 6,
        "requests_made": 0,
        "estimated_total_requests": 1250,
        "data_downloaded_mb": 0,
        "estimated_total_mb": 1200,
        "started": None,
        "last_updated": datetime.now().isoformat()
    }

    progress_path = Path(base_path) / 'metadata' / 'download_progress.json'
    with open(progress_path, 'w') as f:
        json.dump(progress, f, indent=2)
    print(f"  ✓ Created: {progress_path}")

    # Create README
    readme_content = """# BEA Data Directory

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
Created: {}
""".format(datetime.now().strftime("%Y-%m-%d"))

    readme_path = Path(base_path) / 'README.md'
    with open(readme_path, 'w') as f:
        f.write(readme_content)
    print(f"  ✓ Created: {readme_path}")

def create_gitignore(base_path='bea_data'):
    """Create .gitignore for data directory"""

    gitignore_content = """# BEA Data Directory - Git Ignore

# Large data files
*.parquet
*.csv
*.h5
*.feather

# Raw API responses
raw/

# Backups
backups/
*.tar.gz
*.zip

# Logs
logs/
*.log

# Temporary files
*.tmp
.DS_Store

# Keep structure
!.gitkeep
!README.md

# Keep metadata
!metadata/datasets_catalog.json
!metadata/last_update.json
!metadata/download_progress.json
"""

    gitignore_path = Path(base_path) / '.gitignore'
    with open(gitignore_path, 'w') as f:
        f.write(gitignore_content)
    print(f"  ✓ Created: {gitignore_path}")

def main():
    """Main setup execution"""

    base_path = 'bea_data'

    print(f"\nSetup directory: {Path(base_path).absolute()}")
    print()

    # Create directory structure
    create_directory_structure(base_path)

    # Create index files
    create_index_files(base_path)

    # Create .gitignore
    create_gitignore(base_path)

    print("\n" + "=" * 80)
    print("SETUP COMPLETE")
    print("=" * 80)
    print(f"\n✓ Directory structure created at: {Path(base_path).absolute()}")
    print(f"✓ Index files initialized")
    print(f"✓ Ready for data download")
    print(f"\nNext steps:")
    print(f"  1. Review: {base_path}/metadata/datasets_catalog.json")
    print(f"  2. Run: python3 download_bea_data.py --tier 1")
    print(f"  3. Check: {base_path}/metadata/download_progress.json")
    print()

if __name__ == "__main__":
    main()
