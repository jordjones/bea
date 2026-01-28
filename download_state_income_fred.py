#!/usr/bin/env python3
"""
Download State Personal Income from FRED API
Testing alternative series codes for state-level income data
"""

from fredapi import Fred
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import os
from dotenv import load_dotenv
import json

load_dotenv()

def test_state_income_series():
    """Test various FRED series codes for state personal income"""

    fred_api_key = os.getenv('FRED_API_KEY')
    if not fred_api_key:
        print("ERROR: FRED_API_KEY not found!")
        return

    fred = Fred(api_key=fred_api_key)
    base_path = Path('bea_data')

    print("=" * 80)
    print("SEARCHING FOR STATE PERSONAL INCOME DATA IN FRED")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Test states
    test_states = ['CA', 'TX', 'NY', 'FL']

    # Possible series code patterns for personal income
    patterns = [
        '{state}TOTINC',      # Total income
        '{state}PCPI',        # Per capita personal income
        '{state}SLIND',       # State and local income
        '{state}TPINC',       # Total personal income
        '{state}PINC',        # Personal income
        '{state}PCINC',       # Per capita income
    ]

    successful_patterns = []

    print("Testing series code patterns with sample states...")
    print()

    for pattern in patterns:
        print(f"Testing pattern: {pattern}")
        success_count = 0

        for state in test_states:
            series_id = pattern.format(state=state)
            try:
                time.sleep(1)  # Rate limiting
                data = fred.get_series(series_id)
                if data is not None and len(data) > 0:
                    print(f"  ✓ {series_id}: {len(data)} records ({data.index.min()} to {data.index.max()})")
                    success_count += 1
                else:
                    print(f"  ✗ {series_id}: No data")
            except Exception as e:
                error = str(e)
                if "does not exist" in error:
                    print(f"  ✗ {series_id}: Series doesn't exist")
                else:
                    print(f"  ✗ {series_id}: {error[:50]}")

        if success_count > 0:
            successful_patterns.append({
                'pattern': pattern,
                'success_rate': success_count / len(test_states),
                'test_count': success_count
            })

        print()

    return successful_patterns

def download_all_states_income(pattern):
    """Download income data for all states using successful pattern"""

    fred_api_key = os.getenv('FRED_API_KEY')
    fred = Fred(api_key=fred_api_key)
    base_path = Path('bea_data')

    states = {
        'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas',
        'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut',
        'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii',
        'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa',
        'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine',
        'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan',
        'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri',
        'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
        'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico',
        'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota',
        'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania',
        'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota',
        'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
        'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
        'WI': 'Wisconsin', 'WY': 'Wyoming', 'DC': 'District of Columbia'
    }

    measure_name = pattern.replace('{state}', '').upper()
    downloaded = []
    errors = []

    print(f"\nDownloading {measure_name} for all 51 states...")
    print()

    for idx, (state_code, state_name) in enumerate(states.items(), 1):
        series_id = pattern.format(state=state_code)
        output_path = base_path / 'regional' / 'states' / state_code
        filename = f'{measure_name}.parquet'

        # Skip if exists
        if output_path.exists() and (output_path / filename).exists():
            print(f"  [{idx:2d}/51] {state_code}: Already exists")
            continue

        try:
            time.sleep(1)
            data = fred.get_series(series_id)

            if data is not None and len(data) > 0:
                df = pd.DataFrame({'value': data})
                df.index.name = 'date'
                df = df.reset_index()

                output_path.mkdir(parents=True, exist_ok=True)
                df.to_parquet(output_path / filename, index=False, compression='snappy')

                downloaded.append({
                    'state': state_name,
                    'state_code': state_code,
                    'measure': measure_name,
                    'series_id': series_id,
                    'records': len(df),
                    'file': str(output_path / filename)
                })

                print(f"  [{idx:2d}/51] {state_code}: ✓ {len(df)} records")
            else:
                errors.append({'state': state_code, 'series_id': series_id, 'error': 'No data'})
                print(f"  [{idx:2d}/51] {state_code}: ✗ No data")

        except Exception as e:
            errors.append({'state': state_code, 'series_id': series_id, 'error': str(e)[:100]})
            print(f"  [{idx:2d}/51] {state_code}: ✗ {str(e)[:50]}")

    return downloaded, errors

def main():
    print("=" * 80)
    print("PHASE 1: STATE PERSONAL INCOME DATA")
    print("=" * 80)
    print()

    # Test patterns
    successful = test_state_income_series()

    if successful:
        print("=" * 80)
        print("SUCCESSFUL PATTERNS FOUND")
        print("=" * 80)
        for p in successful:
            print(f"  {p['pattern']}: {p['test_count']}/{4} test states successful")
        print()

        # Use the most successful pattern
        best = max(successful, key=lambda x: x['success_rate'])
        print(f"Using best pattern: {best['pattern']}")
        print()

        # Download all states
        downloaded, errors = download_all_states_income(best['pattern'])

        print()
        print("=" * 80)
        print("PHASE 1 COMPLETE")
        print("=" * 80)
        print(f"Downloaded: {len(downloaded)} files")
        print(f"Errors: {len(errors)}")

        # Save report
        report = {
            'phase': 'state-income',
            'date': datetime.now().isoformat(),
            'pattern': best['pattern'],
            'downloaded': downloaded,
            'errors': errors
        }

        report_path = Path('bea_data/metadata/state_income_report.json')
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"Report saved: {report_path}")
    else:
        print("=" * 80)
        print("NO SUCCESSFUL PATTERNS FOUND")
        print("=" * 80)
        print("State personal income may not be available via these FRED series codes.")
        print("Alternative: May need to use different data source or series naming.")

if __name__ == "__main__":
    main()
