# BEA Local Data Storage Structure

## Overview

This document defines the optimal directory structure for storing BEA economic data locally, based on comprehensive API analysis.

## Storage Requirements

**Total Estimated Size**: ~1.0 GB (full historical data)
- **NIPA**: 50-100 MB (251 tables × 3 frequencies)
- **RegionalIncome**: 100-200 MB (3,200 geographies × 55 years)
- **RegionalProduct**: 50-100 MB (400 geographies × 70 industries)
- **GDPbyIndustry**: 25-50 MB (104 industries × 77 years)
- **ITA**: 100-200 MB (879 indicators × 131 countries)
- **IIP**: 25-50 MB (100 components × 48 years)
- **FixedAssets**: 50-100 MB (109 tables × 99 years)
- **InputOutput**: 50-100 MB (15 tables × 5-year intervals)
- **MNE**: 50-100 MB (100 countries × 40 industries)
- **Others**: 100+ MB

## Recommended Directory Structure

```
bea_data/
├── metadata/
│   ├── datasets_catalog.json          # List of all datasets
│   ├── last_update.json                # Last update timestamps
│   ├── table_definitions.json          # Table metadata
│   └── api_parameters.json             # Cached parameter lists
│
├── national/
│   ├── nipa/                           # National Income & Product Accounts
│   │   ├── annual/
│   │   │   ├── gdp/
│   │   │   │   ├── T10105_1929-2024.parquet
│   │   │   │   ├── T10105_1929-2024.csv
│   │   │   │   └── metadata.json
│   │   │   ├── income/
│   │   │   └── expenditures/
│   │   ├── quarterly/
│   │   │   └── gdp/
│   │   │       ├── T10105_2020-2024.parquet
│   │   │       └── T10105_2020-2024.csv
│   │   ├── monthly/
│   │   └── tables_index.json           # Index of all NIPA tables
│   │
│   ├── ni_underlying/                  # NI Underlying Detail
│   │   ├── annual/
│   │   ├── quarterly/
│   │   └── tables_index.json
│   │
│   └── fixed_assets/                   # Fixed Assets
│       ├── equipment/
│       ├── structures/
│       ├── intellectual_property/
│       └── tables_index.json
│
├── regional/
│   ├── income/                         # Regional Income
│   │   ├── state/
│   │   │   ├── annual/
│   │   │   │   ├── all_states_1969-2024.parquet
│   │   │   │   ├── CA_1969-2024.parquet
│   │   │   │   ├── TX_1969-2024.parquet
│   │   │   │   └── by_state/
│   │   │   │       ├── AL.parquet
│   │   │   │       ├── AK.parquet
│   │   │   │       └── ...
│   │   ├── county/
│   │   │   └── annual/
│   │   │       ├── by_state/
│   │   │       │   ├── CA/
│   │   │       │   │   ├── los_angeles.parquet
│   │   │       │   │   └── san_francisco.parquet
│   │   │       │   └── TX/
│   │   │       └── all_counties.parquet
│   │   ├── metro/
│   │   │   └── annual/
│   │   └── geo_index.json              # Geographic area index
│   │
│   └── product/                        # Regional Product (GDP)
│       ├── state/
│       │   ├── total_gdp/
│       │   └── by_industry/
│       │       ├── all_states_all_industries.parquet
│       │       └── by_state/
│       ├── metro/
│       └── geo_index.json
│
├── industry/
│   ├── gdp_by_industry/                # GDP by Industry
│   │   ├── annual/
│   │   │   ├── all_industries_1947-2024.parquet
│   │   │   └── by_industry/
│   │   │       ├── manufacturing.parquet
│   │   │       ├── services.parquet
│   │   │       └── ...
│   │   ├── quarterly/
│   │   └── industry_index.json
│   │
│   ├── underlying_gdp/                 # Underlying GDP by Industry
│   │   └── annual/
│   │
│   └── input_output/                   # Input-Output Tables
│       ├── benchmark_years/
│       │   ├── 2017/
│       │   │   ├── make_table.parquet
│       │   │   ├── use_table.parquet
│       │   │   ├── requirements_table.parquet
│       │   │   └── metadata.json
│       │   ├── 2012/
│       │   └── 2007/
│       ├── annual/
│       └── io_index.json
│
├── international/
│   ├── transactions/                   # ITA
│   │   ├── annual/
│   │   │   ├── by_indicator/
│   │   │   │   ├── balance_goods.parquet
│   │   │   │   ├── balance_services.parquet
│   │   │   │   └── ...
│   │   │   └── by_country/
│   │   │       ├── all_countries.parquet
│   │   │       ├── china.parquet
│   │   │       ├── canada.parquet
│   │   │       └── ...
│   │   ├── quarterly/
│   │   ├── quarterly_sa/               # Seasonally adjusted
│   │   └── indicators_index.json
│   │
│   ├── investment_position/            # IIP
│   │   ├── annual/
│   │   ├── quarterly/
│   │   └── components_index.json
│   │
│   ├── services_trade/                 # IntlServTrade
│   │   ├── by_service_type/
│   │   ├── by_country/
│   │   └── services_index.json
│   │
│   └── mne/                            # Multinational Enterprises
│       ├── outward/                    # US companies abroad
│       │   ├── by_country/
│       │   └── by_industry/
│       ├── inward/                     # Foreign companies in US
│       │   ├── by_country/
│       │   └── by_industry/
│       └── mne_index.json
│
├── raw/                                # Raw API responses (optional)
│   ├── nipa/
│   │   └── 2024-01-27_T10105_Q_2024.json
│   ├── regional/
│   └── international/
│
└── processed/                          # Processed/cleaned data
    ├── timeseries/
    │   ├── gdp_quarterly.parquet
    │   ├── gdp_annual.parquet
    │   └── state_income_annual.parquet
    ├── panels/
    │   ├── state_gdp_panel.parquet
    │   └── industry_gdp_panel.parquet
    └── exports/
        └── latest_indicators.csv
```

## File Naming Conventions

### General Pattern
```
{identifier}_{start_year}-{end_year}.{format}
```

### Examples
- `T10105_1929-2024.parquet` - Full historical NIPA table
- `all_states_2020-2024.parquet` - Recent state data
- `balance_goods_1960-2024.parquet` - Trade indicator
- `manufacturing_1947-2024.parquet` - Industry GDP

### Metadata Files
```
{dataset}_index.json
{table_id}_metadata.json
last_update_{dataset}.json
```

## File Formats

### Primary Format: Parquet
**Recommended for all datasets**
- Compressed storage (~50-70% smaller than CSV)
- Fast read/write operations
- Preserves data types
- Compatible with Python (pandas, polars), R, Spark

### Secondary Format: CSV
**For compatibility and easy inspection**
- Key tables only
- Latest data (recent 5-10 years)
- Summary statistics

### Metadata: JSON
**For indices and metadata**
- Human-readable
- Easy to parse
- Version control friendly

## Data Organization Principles

### 1. By Hierarchy
```
dataset_type → dataset → frequency → category → files
```

### 2. By Frequency
- **annual/** - Annual data
- **quarterly/** - Quarterly data (and quarterly_sa for seasonally adjusted)
- **monthly/** - Monthly data
- **benchmark/** - 5-year benchmark tables

### 3. By Geography (Regional Data)
```
state → county → metro
```

### 4. By Subject (National Data)
```
gdp → income → expenditures → prices
```

### 5. By Time Range
- **Full historical**: 1929-2024 (or earliest-latest)
- **Recent**: Last 10 years
- **Current**: Last 2 years

## Index Files

### datasets_catalog.json
```json
{
  "last_updated": "2026-01-27",
  "datasets": [
    {
      "name": "NIPA",
      "description": "National Income and Product Accounts",
      "tables": 251,
      "frequencies": ["A", "Q", "M"],
      "year_range": "1929-2024",
      "local_path": "national/nipa/",
      "size_mb": 75
    }
  ]
}
```

### table_index.json (per dataset)
```json
{
  "dataset": "NIPA",
  "tables": [
    {
      "table_id": "T10105",
      "description": "Gross Domestic Product, Current Dollars",
      "line_items": 26,
      "frequencies": ["A", "Q"],
      "local_files": [
        "annual/gdp/T10105_1929-2024.parquet",
        "quarterly/gdp/T10105_2020-2024.parquet"
      ],
      "last_updated": "2026-01-27"
    }
  ]
}
```

### last_update.json
```json
{
  "NIPA": {
    "last_check": "2026-01-27T21:45:00",
    "last_download": "2026-01-27T21:30:00",
    "status": "up-to-date",
    "next_check": "2026-01-28T09:00:00"
  }
}
```

## Storage Optimization

### Compression Levels
- **Parquet**: snappy compression (default, good balance)
- **CSV**: gzip compression for archival
- **JSON**: pretty-print for metadata, compact for large indices

### Partitioning Strategy
Large datasets (>100k records) should be partitioned:
- **By year**: For very long time series
- **By geography**: For regional data with many areas
- **By industry**: For industry data with many sectors

Example:
```
regional/income/state/annual/
├── year=2020/
│   └── data.parquet
├── year=2021/
│   └── data.parquet
└── year=2022/
    └── data.parquet
```

### Update Strategy
- **Incremental updates**: Only download new/changed data
- **Version control**: Keep previous versions for major releases
- **Archival**: Move old versions to `archive/` directory

## Recommended Tools

### Python
```python
import pandas as pd
import pyarrow.parquet as pq

# Read
df = pd.read_parquet('bea_data/national/nipa/quarterly/gdp/T10105_2020-2024.parquet')

# Write
df.to_parquet('file.parquet', compression='snappy', index=False)
```

### R
```r
library(arrow)

# Read
df <- read_parquet('bea_data/national/nipa/quarterly/gdp/T10105_2020-2024.parquet')

# Write
write_parquet(df, 'file.parquet')
```

## Backup Strategy

### Local Backups
```
bea_data/
└── backups/
    ├── 2026-01-27_full_backup.tar.gz
    ├── 2026-01-20_incremental.tar.gz
    └── backup_log.json
```

### Cloud Sync (Optional)
- Sync to cloud storage (S3, Google Drive, OneDrive)
- Only sync parquet files (not raw JSON)
- Compress before upload

## Access Patterns

### Fast Access (Recommended)
```python
# Load pre-processed quarterly GDP
df = pd.read_parquet('bea_data/processed/timeseries/gdp_quarterly.parquet')
```

### Full Flexibility
```python
# Load specific NIPA table
df = pd.read_parquet('bea_data/national/nipa/quarterly/gdp/T10105_2020-2024.parquet')
```

### Latest Data
```python
# Keep a "latest" directory with most recent data
df = pd.read_parquet('bea_data/latest/gdp_latest.parquet')
```

## Disk Space Planning

### Minimal Setup (~100 MB)
- GDP data (NIPA T10105) - all frequencies
- State personal income - recent 10 years
- International trade - major indicators
- Fixed assets - summary tables

### Standard Setup (~500 MB)
- All NIPA tables - recent 20 years
- Regional income/product - recent 20 years
- GDP by industry - all years
- International data - major indicators all years
- Fixed assets - all tables

### Complete Setup (~1.0 GB)
- All datasets
- Full historical data
- All frequencies
- All geographies
- All industries/indicators

## Maintenance

### Regular Tasks
1. **Weekly**: Check for new data releases
2. **Monthly**: Update recent years data
3. **Quarterly**: Full GDP data refresh
4. **Annually**: Complete data refresh, cleanup old files

### Cleanup
- Remove duplicate downloads
- Archive data older than 10 years (optional)
- Compress rarely-accessed historical data

## Implementation Script

See `setup_data_structure.py` for automated directory creation and initialization.

---

**Last Updated**: January 27, 2026
**Version**: 1.0
