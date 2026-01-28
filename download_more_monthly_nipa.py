#!/usr/bin/env python3
"""Download additional high-value monthly NIPA tables"""

import beaapi
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('BEA_API_KEY')
base_path = Path('bea_data')

# Additional valuable monthly tables
monthly_tables = [
    ('T20801', 'M', 'Real PCE % Change by Type, Monthly'),
    ('T20802', 'M', 'Contributions to PCE % Change, Monthly'),
    ('T20803', 'M', 'Real PCE Quantity Indexes, Monthly'),
    ('T20804', 'M', 'PCE Price Indexes by Type, Monthly'),
    ('T20807', 'M', 'PCE Price % Change by Type, Monthly'),
    ('T20808', 'M', 'Contributions to PCE Price % Change, Monthly'),
    ('T20811', 'M', 'Real PCE % Change from Year Ago, Monthly'),
]

print("=" * 80)
print("DOWNLOADING MORE MONTHLY NIPA TABLES")
print("=" * 80)
print()

downloaded = []

for table_id, freq, desc in monthly_tables:
    print(f"{table_id}: {desc[:50]:50s}...", end='')

    try:
        # Recent years only (2020-2024)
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

            downloaded.append({
                'table_id': table_id,
                'description': desc,
                'records': len(combined)
            })

            print(f" ✓ {len(combined):,}")
        else:
            print(f" ✗ No data")

    except Exception as e:
        print(f" ✗ {str(e)[:40]}")

print()
print(f"Downloaded: {len(downloaded)}/{len(monthly_tables)} tables")

if downloaded:
    total_records = sum(d['records'] for d in downloaded)
    print(f"Total records: {total_records:,}")
