#!/usr/bin/env python3
"""
BEA Data Download - Phase 2 FIXED
Medium-value bulk downloads with attrs fix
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

class Phase2DownloaderFixed:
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

    def download_iip_complete(self):
        """Download International Investment Position - Annual only"""
        print("\n" + "=" * 80)
        print("1. INTERNATIONAL INVESTMENT POSITION (IIP)")
        print("=" * 80)

        # Get available components
        try:
            components = beaapi.get_parameter_values(self.api_key, 'IIP', 'Component')
            self.rate_limit()

            if not isinstance(components, pd.DataFrame):
                print("ERROR: Could not get IIP components")
                return 0

            print(f"Found {len(components)} IIP components\n")

            # Download top 40 components (annual frequency only)
            downloaded = 0

            for idx, row in components.head(40).iterrows():
                component = row['Key']

                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='IIP',
                        Component=component,
                        Frequency='A',
                        Year='ALL'
                    )
                    self.rate_limit()

                    if isinstance(data, pd.DataFrame) and len(data) > 0:
                        # Clear attrs
                        data.attrs = {}

                        output_path = self.base_path / 'international' / 'investment_position' / 'a'
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"{component}_A.parquet"
                        data.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.downloaded.append({
                            'phase': 2,
                            'dataset': 'IIP',
                            'file': filename,
                            'records': len(data)
                        })

                        downloaded += 1

                        if downloaded % 10 == 0:
                            print(f"  [{downloaded} components downloaded]")

                except Exception as e:
                    pass

        except Exception as e:
            print(f"Error: {e}")

        print(f"\nIIP: {downloaded} files")
        return downloaded

    def download_ita_additional(self):
        """Download additional ITA indicators beyond Phase 1's top 30"""
        print("\n" + "=" * 80)
        print("2. ITA - ADDITIONAL INDICATORS")
        print("=" * 80)

        # Additional important indicators (50 more)
        indicators = [
            # Goods - detailed
            'ExpGdsFoods', 'ImpGdsFoods', 'ExpGdsIndSupp', 'ImpGdsIndSupp',
            'ExpGdsCapGds', 'ImpGdsCapGds', 'ExpGdsAutomot', 'ImpGdsAutomot',
            'ExpGdsConsGds', 'ImpGdsConsGds',

            # Services - detailed
            'ExpServMaint', 'ImpServMaint', 'ExpServTransport', 'ImpServTransport',
            'ExpServTravel', 'ImpServTravel', 'ExpServInsurance', 'ImpServInsurance',
            'ExpServFinancial', 'ImpServFinancial', 'ExpServIP', 'ImpServIP',

            # Income - detailed
            'DirInvIncRec', 'DirInvIncPay', 'PtfInvIncRec', 'PtfInvIncPay',
            'DirInvEquityInc', 'DirInvDebtInc', 'PtfInvEquityInc', 'PtfInvDebtInc',

            # Financial - detailed
            'NetAcqDirInvAssets', 'NetIncDirInvLiab', 'NetAcqPtfInvAssets', 'NetIncPtfInvLiab',
            'NetAcqEquityAssets', 'NetIncEquityLiab', 'NetAcqDebtAssets', 'NetIncDebtLiab',

            # Additional
            'CapTransRec', 'CapTransPay', 'StatDiscr', 'NetErrors',
            'ReserveAssets', 'OthInvRecInc', 'OthInvPayInc',
            'IntIncRec', 'IntIncPay', 'DivIncRec', 'DivIncPay'
        ]

        # Annual only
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
                        # Clear attrs
                        data.attrs = {}

                        output_path = self.base_path / 'international' / 'transactions' / freq.lower()
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"{indicator}_All_{freq}.parquet"
                        data.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.downloaded.append({
                            'phase': 2,
                            'dataset': 'ITA',
                            'file': filename,
                            'records': len(data)
                        })

                        downloaded += 1

                        if downloaded % 10 == 0:
                            print(f"  [{downloaded} indicators downloaded]")

                except Exception as e:
                    pass

        print(f"\nITA Additional: {downloaded} files")
        return downloaded

    def download_ni_underlying_detail(self):
        """Download NI Underlying Detail - Key Tables"""
        print("\n" + "=" * 80)
        print("3. NI UNDERLYING DETAIL")
        print("=" * 80)

        # Get available tables
        try:
            tables = beaapi.get_parameter_values(self.api_key, 'NIUnderlyingDetail', 'TableName')
            self.rate_limit()

            if not isinstance(tables, pd.DataFrame):
                print("ERROR: Could not get NI Underlying tables")
                return 0

            print(f"Found {len(tables)} NI Underlying tables\n")

            # Download top 30 tables (annual only)
            downloaded = 0

            for idx, row in tables.head(30).iterrows():
                table_name = row['Key']

                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='NIUnderlyingDetail',
                        TableName=table_name,
                        Frequency='A',
                        Year='ALL'
                    )
                    self.rate_limit()

                    if isinstance(data, pd.DataFrame) and len(data) > 0:
                        # Clear attrs
                        data.attrs = {}

                        output_path = self.base_path / 'national' / 'ni_underlying' / 'a'
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"{table_name}_A.parquet"
                        data.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.downloaded.append({
                            'phase': 2,
                            'dataset': 'NIUnderlyingDetail',
                            'file': filename,
                            'records': len(data)
                        })

                        downloaded += 1

                        if downloaded % 10 == 0:
                            print(f"  [{downloaded} tables downloaded]")

                except Exception as e:
                    pass

        except Exception as e:
            print(f"Error: {e}")

        print(f"\nNI Underlying Detail: {downloaded} files")
        return downloaded

    def generate_report(self):
        """Generate Phase 2 report"""
        report = {
            'phase': '2-fixed',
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

        report_path = self.base_path / 'metadata' / 'phase2_fixed_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        return report

def main():
    print("=" * 80)
    print("BEA DATA DOWNLOAD - PHASE 2 FIXED")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("Medium-value bulk downloads")
    print()

    downloader = Phase2DownloaderFixed()
    start_time = datetime.now()

    total_downloaded = 0

    total_downloaded += downloader.download_iip_complete()
    total_downloaded += downloader.download_ita_additional()
    total_downloaded += downloader.download_ni_underlying_detail()

    report = downloader.generate_report()
    elapsed = (datetime.now() - start_time).total_seconds() / 60

    print("\n" + "=" * 80)
    print("PHASE 2 COMPLETE")
    print("=" * 80)

    print(f"\nTotal files downloaded: {total_downloaded}")
    print(f"Total API requests: {downloader.requests_count}")
    print(f"Time elapsed: {elapsed:.1f} minutes")

    print("\nBreakdown by dataset:")
    for dataset, stats in report['by_dataset'].items():
        print(f"  {dataset:20s}: {stats['files']:3d} files, {stats['records']:,} records")

    print(f"\nReport saved: {downloader.base_path}/metadata/phase2_fixed_report.json")

    # Calculate cumulative coverage
    phase1_files = 61
    original_files = 186
    cumulative_total = original_files + phase1_files + total_downloaded

    print(f"\nCumulative Coverage:")
    print(f"  Original:       186 files")
    print(f"  After Phase 1:  247 files")
    print(f"  After Phase 2:  {cumulative_total} files")
    print()

if __name__ == "__main__":
    main()
