#!/usr/bin/env python3
"""Download the final missing file: NDNGSP"""
from fredapi import Fred
import pandas as pd
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

fred = Fred(api_key=os.getenv('FRED_API_KEY'))

print("Downloading NDNGSP (North Dakota Nominal GSP)...")
try:
    data = fred.get_series('NDNGSP')
    if data is not None and len(data) > 0:
        df = pd.DataFrame({'value': data})
        df.index.name = 'date'
        df = df.reset_index()

        output_path = Path('bea_data/regional/states/ND')
        output_path.mkdir(parents=True, exist_ok=True)
        df.to_parquet(output_path / 'NGSP.parquet', index=False, compression='snappy')

        print(f"✓ Success! Downloaded {len(df)} records")
        print(f"  Date range: {df['date'].min()} to {df['date'].max()}")
    else:
        print("✗ No data returned")
except Exception as e:
    print(f"✗ Error: {e}")
