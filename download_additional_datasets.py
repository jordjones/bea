#!/usr/bin/env python3
"""
Download Additional BEA Datasets
Targeted approach for datasets that require specific API parameters
"""

import beaapi
from dotenv import load_dotenv
import os
import json
import pandas as pd
import time
from datetime import datetime
from pathlib import Path

load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

class AdditionalDataDownloader:
    def __init__(self, base_path='bea_data'):
        self.base_path = Path(base_path)
        self.api_key = API_KEY
        self.requests_count = 0
        self.delay = 0.67  # 90 requests/minute
        self.files_downloaded = []

    def rate_limit(self):
        """Enforce rate limiting"""
        time.sleep(self.delay)
        self.requests_count += 1

    def download_fixed_assets(self):
        """Download Fixed Assets using working parameters"""
        print("\n" + "=" * 80)
        print("DOWNLOADING FIXED ASSETS")
        print("=" * 80)

        downloaded = 0
        errors = 0

        # Get list of available tables
        try:
            tables = beaapi.get_parameter_values(self.api_key, 'FixedAssets', 'TableName')
            self.rate_limit()

            if isinstance(tables, pd.DataFrame):
                print(f"Found {len(tables)} Fixed Assets tables")

                # Download each table
                for idx, row in tables.iterrows():
                    table_id = row.get('Key', '')
                    table_desc = row.get('Desc', '')

                    try:
                        # Try downloading with Year=X (all years)
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='FixedAssets',
                            TableName=table_id,
                            Year='X'
                        )
                        self.rate_limit()

                        df = pd.DataFrame(data)

                        if len(df) > 0:
                            # Save file
                            output_path = self.base_path / 'national' / 'fixed_assets'
                            output_path.mkdir(parents=True, exist_ok=True)

                            filename = f"{table_id}_all_years.parquet"
                            df.to_parquet(output_path / filename, index=False, compression='snappy')

                            self.files_downloaded.append({
                                'dataset': 'FixedAssets',
                                'file': filename,
                                'records': len(df)
                            })

                            downloaded += 1
                            if downloaded % 10 == 0:
                                print(f"  {downloaded} tables downloaded")

                    except Exception as e:
                        errors += 1
                        if errors <= 5:
                            print(f"  ⚠ Error {table_id}: {str(e)[:60]}")

                print(f"\nFixed Assets: {downloaded} downloaded, {errors} errors")
                return downloaded

        except Exception as e:
            print(f"Error: {e}")
            return 0

    def download_intl_transactions(self):
        """Download International Transactions (ITA) - Top indicators"""
        print("\n" + "=" * 80)
        print("DOWNLOADING INTERNATIONAL TRANSACTIONS (ITA)")
        print("=" * 80)

        downloaded = 0

        # Top trade indicators to download
        top_indicators = [
            'BalGds', 'BalServ', 'Balance', 'Exports', 'Imports',
            'ExpGds', 'ImpGds', 'ExpServ', 'ImpServ', 'PrimInc',
            'SecInc', 'CapAcct', 'FinAcct', 'NetLend'
        ]

        frequencies = ['A', 'Q']

        for indicator in top_indicators:
            for freq in frequencies:
                try:
                    # Download for all countries
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='ITA',
                        Indicator=indicator,
                        AreaOrCountry='AllCountries',
                        Frequency=freq,
                        Year='X'
                    )
                    self.rate_limit()

                    df = pd.DataFrame(data)

                    if len(df) > 0:
                        output_path = self.base_path / 'international' / 'transactions' / freq.lower()
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"{indicator}_AllCountries_{freq}.parquet"
                        df.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.files_downloaded.append({
                            'dataset': 'ITA',
                            'file': filename,
                            'records': len(df)
                        })

                        downloaded += 1
                        if downloaded % 10 == 0:
                            print(f"  {downloaded} indicators downloaded")

                except Exception as e:
                    # Many indicators may not exist for all frequencies
                    pass

        print(f"\nITA: {downloaded} files downloaded")
        return downloaded

    def download_intl_investment_position(self):
        """Download International Investment Position (IIP)"""
        print("\n" + "=" * 80)
        print("DOWNLOADING INTERNATIONAL INVESTMENT POSITION (IIP)")
        print("=" * 80)

        downloaded = 0

        # Key IIP components
        components = [
            'FinAssetsTotal', 'FinAssetsNetUS', 'DirInvAssets',
            'PtfInvAssets', 'FinLiabTotal', 'DirInvLiab', 'PtfInvLiab'
        ]

        frequencies = ['A', 'Q']

        for component in components:
            for freq in frequencies:
                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='IIP',
                        Component=component,
                        Frequency=freq,
                        Year='X'
                    )
                    self.rate_limit()

                    df = pd.DataFrame(data)

                    if len(df) > 0:
                        output_path = self.base_path / 'international' / 'investment_position' / freq.lower()
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"{component}_{freq}.parquet"
                        df.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.files_downloaded.append({
                            'dataset': 'IIP',
                            'file': filename,
                            'records': len(df)
                        })

                        downloaded += 1

                except Exception as e:
                    pass

        print(f"\nIIP: {downloaded} files downloaded")
        return downloaded

    def download_gdp_by_industry_detailed(self):
        """Download GDP by Industry with correct parameters"""
        print("\n" + "=" * 80)
        print("DOWNLOADING GDP BY INDUSTRY - DETAILED")
        print("=" * 80)

        downloaded = 0

        # Try with specific table IDs
        table_ids = ['1', '5', '6', '10', '35', '200', '205', '210']
        frequencies = ['A', 'Q']

        for table_id in table_ids:
            for freq in frequencies:
                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='GDPbyIndustry',
                        TableID=table_id,
                        Frequency=freq,
                        Year='X'
                    )
                    self.rate_limit()

                    df = pd.DataFrame(data)

                    if len(df) > 0:
                        output_path = self.base_path / 'industry' / 'gdp_by_industry' / freq.lower()
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"table_{table_id}_{freq}.parquet"
                        df.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.files_downloaded.append({
                            'dataset': 'GDPbyIndustry',
                            'file': filename,
                            'records': len(df)
                        })

                        downloaded += 1
                        if downloaded % 5 == 0:
                            print(f"  {downloaded} tables downloaded")

                except Exception as e:
                    pass

        print(f"\nGDP by Industry: {downloaded} files downloaded")
        return downloaded

    def download_input_output(self):
        """Download Input-Output tables for benchmark years"""
        print("\n" + "=" * 80)
        print("DOWNLOADING INPUT-OUTPUT TABLES")
        print("=" * 80)

        downloaded = 0

        # Benchmark years
        years = ['2017', '2012', '2007']

        # Table IDs for I-O tables
        table_ids = ['1', '2', '56', '57', '58', '59', '60', '61', '62', '63']

        for year in years:
            for table_id in table_ids:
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

                        self.files_downloaded.append({
                            'dataset': 'InputOutput',
                            'file': filename,
                            'records': len(df)
                        })

                        downloaded += 1
                        if downloaded % 5 == 0:
                            print(f"  {downloaded} tables downloaded")

                except Exception as e:
                    pass

        print(f"\nInput-Output: {downloaded} files downloaded")
        return downloaded

    def generate_report(self):
        """Generate download report"""
        report = {
            'download_date': datetime.now().isoformat(),
            'total_files': len(self.files_downloaded),
            'total_requests': self.requests_count,
            'files': self.files_downloaded
        }

        # Group by dataset
        by_dataset = {}
        for f in self.files_downloaded:
            dataset = f['dataset']
            if dataset not in by_dataset:
                by_dataset[dataset] = {'files': 0, 'records': 0}
            by_dataset[dataset]['files'] += 1
            by_dataset[dataset]['records'] += f['records']

        report['by_dataset'] = by_dataset

        # Save report
        output_path = self.base_path / 'metadata' / 'additional_download_report.json'
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)

        return report

def main():
    print("=" * 80)
    print("BEA ADDITIONAL DATASETS DOWNLOAD")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    downloader = AdditionalDataDownloader()

    total_downloaded = 0

    # Download each dataset
    total_downloaded += downloader.download_fixed_assets()
    total_downloaded += downloader.download_intl_transactions()
    total_downloaded += downloader.download_intl_investment_position()
    total_downloaded += downloader.download_gdp_by_industry_detailed()
    total_downloaded += downloader.download_input_output()

    # Generate report
    report = downloader.generate_report()

    # Summary
    print("\n" + "=" * 80)
    print("DOWNLOAD COMPLETE")
    print("=" * 80)
    print(f"\nTotal files downloaded: {total_downloaded}")
    print(f"Total API requests: {downloader.requests_count}")
    print(f"\nBreakdown by dataset:")
    for dataset, stats in report['by_dataset'].items():
        print(f"  {dataset:20s}: {stats['files']:3d} files, {stats['records']:,} records")

    print(f"\nReport saved to: {downloader.base_path}/metadata/additional_download_report.json")

if __name__ == "__main__":
    main()
