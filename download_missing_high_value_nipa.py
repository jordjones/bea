#!/usr/bin/env python3
"""Download high-value missing NIPA tables (quarterly/annual only)"""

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

# High-value tables to download (quarterly/annual focus)
high_value_tables = [
    # Government detail (Q/A)
    ('T30800', 'A', 'Government Enterprises Surplus'),
    ('T30901', 'Q', 'Real Gov Consumption % Change'),
    ('T30902', 'Q', 'Contributions to Gov Consumption Change'),
    ('T30903', 'Q', 'Real Gov Consumption Quantity Indexes'),
    ('T30904', 'Q', 'Gov Consumption Price Indexes'),
    ('T30905', 'Q', 'Gov Consumption Expenditures'),
    ('T30906', 'Q', 'Real Gov Consumption Chained Dollars'),

    # Investment detail (Q/A)
    ('T50901', 'Q', 'Real Private Fixed Investment % Change'),
    ('T50902', 'Q', 'Contributions to Private Investment Change'),
    ('T50903', 'Q', 'Real Private Fixed Investment Quantity Indexes'),
    ('T50904', 'Q', 'Private Fixed Investment Price Indexes'),
    ('T50905', 'Q', 'Private Fixed Investment'),
    ('T50906', 'Q', 'Real Private Fixed Investment Chained Dollars'),
]

print("=" * 80)
print("DOWNLOADING HIGH-VALUE MISSING NIPA TABLES")
print("=" * 80)
print()

downloaded = []
errors = []

for table_id, freq, desc in high_value_tables:
    print(f"Downloading {table_id} ({freq}): {desc}...", end='')

    try:
        # Try Year='X' first
        try:
            data = beaapi.get_data(
                api_key,
                datasetname='NIPA',
                TableName=table_id,
                Frequency=freq,
                Year='X'
            )
        except:
            # Fall back to year-by-year
            all_data = []
            for year in range(1997, 2025):
                try:
                    year_data = beaapi.get_data(
                        api_key,
                        datasetname='NIPA',
                        TableName=table_id,
                        Frequency=freq,
                        Year=str(year)
                    )
                    if isinstance(year_data, pd.DataFrame) and len(year_data) > 0:
                        all_data.append(year_data)
                    time.sleep(0.1)
                except:
                    continue

            if all_data:
                data = pd.concat(all_data, ignore_index=True)
            else:
                data = None

        if isinstance(data, pd.DataFrame) and len(data) > 0:
            data.attrs = {}

            # Save
            output_path = base_path / 'national' / 'nipa' / 'additional'
            output_path.mkdir(parents=True, exist_ok=True)

            filename = f'{table_id}_{freq}.parquet'
            data.to_parquet(output_path / filename, index=False, compression='snappy')

            downloaded.append({
                'table_id': table_id,
                'description': desc,
                'frequency': freq,
                'records': len(data),
                'file': str(output_path / filename)
            })

            print(f" ✓ {len(data):,} records")
        else:
            errors.append({'table_id': table_id, 'error': 'No data returned'})
            print(f" ✗ No data")

    except Exception as e:
        errors.append({'table_id': table_id, 'error': str(e)[:100]})
        print(f" ✗ {str(e)[:50]}")

    time.sleep(0.7)

print()
print("=" * 80)
print(f"Downloaded: {len(downloaded)} tables")
print(f"Errors: {len(errors)}")

if downloaded:
    total_records = sum(d['records'] for d in downloaded)
    print(f"Total records: {total_records:,}")

# Save report
report = {
    'phase': 'high-value-nipa',
    'date': datetime.now().isoformat(),
    'downloaded': downloaded,
    'errors': errors
}

report_path = base_path / 'metadata' / 'high_value_nipa_report.json'
with open(report_path, 'w') as f:
    json.dump(report, f, indent=2)

print(f"Report saved: {report_path}")
