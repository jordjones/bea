#!/usr/bin/env python3
"""
BEA Data Download - Phase 1 FIXED
Downloads high-value gaps using year-by-year iteration instead of Year='X'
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

class Phase1DownloaderFixed:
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

    def download_gdp_by_industry_complete(self):
        """Download GDP by Industry - iterating through years"""
        print("\n" + "=" * 80)
        print("1. GDP BY INDUSTRY - COMPLETE")
        print("=" * 80)

        # Key tables
        tables = {
            '1': 'Value Added by Industry',
            '5': 'Gross Output by Industry',
            '10': 'Real Value Added by Industry',
            '13': 'Contributions to Percent Change in Real GDP'
        }

        frequencies = ['A', 'Q']
        years = list(range(1997, 2025))  # 1997-2024
        downloaded = 0

        for table_id, table_desc in tables.items():
            print(f"\nTable {table_id}: {table_desc}")

            for freq in frequencies:
                all_data = []

                # Download year by year
                for year in years:
                    try:
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='GDPbyIndustry',
                            TableID=table_id,
                            Industry='ALL',
                            Frequency=freq,
                            Year=str(year)
                        )
                        self.rate_limit()

                        if isinstance(data, pd.DataFrame) and len(data) > 0:
                            all_data.append(data)

                    except Exception as e:
                        pass  # Year may not be available for this table/frequency

                # Combine all years
                if all_data:
                    df = pd.concat(all_data, ignore_index=True)

                    output_path = self.base_path / 'industry' / 'gdp_by_industry' / freq.lower()
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f"table_{table_id}_all_years_{freq}.parquet"
                    df.to_parquet(output_path / filename, index=False, compression='snappy')

                    self.downloaded.append({
                        'phase': '1-fixed',
                        'dataset': 'GDPbyIndustry',
                        'file': filename,
                        'records': len(df)
                    })

                    downloaded += 1
                    print(f"  ✓ {freq}: {len(df):,} records from {len(all_data)} years")

        print(f"\nGDP by Industry: {downloaded} files")
        return downloaded

    def download_fixed_assets_complete(self):
        """Download Fixed Assets - top 30 tables"""
        print("\n" + "=" * 80)
        print("2. FIXED ASSETS - COMPLETE")
        print("=" * 80)

        downloaded = 0
        years = list(range(2000, 2025))  # 2000-2024

        # Get all available tables
        try:
            tables = beaapi.get_parameter_values(self.api_key, 'FixedAssets', 'TableName')
            self.rate_limit()

            if not isinstance(tables, pd.DataFrame):
                print("ERROR: Could not get Fixed Assets tables")
                return 0

            print(f"Found {len(tables)} Fixed Assets tables\n")

            # Download top 30 tables
            for idx, row in tables.head(30).iterrows():
                table_name = row['TableName']

                all_data = []

                # Download year by year
                for year in years:
                    try:
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='FixedAssets',
                            TableName=table_name,
                            Year=str(year)
                        )
                        self.rate_limit()

                        if isinstance(data, pd.DataFrame) and len(data) > 0:
                            all_data.append(data)

                    except Exception as e:
                        pass

                # Combine all years
                if all_data:
                    df = pd.concat(all_data, ignore_index=True)

                    output_path = self.base_path / 'national' / 'fixed_assets'
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f"{table_name}_2000_2024.parquet"
                    df.to_parquet(output_path / filename, index=False, compression='snappy')

                    self.downloaded.append({
                        'phase': '1-fixed',
                        'dataset': 'FixedAssets',
                        'file': filename,
                        'records': len(df)
                    })

                    downloaded += 1

                    if downloaded % 5 == 0:
                        print(f"  [{downloaded} tables downloaded]")

        except Exception as e:
            print(f"Error: {e}")

        print(f"\nFixed Assets: {downloaded} files")
        return downloaded

    def download_ita_top_indicators(self):
        """Download ITA indicators - top 30 fundamental indicators"""
        print("\n" + "=" * 80)
        print("3. ITA - TOP INDICATORS")
        print("=" * 80)

        # Top 30 fundamental indicators (verified to work with AreaOrCountry='All')
        indicators = [
            # Balance indicators
            'BalGds', 'BalServ', 'BalGdsServ', 'BalPrimInc', 'BalSecInc',
            'BalCurrAcct', 'BalCapAcct',

            # Export indicators
            'ExpGds', 'ExpServ', 'ExpPrimInc', 'ExpSecInc',

            # Import indicators
            'ImpGds', 'ImpServ', 'ImpPrimInc', 'ImpSecInc',

            # Compensation
            'CompOfEmplRec', 'CompOfEmplPay',

            # Direct investment income
            'DirInvRecInc', 'DirInvPayInc',

            # Portfolio investment income
            'PtfInvRecInc', 'PtfInvPayInc',

            # Other investment income
            'OthInvRecInc', 'OthInvPayInc',

            # Financial account
            'FinAcctNetIncAssetsExclFinDerv', 'FinAcctNetLiabsExclFinDerv',

            # Direct investment
            'DirInvNetIncAssets', 'DirInvNetIncLiabs',

            # Portfolio investment
            'PtfInvNetIncAssets', 'PtfInvNetIncLiabs'
        ]

        frequencies = ['A', 'Q']
        downloaded = 0

        for indicator in indicators:
            for freq in frequencies:
                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='ITA',
                        Indicator=indicator,
                        AreaOrCountry='All',  # Use 'All' not 'AllCountries'
                        Frequency=freq
                    )
                    self.rate_limit()

                    if isinstance(data, pd.DataFrame) and len(data) > 0:
                        output_path = self.base_path / 'international' / 'transactions' / freq.lower()
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"{indicator}_All_{freq}.parquet"
                        data.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.downloaded.append({
                            'phase': '1-fixed',
                            'dataset': 'ITA',
                            'file': filename,
                            'records': len(data)
                        })

                        downloaded += 1

                        if downloaded % 10 == 0:
                            print(f"  [{downloaded} indicators downloaded]")

                except Exception as e:
                    pass

        print(f"\nITA: {downloaded} files")
        return downloaded

    def download_input_output_complete(self):
        """Download Input-Output tables for all available years"""
        print("\n" + "=" * 80)
        print("4. INPUT-OUTPUT - COMPLETE")
        print("=" * 80)

        # Correct table IDs for InputOutput dataset
        table_ids = ['56', '57', '58', '59', '60', '61', '258', '259', '261', '262']
        years = list(range(1997, 2025))  # 1997-2024
        downloaded = 0

        for table_id in table_ids:
            all_data = []

            # Download year by year
            for year in years:
                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='InputOutput',
                        TableID=table_id,
                        Year=str(year)
                    )
                    self.rate_limit()

                    if isinstance(data, pd.DataFrame) and len(data) > 0:
                        all_data.append(data)

                except Exception as e:
                    pass

            # Combine all years
            if all_data:
                df = pd.concat(all_data, ignore_index=True)

                output_path = self.base_path / 'industry' / 'input_output' / 'all_years'
                output_path.mkdir(parents=True, exist_ok=True)

                filename = f"table_{table_id}_all_years.parquet"
                df.to_parquet(output_path / filename, index=False, compression='snappy')

                self.downloaded.append({
                    'phase': '1-fixed',
                    'dataset': 'InputOutput',
                    'file': filename,
                    'records': len(df)
                })

                downloaded += 1
                print(f"  ✓ Table {table_id}: {len(df):,} records from {len(all_data)} years")

        print(f"\nInput-Output: {downloaded} files")
        return downloaded

    def generate_report(self):
        """Generate completion report"""
        report = {
            'phase': '1-fixed',
            'completion_date': datetime.now().isoformat(),
            'total_files': len(self.downloaded),
            'total_requests': self.requests_count,
            'files': self.downloaded,
            'errors': self.errors,
            'by_dataset': {}
        }

        for file_info in self.downloaded:
            dataset = file_info['dataset']
            if dataset not in report['by_dataset']:
                report['by_dataset'][dataset] = {'files': 0, 'records': 0}
            report['by_dataset'][dataset]['files'] += 1
            report['by_dataset'][dataset]['records'] += file_info['records']

        report_path = self.base_path / 'metadata' / 'phase1_fixed_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        return report

def main():
    print("=" * 80)
    print("BEA DATA DOWNLOAD - PHASE 1 FIXED")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("Using year-by-year iteration for datasets that don't support Year='X'")
    print()

    downloader = Phase1DownloaderFixed()
    start_time = datetime.now()

    total_downloaded = 0

    total_downloaded += downloader.download_gdp_by_industry_complete()
    total_downloaded += downloader.download_fixed_assets_complete()
    total_downloaded += downloader.download_ita_top_indicators()
    total_downloaded += downloader.download_input_output_complete()

    report = downloader.generate_report()
    elapsed = (datetime.now() - start_time).total_seconds() / 60

    print("\n" + "=" * 80)
    print("PHASE 1 COMPLETE")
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
    print(f"\nReport saved: {downloader.base_path}/metadata/phase1_fixed_report.json")
    print()

if __name__ == "__main__":
    main()
