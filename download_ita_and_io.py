#!/usr/bin/env python3
"""
Download ITA and InputOutput datasets
Fixes the DataFrame.attrs issue with beaapi
"""

import beaapi
from dotenv import load_dotenv
import os
import pandas as pd
import time
from pathlib import Path
import json
from datetime import datetime

load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

class ITAandIODownloader:
    def __init__(self, base_path='bea_data'):
        self.base_path = Path(base_path)
        self.api_key = API_KEY
        self.requests_count = 0
        self.delay = 0.67
        self.downloaded = []

    def rate_limit(self):
        time.sleep(self.delay)
        self.requests_count += 1

    def download_ita_indicators(self):
        """Download ITA Top 30 indicators"""
        print("\n" + "=" * 80)
        print("ITA - TOP 30 INDICATORS")
        print("=" * 80)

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

        # Only annual for now since quarterly has data issues
        frequencies = ['A']
        downloaded = 0

        for indicator in indicators:
            for freq in frequencies:
                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='ITA',
                        Indicator=indicator,
                        AreaOrCountry='All',
                        Frequency=freq
                    )
                    self.rate_limit()

                    if isinstance(data, pd.DataFrame) and len(data) > 0:
                        # Clear attrs to avoid serialization issues
                        data.attrs = {}

                        output_path = self.base_path / 'international' / 'transactions' / freq.lower()
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"{indicator}_All_{freq}.parquet"
                        data.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.downloaded.append({
                            'dataset': 'ITA',
                            'file': filename,
                            'records': len(data)
                        })

                        downloaded += 1

                        if downloaded % 10 == 0:
                            print(f"  [{downloaded} indicators downloaded]")

                except Exception as e:
                    pass

        print(f"\nITA: {downloaded} files downloaded")
        return downloaded

    def download_input_output(self):
        """Download Input-Output tables for all years"""
        print("\n" + "=" * 80)
        print("INPUT-OUTPUT - ALL YEARS")
        print("=" * 80)

        table_ids = ['56', '57', '58', '59', '60', '61', '258', '259', '261', '262']
        years = list(range(1997, 2025))
        downloaded = 0

        for table_id in table_ids:
            all_data = []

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
                        # Clear attrs
                        data.attrs = {}
                        all_data.append(data)

                except Exception as e:
                    pass

            if all_data:
                df = pd.concat(all_data, ignore_index=True)

                output_path = self.base_path / 'industry' / 'input_output' / 'all_years'
                output_path.mkdir(parents=True, exist_ok=True)

                filename = f"table_{table_id}_all_years.parquet"
                df.to_parquet(output_path / filename, index=False, compression='snappy')

                self.downloaded.append({
                    'dataset': 'InputOutput',
                    'file': filename,
                    'records': len(df)
                })

                downloaded += 1
                print(f"  ✓ Table {table_id}: {len(df):,} records from {len(all_data)} years")

        print(f"\nInput-Output: {downloaded} files downloaded")
        return downloaded

    def generate_report(self):
        """Generate report"""
        report = {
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

        report_path = self.base_path / 'metadata' / 'ita_io_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        return report

def main():
    print("=" * 80)
    print("ITA AND INPUT-OUTPUT DOWNLOAD")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    downloader = ITAandIODownloader()
    start_time = datetime.now()

    total_downloaded = 0
    total_downloaded += downloader.download_ita_indicators()
    total_downloaded += downloader.download_input_output()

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

    print(f"\nReport saved: {downloader.base_path}/metadata/ita_io_report.json")
    print()

if __name__ == "__main__":
    main()
