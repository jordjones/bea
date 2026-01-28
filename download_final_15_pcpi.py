#!/usr/bin/env python3
from fredapi import Fred
import pandas as pd
from pathlib import Path
import time
import os
from dotenv import load_dotenv

load_dotenv()

fred = Fred(api_key=os.getenv('FRED_API_KEY'))
base_path = Path('bea_data')

missing = ['FL', 'GA', 'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'VT', 'VA']

print(f"Downloading final {len(missing)} PCPI files...")
print("Using 3 second delay")
print()

downloaded = 0

for state in missing:
    series_id = f'{state}PCPI'
    output_path = base_path / 'regional' / 'states' / state
    filename = 'PCPI.parquet'

    if output_path.exists() and (output_path / filename).exists():
        print(f"  {state}: Already exists")
        continue

    try:
        time.sleep(3)
        data = fred.get_series(series_id)
        if data is not None and len(data) > 0:
            df = pd.DataFrame({'value': data})
            df.index.name = 'date'
            df = df.reset_index()
            output_path.mkdir(parents=True, exist_ok=True)
            df.to_parquet(output_path / filename, index=False, compression='snappy')
            downloaded += 1
            print(f"  {state}: ✓ {len(df)} records")
        else:
            print(f"  {state}: ✗ No data")
    except Exception as e:
        print(f"  {state}: ✗ {str(e)[:50]}")

print()
print(f"Downloaded: {downloaded}/{len(missing)} files")
