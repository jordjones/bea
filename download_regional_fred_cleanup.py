#!/usr/bin/env python3
"""
FRED Regional Data - Cleanup Script
Downloads the few remaining files that hit rate limits
"""

from fredapi import Fred
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

def download_missing_series():
    """Download only the missing series that failed"""

    fred_api_key = os.getenv('FRED_API_KEY')
    if not fred_api_key:
        print("ERROR: FRED_API_KEY not found!")
        return

    fred = Fred(api_key=fred_api_key)
    base_path = Path('bea_data')

    # Missing series identified
    missing = [
        ('MS', 'Mississippi', 'RGSP', 'Real Gross State Product'),
        ('ND', 'North Dakota', 'RGSP', 'Real Gross State Product'),
        ('UT', 'Utah', 'RGSP', 'Real Gross State Product'),
    ]

    print("=" * 80)
    print("FRED REGIONAL DATA - CLEANUP")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nDownloading {len(missing)} missing files...")
    print("Using 2 second delay between requests for safety")
    print()

    downloaded = 0

    for state_code, state_name, measure_code, measure_name in missing:
        series_id = f'{state_code}{measure_code}'
        output_path = base_path / 'regional' / 'states' / state_code
        filename = f'{measure_code}.parquet'

        # Check if already exists
        if output_path.exists() and (output_path / filename).exists():
            print(f"  ✓ {state_code} - {measure_code}: Already exists")
            continue

        print(f"  Downloading {state_code} - {measure_code} ({series_id})...", end='')

        try:
            time.sleep(2)  # 2 second delay for extra safety
            data = fred.get_series(series_id)

            if data is not None and len(data) > 0:
                df = pd.DataFrame({'value': data})
                df.index.name = 'date'
                df = df.reset_index()

                output_path.mkdir(parents=True, exist_ok=True)
                df.to_parquet(output_path / filename, index=False, compression='snappy')

                downloaded += 1
                print(f" ✓ {len(df)} records")
            else:
                print(f" ✗ No data returned")

        except Exception as e:
            print(f" ✗ Error: {str(e)[:50]}")

    print()
    print("=" * 80)
    print("CLEANUP COMPLETE")
    print("=" * 80)
    print(f"Successfully downloaded: {downloaded}/{len(missing)} files")
    print()

if __name__ == "__main__":
    download_missing_series()
