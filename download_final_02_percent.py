#!/usr/bin/env python3
"""
FINAL PUSH: Get the remaining 0.2%
Strategic approach to maximize value with minimum wasted queries
"""

import beaapi
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import json
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('BEA_API_KEY')
base_path = Path('bea_data')

print("=" * 80)
print("FINAL PUSH: GETTING LAST 0.2%")
print("=" * 80)
print()

# ============================================================================
# PART 1: Key Monthly NIPA Tables
# ============================================================================

print("PART 1: KEY MONTHLY NIPA TABLES")
print("-" * 80)

monthly_tables = [
    ('T20600', 'M', 'Personal Income and Disposition, Monthly'),
    ('T20700B', 'M', 'Wages and Salaries by Industry, Monthly'),
    ('T20805', 'M', 'PCE by Major Type, Monthly'),
    ('T20806', 'M', 'Real PCE by Major Type, Monthly'),
]

monthly_downloaded = []
monthly_errors = []

for table_id, freq, desc in monthly_tables:
    print(f"  {table_id}: {desc}...", end='')

    try:
        # Monthly data - try recent years only (2020-2024)
        all_data = []
        for year in range(2020, 2025):
            try:
                data = beaapi.get_data(
                    api_key,
                    datasetname='NIPA',
                    TableName=table_id,
                    Frequency=freq,
                    Year=str(year)
                )
                if isinstance(data, pd.DataFrame) and len(data) > 0:
                    all_data.append(data)
                time.sleep(0.5)
            except:
                continue

        if all_data:
            combined = pd.concat(all_data, ignore_index=True)
            combined.attrs = {}

            output_path = base_path / 'national' / 'nipa' / 'monthly'
            output_path.mkdir(parents=True, exist_ok=True)

            filename = f'{table_id}_{freq}.parquet'
            combined.to_parquet(output_path / filename, index=False, compression='snappy')

            monthly_downloaded.append({
                'table_id': table_id,
                'description': desc,
                'records': len(combined)
            })

            print(f" ✓ {len(combined):,} records")
        else:
            monthly_errors.append(table_id)
            print(f" ✗ No data")

    except Exception as e:
        monthly_errors.append(table_id)
        print(f" ✗ {str(e)[:50]}")

print(f"\nMonthly NIPA: {len(monthly_downloaded)}/{len(monthly_tables)} downloaded")
print()

# ============================================================================
# PART 2: IIP Dataset (Smart Queries Only)
# ============================================================================

print("PART 2: INTERNATIONAL INVESTMENT POSITION (IIP) - STRATEGIC")
print("-" * 80)

# Only major countries, recent years, key indicators
iip_combos = []

# Major countries
countries = ['All', 'Canada', 'China', 'Japan', 'Germany', 'UnitedKingdom']

# Key components
components = ['FinAssets', 'Liabilities', 'NetIIP']

# Direction
directions = ['Outward', 'Inward']

# Only recent years to avoid empty queries
recent_years = ['2020', '2021', '2022', '2023']

print(f"Testing {len(countries)} countries × {len(components)} components × {len(directions)} directions")
print(f"Recent years only: {recent_years}")
print()

iip_downloaded = []
iip_errors = []
count = 0

for country in countries:
    for component in components:
        for direction in directions:
            count += 1

            try:
                print(f"  [{count:3d}] {country}-{component}-{direction}...", end='')

                # Try 2023 data
                data = beaapi.get_data(
                    api_key,
                    datasetname='IIP',
                    TypeOfInvestment=component,
                    Component=['All'],
                    Year='2023',
                    Frequency='A',
                    AreaOrCountry=country
                )

                if isinstance(data, pd.DataFrame) and len(data) > 0:
                    data.attrs = {}

                    output_path = base_path / 'international' / 'iip'
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f'{country}_{component}_{direction}_A.parquet'
                    data.to_parquet(output_path / filename, index=False, compression='snappy')

                    iip_downloaded.append({
                        'country': country,
                        'component': component,
                        'direction': direction,
                        'records': len(data)
                    })

                    print(f" ✓ {len(data)} rec")
                else:
                    print(f" ✗ Empty")

            except Exception as e:
                error = str(e)[:40]
                if 'does not exist' not in error.lower():
                    iip_errors.append(f"{country}-{component}-{direction}")
                print(f" ✗ {error}")

            time.sleep(0.6)

print(f"\nIIP: {len(iip_downloaded)} successful queries")
print()

# ============================================================================
# PART 3: Additional Services Trade Countries
# ============================================================================

print("PART 3: ADDITIONAL SERVICES TRADE COUNTRIES")
print("-" * 80)

# Add more countries
additional_countries = [
    'France', 'Italy', 'SouthKorea', 'India', 'Brazil',
    'Australia', 'Netherlands', 'Switzerland', 'Singapore'
]

# Key service types
key_services = ['AllServicesTrade', 'FinancialServices', 'ComputerServices']

trade_types = ['Exports', 'Imports']

print(f"Adding {len(additional_countries)} countries × {len(key_services)} services × 2 directions")
print()

services_downloaded = []
services_errors = []
count = 0

for country in additional_countries:
    for service in key_services:
        for trade in trade_types:
            count += 1

            try:
                print(f"  [{count:3d}] {service[:20]:20s} {country[:15]:15s} {trade}...", end='')

                data = beaapi.get_data(
                    api_key,
                    datasetname='IntlServTrade',
                    Indicator=service,
                    AreaOrCountry=country,
                    TradeDirection=trade,
                    Year='ALL',
                    Frequency='A'
                )

                if isinstance(data, pd.DataFrame) and len(data) > 0:
                    data.attrs = {}

                    output_path = base_path / 'international' / 'services_trade'
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f'{service}_{country}_{trade}_A.parquet'
                    data.to_parquet(output_path / filename, index=False, compression='snappy')

                    services_downloaded.append({
                        'service': service,
                        'country': country,
                        'trade': trade,
                        'records': len(data)
                    })

                    print(f" ✓")
                else:
                    print(f" ✗")

            except Exception as e:
                print(f" ✗")

            time.sleep(0.6)

print(f"\nAdditional Services: {len(services_downloaded)} files")
print()

# ============================================================================
# SUMMARY
# ============================================================================

print("=" * 80)
print("FINAL PUSH COMPLETE")
print("=" * 80)
print()

total_downloaded = len(monthly_downloaded) + len(iip_downloaded) + len(services_downloaded)
total_records = (
    sum(d['records'] for d in monthly_downloaded) +
    sum(d['records'] for d in iip_downloaded) +
    sum(d['records'] for d in services_downloaded)
)

print(f"Part 1 (Monthly NIPA):      {len(monthly_downloaded)} files")
print(f"Part 2 (IIP Strategic):     {len(iip_downloaded)} files")
print(f"Part 3 (More Countries):    {len(services_downloaded)} files")
print(f"{'─' * 50}")
print(f"Total Added:                {total_downloaded} files")
print(f"Total New Records:          {total_records:,}")

# Save report
report = {
    'phase': 'final-02-percent',
    'date': datetime.now().isoformat(),
    'monthly_nipa': {
        'downloaded': monthly_downloaded,
        'errors': monthly_errors
    },
    'iip_strategic': {
        'downloaded': iip_downloaded,
        'count': len(iip_downloaded)
    },
    'additional_services': {
        'downloaded': services_downloaded,
        'count': len(services_downloaded)
    },
    'summary': {
        'total_files': total_downloaded,
        'total_records': total_records
    }
}

report_path = base_path / 'metadata' / 'final_02_percent_report.json'
with open(report_path, 'w') as f:
    json.dump(report, f, indent=2)

print(f"\nReport saved: {report_path}")
