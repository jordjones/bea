#!/usr/bin/env python3
"""
BEA Data Download - Phase 1 (Pragmatic Approach)
Focus on datasets we can successfully download based on working API calls

Downloads what's actually available via the API
"""

import beaapi
from dotenv import load_dotenv
import os
import pandas as pd
import time
from datetime import datetime
from pathlib import Path
import json

load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

class PragmaticDownloader:
    def __init__(self, base_path='bea_data'):
        self.base_path = Path(base_path)
        self.api_key = API_KEY
        self.requests_count = 0
        self.delay = 0.67
        self.downloaded = []
        self.errors = []

    def rate_limit(self):
        time.sleep(self.delay)
        self.requests_count += 1

    def download_gdp_by_industry_historical(self):
        """Download GDP by Industry historical data"""
        print("\n" + "=" * 80)
        print("1. GDP BY INDUSTRY - HISTORICAL")
        print("=" * 80)

        downloaded = 0

        # Use ALL which we know works, get full historical data
        for freq in ['A', 'Q']:
            try:
                print(f"\nDownloading {freq} data (all years)...")
                data = beaapi.get_data(
                    self.api_key,
                    datasetname='GDPbyIndustry',
                    TableID='ALL',
                    Industry='ALL',
                    Frequency=freq,
                    Year='X'  # All years
                )
                self.rate_limit()

                df = pd.DataFrame(data)

                if len(df) > 0:
                    output_path = self.base_path / 'industry' / 'gdp_by_industry' / freq.lower()
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f"all_industries_all_years_{freq}.parquet"
                    df.to_parquet(output_path / filename, index=False, compression='snappy')

                    self.downloaded.append({
                        'dataset': 'GDPbyIndustry',
                        'file': filename,
                        'records': len(df)
                    })

                    downloaded += 1
                    print(f"  ✓ {len(df):,} records")

            except Exception as e:
                print(f"  ✗ Error: {str(e)[:100]}")

        print(f"\nGDP by Industry: {downloaded} files")
        return downloaded

    def download_input_output_all_years(self):
        """Download Input-Output for additional years"""
        print("\n" + "=" * 80)
        print("2. INPUT-OUTPUT - ADDITIONAL YEARS")
        print("=" * 80)

        downloaded = 0
        years = ['2002', '1997']  # Add older benchmarks

        for year in years:
            print(f"\nYear {year}:")
            # Try key tables
            for table_id in ['1', '2']:
                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='InputOutput',
                        TableID=table_id,
                        Year=year
                    )
                    self.rate_limit()

                    df = pd.DataFrame(data)

                    if len(df) > 0:
                        output_path = self.base_path / 'industry' / 'input_output' / year
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"table_{table_id}_{year}.parquet"
                        df.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.downloaded.append({
                            'dataset': 'InputOutput',
                            'file': filename,
                            'records': len(df)
                        })

                        downloaded += 1
                        print(f"  ✓ Table {table_id}: {len(df):,} records")

                except Exception as e:
                    pass

        print(f"\nInput-Output: {downloaded} files")
        return downloaded

    def download_regional_check(self):
        """Check if Regional Product API is available"""
        print("\n" + "=" * 80)
        print("3. REGIONAL PRODUCT - STATUS CHECK")
        print("=" * 80)

        try:
            # Try to get parameter values
            params = beaapi.get_parameter_values(self.api_key, 'RegionalProduct', 'Component')
            self.rate_limit()

            if isinstance(params, pd.DataFrame):
                print(f"\n✓ API is now available! Found {len(params)} components")
                print("Downloading sample...")

                # Try one component
                comp = params.iloc[0]['Key']
                data = beaapi.get_data(
                    self.api_key,
                    datasetname='RegionalProduct',
                    Component=comp,
                    IndustryId='1',
                    GeoFIPS='STATE',
                    Year='LAST5'
                )
                self.rate_limit()

                df = pd.DataFrame(data)

                if len(df) > 0:
                    output_path = self.base_path / 'regional' / 'product' / 'state'
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f"{comp}_states_recent.parquet"
                    df.to_parquet(output_path / filename, index=False, compression='snappy')

                    self.downloaded.append({
                        'dataset': 'RegionalProduct',
                        'file': filename,
                        'records': len(df)
                    })

                    print(f"  ✓ Sample downloaded: {len(df):,} records")
                    return 1

        except Exception as e:
            print(f"  ✗ Still disabled: {str(e)[:100]}")

        return 0

    def download_comprehensive_nipa_quarterly(self):
        """Download more NIPA quarterly data for recent years"""
        print("\n" + "=" * 80)
        print("4. NIPA - EXTENDED QUARTERLY DATA")
        print("=" * 80)

        downloaded = 0

        # Additional important tables we may not have in quarterly form
        tables = ['T10103', 'T10104', 'T10107', 'T10108', 'T10109', 'T10110',
                  'T20200', 'T20201', 'T20300', 'T30100', 'T30200', 'T40100']

        for table_id in tables:
            try:
                # Check if we already have this
                existing = self.base_path / 'national' / 'nipa' / 'quarterly' / f'{table_id}_all_years_Q.parquet'
                if existing.exists():
                    continue

                data = beaapi.get_data(
                    self.api_key,
                    datasetname='NIPA',
                    TableName=table_id,
                    Frequency='Q',
                    Year='X'
                )
                self.rate_limit()

                df = pd.DataFrame(data)

                if len(df) > 0:
                    output_path = self.base_path / 'national' / 'nipa' / 'quarterly'
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f"{table_id}_all_years_Q.parquet"
                    df.to_parquet(output_path / filename, index=False, compression='snappy')

                    self.downloaded.append({
                        'dataset': 'NIPA',
                        'file': filename,
                        'records': len(df)
                    })

                    downloaded += 1

                    if downloaded % 5 == 0:
                        print(f"  [{downloaded} tables downloaded]")

            except Exception as e:
                pass

        print(f"\nNIPA Quarterly: {downloaded} files")
        return downloaded

    def generate_report(self):
        """Generate report"""
        report = {
            'phase': '1-pragmatic',
            'completion_date': datetime.now().isoformat(),
            'total_files': len(self.downloaded),
            'total_requests': self.requests_count,
            'files': self.downloaded,
            'by_dataset': {}
        }

        for file_info in self.downloaded:
            dataset = file_info['dataset']
            if dataset not in report['by_dataset']:
                report['by_dataset'][dataset] = {'files': 0, 'records': 0}
            report['by_dataset'][dataset]['files'] += 1
            report['by_dataset'][dataset]['records'] += file_info['records']

        report_path = self.base_path / 'metadata' / 'phase1_pragmatic_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        return report

def main():
    print("=" * 80)
    print("BEA DATA DOWNLOAD - PHASE 1 (PRAGMATIC)")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("Downloading what's actually available via API")
    print()

    downloader = PragmaticDownloader()
    start_time = datetime.now()

    total_downloaded = 0

    total_downloaded += downloader.download_gdp_by_industry_historical()
    total_downloaded += downloader.download_input_output_all_years()
    total_downloaded += downloader.download_regional_check()
    total_downloaded += downloader.download_comprehensive_nipa_quarterly()

    report = downloader.generate_report()
    elapsed = (datetime.now() - start_time).total_seconds() / 60

    print("\n" + "=" * 80)
    print("DOWNLOAD COMPLETE")
    print("=" * 80)

    print(f"\nTotal files downloaded: {total_downloaded}")
    print(f"Total API requests: {downloader.requests_count}")
    print(f"Time elapsed: {elapsed:.1f} minutes")

    print("\nBreakdown by dataset:")
    for dataset, stats in report['by_dataset'].items():
        print(f"  {dataset:20s}: {stats['files']:3d} files, {stats['records']:,} records")

    original = 186
    new_total = original + total_downloaded
    print(f"\nCoverage: {original} → {new_total} files")

    # Now run Phase 2
    print("\n" + "=" * 80)
    print("PROCEEDING TO PHASE 2")
    print("=" * 80)

if __name__ == "__main__":
    main()
