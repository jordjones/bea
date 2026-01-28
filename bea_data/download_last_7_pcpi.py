#!/usr/bin/env python3
from fredapi import Fred
import pandas as pd
from pathlib import Path
import time
import os
import sys
sys.path.insert(0, '/Users/jordanjones/Documents/GitHub/bea')
from dotenv import load_dotenv

load_dotenv('/Users/jordanjones/Documents/GitHub/bea/.env')

fred = Fred(api_key=os.getenv('FRED_API_KEY'))
base_path = Path('/Users/jordanjones/Documents/GitHub/bea/bea_data')

missing = ['FL', 'GA', 'HI', 'ID', 'IL', 'IN', 'VA']

print(f"Downloading final {len(missing)} PCPI files...")
print("Using 5 second delay for maximum safety")
print()

for state in missing:
    series_id = f'{state}PCPI'
    output_path = base_path / 'regional' / 'states' / state
    filename = 'PCPI.parquet'

    try:
        time.sleep(5)
        data = fred.get_series(series_id)
        if data is not None and len(data) > 0:
            df = pd.DataFrame({'value': data})
            df.index.name = 'date'
            df = df.reset_index()
            output_path.mkdir(parents=True, exist_ok=True)
            df.to_parquet(output_path / filename, index=False, compression='snappy')
            print(f"  {state}: ✓ {len(df)} records")
        else:
            print(f"  {state}: ✗ No data")
    except Exception as e:
        print(f"  {state}: ✗ {str(e)[:50]}")

print("\nDone!")
