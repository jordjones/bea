#!/usr/bin/env python3
"""
PHASE 2: Download Specialized NIPA Tables
High-value niche tables not yet downloaded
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

class SpecializedNIPADownloader:
    def __init__(self, bea_api_key):
        self.api_key = bea_api_key
        self.base_path = Path('bea_data')
        self.downloaded = []
        self.errors = []

    def download_table(self, table_id, frequency='Q', description=''):
        """Download a single NIPA table"""
        try:
            print(f"Downloading {table_id}: {description}...", end='')

            # Try Year='X' first
            try:
                data = beaapi.get_data(
                    self.api_key,
                    datasetname='NIPA',
                    TableName=table_id,
                    Frequency=frequency,
                    Year='X'
                )
            except:
                # Fall back to year-by-year if X doesn't work
                all_data = []
                for year in range(1997, 2025):
                    try:
                        year_data = beaapi.get_data(
                            self.api_key,
                            datasetname='NIPA',
                            TableName=table_id,
                            Frequency=frequency,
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
                # Clear attrs to avoid serialization issues
                data.attrs = {}

                # Save
                freq_suffix = frequency
                output_path = self.base_path / 'national' / 'nipa' / 'specialized'
                output_path.mkdir(parents=True, exist_ok=True)

                filename = f'{table_id}_{freq_suffix}.parquet'
                data.to_parquet(output_path / filename, index=False, compression='snappy')

                self.downloaded.append({
                    'table_id': table_id,
                    'description': description,
                    'frequency': frequency,
                    'records': len(data),
                    'file': str(output_path / filename)
                })

                print(f" ✓ {len(data):,} records")
                return True
            else:
                self.errors.append({
                    'table_id': table_id,
                    'error': 'No data returned'
                })
                print(f" ✗ No data")
                return False

        except Exception as e:
            self.errors.append({
                'table_id': table_id,
                'error': str(e)[:100]
            })
            print(f" ✗ {str(e)[:50]}")
            return False

    def download_specialized_tables(self):
        """Download specialized NIPA tables"""

        print("=" * 80)
        print("PHASE 2: SPECIALIZED NIPA TABLES")
        print("=" * 80)
        print()

        # High-value specialized tables not yet downloaded
        specialized_tables = [
            # Detail on specific components
            ('T20600', 'Q', 'Contributions to Percent Change in Real GDP - Detail'),
            ('T20700', 'Q', 'Price Indexes for GDP - Alternative Presentations'),
            ('T21000', 'Q', 'Real GDP and Components - Chained Dollars Detail'),
            ('T21100', 'Q', 'Current-Dollar and Real GDP - Alternative Measures'),

            # Income detail
            ('T21200', 'Q', 'Real Disposable Personal Income and Components'),
            ('T21300', 'Q', 'Personal Saving and Its Components'),

            # Government detail
            ('T31500', 'Q', 'Government Current Expenditures - Detail by Function'),
            ('T31600', 'Q', 'Government Social Benefits - Alternative Detail'),

            # Corporate profits detail
            ('T60100', 'Q', 'Corporate Profits Detail - Alternative Presentations'),
            ('T60200', 'Q', 'Corporate Cash Flow - Detail Components'),
        ]

        print(f"Attempting to download {len(specialized_tables)} specialized tables...")
        print()

        for table_id, freq, description in specialized_tables:
            self.download_table(table_id, freq, description)
            time.sleep(0.7)  # Rate limiting

        return len(self.downloaded)

def main():
    print("=" * 80)
    print("BEA DATA DOWNLOAD - SPECIALIZED NIPA TABLES")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    bea_api_key = os.getenv('BEA_API_KEY')
    if not bea_api_key:
        print("ERROR: BEA_API_KEY not found!")
        return

    downloader = SpecializedNIPADownloader(bea_api_key)

    # Download specialized tables
    downloaded_count = downloader.download_specialized_tables()

    # Generate report
    print()
    print("=" * 80)
    print("PHASE 2 COMPLETE")
    print("=" * 80)
    print(f"Downloaded: {downloaded_count} tables")
    print(f"Errors: {len(downloader.errors)}")

    if downloaded_count > 0:
        total_records = sum(d['records'] for d in downloader.downloaded)
        print(f"Total records: {total_records:,}")

    # Save report
    report = {
        'phase': 'specialized-nipa',
        'date': datetime.now().isoformat(),
        'downloaded': downloader.downloaded,
        'errors': downloader.errors
    }

    report_path = Path('bea_data/metadata/specialized_nipa_report.json')
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)

    print(f"\nReport saved: {report_path}")

if __name__ == "__main__":
    main()
