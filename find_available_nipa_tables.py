#!/usr/bin/env python3
"""Find available NIPA tables we haven't downloaded yet"""

import beaapi
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

bea_api_key = os.getenv('BEA_API_KEY')

print("Getting list of all NIPA tables...")

# Get parameter values for TableName
params = beaapi.get_parameter_values(
    bea_api_key,
    'NIPA',
    'TableName'
)

print(f"\nTotal NIPA tables available: {len(params)}")

# Check what we already have
downloaded_path = Path('bea_data/national/nipa')
downloaded_files = list(downloaded_path.rglob('*.parquet'))
downloaded_tables = set()

for f in downloaded_files:
    # Extract table ID from filename (e.g., T10101_X_Q.parquet -> T10101)
    table_id = f.stem.split('_')[0]
    downloaded_tables.add(table_id)

print(f"Already downloaded: {len(downloaded_tables)} tables")

# Find missing tables
missing = []
for param in params:
    table_id = param['Key']
    if table_id not in downloaded_tables:
        missing.append({
            'id': table_id,
            'desc': param['Desc']
        })

print(f"Missing: {len(missing)} tables")
print()

if len(missing) > 0:
    print("=" * 80)
    print("MISSING NIPA TABLES:")
    print("=" * 80)
    for i, table in enumerate(missing[:20], 1):  # Show first 20
        print(f"{i:2d}. {table['id']}: {table['desc']}")

    if len(missing) > 20:
        print(f"... and {len(missing) - 20} more")

    # Save full list
    import json
    with open('bea_data/metadata/missing_nipa_tables.json', 'w') as f:
        json.dump(missing, f, indent=2)

    print(f"\nFull list saved to: bea_data/metadata/missing_nipa_tables.json")
