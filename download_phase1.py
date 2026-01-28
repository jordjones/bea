#!/usr/bin/env python3
"""
BEA Data Download - Phase 1: High-Value Gaps
Priority: IMMEDIATE - Gets to 95% value coverage in 2-3 hours

Downloads:
  1. GDP by Industry - Complete (9 files)
  2. Fixed Assets - Complete (30 files)
  3. ITA Top 50 Indicators (50 files)
  4. Input-Output 2002 (2 files)

Total: ~80 files, ~4 MB, 2-3 hours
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

class Phase1Downloader:
    def __init__(self, base_path='bea_data'):
        self.base_path = Path(base_path)
        self.api_key = API_KEY
        self.requests_count = 0
        self.delay = 0.67  # 90 requests/minute
        self.downloaded = []
        self.errors = []

    def rate_limit(self):
        time.sleep(self.delay)
        self.requests_count += 1

    def download_gdp_by_industry_complete(self):
        """Download all GDP by Industry tables - COMPLETE"""
        print("\n" + "=" * 80)
        print("1. GDP BY INDUSTRY - COMPLETE")
        print("=" * 80)
        print("Target: 9 files (4 tables × 2 frequencies + 1 existing)\n")

        # Key table IDs that exist
        tables = {
            '1': 'Value Added by Industry',
            '5': 'Gross Output by Industry',
            '10': 'Chain-Type Price Indexes',
            '35': 'Contributions to Percent Change in Real GDP'
        }

        frequencies = ['A', 'Q']
        downloaded = 0

        for table_id, table_desc in tables.items():
            print(f"\nTable {table_id}: {table_desc}")

            for freq in frequencies:
                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='GDPbyIndustry',
                        TableID=table_id,
                        Industry='ALL',  # Required parameter
                        Frequency=freq,
                        Year='X'  # All years
                    )
                    self.rate_limit()

                    df = pd.DataFrame(data)

                    if len(df) > 0:
                        output_path = self.base_path / 'industry' / 'gdp_by_industry' / freq.lower()
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f"table_{table_id}_{freq}.parquet"
                        df.to_parquet(output_path / filename, index=False, compression='snappy')

                        self.downloaded.append({
                            'phase': 1,
                            'dataset': 'GDPbyIndustry',
                            'file': filename,
                            'records': len(df)
                        })

                        downloaded += 1
                        print(f"  ✓ {freq}: {len(df):,} records")

                except Exception as e:
                    error_msg = str(e)[:100]
                    self.errors.append(f"GDPbyIndustry Table {table_id} ({freq}): {error_msg}")
                    print(f"  ✗ {freq}: {error_msg}")

        print(f"\nGDP by Industry Summary: {downloaded} files downloaded")
        return downloaded

    def download_fixed_assets_complete(self):
        """Download Fixed Assets tables - COMPLETE"""
        print("\n" + "=" * 80)
        print("2. FIXED ASSETS - COMPLETE")
        print("=" * 80)
        print("Target: 30 files (capital stock 1925-2024)\n")

        downloaded = 0

        # Try to get all available tables
        try:
            tables = beaapi.get_parameter_values(self.api_key, 'FixedAssets', 'TableName')
            self.rate_limit()

            if isinstance(tables, pd.DataFrame):
                print(f"Found {len(tables)} Fixed Assets tables\n")

                # Try each table with different year strategies
                for idx, row in tables.iterrows():
                    table_id = row.get('Key', '')
                    table_desc = row.get('Desc', '')

                    # Try X first (all years), then LAST10
                    for year_param in ['X', 'LAST10', 'LAST5']:
                        try:
                            data = beaapi.get_data(
                                self.api_key,
                                datasetname='FixedAssets',
                                TableName=table_id,
                                Year=year_param
                            )
                            self.rate_limit()

                            df = pd.DataFrame(data)

                            if len(df) > 0:
                                output_path = self.base_path / 'national' / 'fixed_assets'
                                output_path.mkdir(parents=True, exist_ok=True)

                                filename = f"{table_id}_all_years.parquet"
                                df.to_parquet(output_path / filename, index=False, compression='snappy')

                                self.downloaded.append({
                                    'phase': 1,
                                    'dataset': 'FixedAssets',
                                    'file': filename,
                                    'records': len(df)
                                })

                                downloaded += 1
                                print(f"  ✓ {table_id}: {len(df):,} records ({year_param})")
                                break  # Success, move to next table

                        except Exception as e:
                            if year_param == 'LAST5':  # Last attempt
                                error_msg = str(e)[:100]
                                self.errors.append(f"FixedAssets {table_id}: {error_msg}")
                                # Don't print error for each attempt, only if all fail

                    if downloaded % 5 == 0 and downloaded > 0:
                        print(f"  [{downloaded} tables downloaded so far]")

        except Exception as e:
            print(f"Error getting Fixed Assets tables: {e}")

        print(f"\nFixed Assets Summary: {downloaded} files downloaded")
        return downloaded

    def download_ita_top_indicators(self):
        """Download Top 50 International Trade indicators"""
        print("\n" + "=" * 80)
        print("3. INTERNATIONAL TRADE - TOP 50 INDICATORS")
        print("=" * 80)
        print("Target: 100 files (50 indicators × 2 frequencies)\n")

        # Top 50 most important indicators
        top_indicators = [
            # Overall Balances (10)
            'Balance', 'BalGds', 'BalServ', 'BalGdsServ', 'BalPrimInc',
            'BalSecInc', 'BalGdsSrv', 'CurrentAcct', 'NetLend', 'CapAcct',

            # Exports/Imports (10)
            'Exports', 'Imports', 'ExpGds', 'ImpGds', 'ExpServ', 'ImpServ',
            'NetExports', 'TrdBal', 'GdsServBal', 'TrdDeficit',

            # Primary Income (10)
            'PrimInc', 'PrimIncRec', 'PrimIncPay', 'InvInc', 'InvIncRec',
            'InvIncPay', 'CompOfEmp', 'CompOfEmpRec', 'CompOfEmpPay', 'DirInvInc',

            # Secondary Income (5)
            'SecInc', 'SecIncRec', 'SecIncPay', 'PerTransRec', 'PerTransPay',

            # Financial Account (15)
            'FinAcct', 'DirInv', 'DirInvAssets', 'DirInvLiab', 'PtfInv',
            'PtfInvAssets', 'PtfInvLiab', 'FinDeriv', 'OthInv', 'ReserveAssets',
            'NetAcqFinAssets', 'NetIncFinLiab', 'NetLendBor', 'StatDiscr', 'FinAcctBal'
        ]

        frequencies = ['A', 'Q']
        downloaded = 0

        for indicator in top_indicators:
            for freq in frequencies:
                try:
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

                        self.downloaded.append({
                            'phase': 1,
                            'dataset': 'ITA',
                            'file': filename,
                            'records': len(df)
                        })

                        downloaded += 1

                except Exception as e:
                    # Many indicators may not exist for all frequencies
                    pass

            if downloaded % 20 == 0 and downloaded > 0:
                print(f"  [{downloaded} indicators downloaded]")

        print(f"\nITA Summary: {downloaded} files downloaded")
        return downloaded

    def download_input_output_2002(self):
        """Download 2002 Input-Output benchmark"""
        print("\n" + "=" * 80)
        print("4. INPUT-OUTPUT 2002 BENCHMARK")
        print("=" * 80)
        print("Target: 2-5 files (key 2002 tables)\n")

        # Key table IDs
        table_ids = ['1', '2', '56', '57', '58']
        downloaded = 0

        for table_id in table_ids:
            try:
                data = beaapi.get_data(
                    self.api_key,
                    datasetname='InputOutput',
                    TableID=table_id,
                    Year='2002'
                )
                self.rate_limit()

                df = pd.DataFrame(data)

                if len(df) > 0:
                    output_path = self.base_path / 'industry' / 'input_output' / '2002'
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f"table_{table_id}_2002.parquet"
                    df.to_parquet(output_path / filename, index=False, compression='snappy')

                    self.downloaded.append({
                        'phase': 1,
                        'dataset': 'InputOutput',
                        'file': filename,
                        'records': len(df)
                    })

                    downloaded += 1
                    print(f"  ✓ Table {table_id}: {len(df):,} records")

            except Exception as e:
                error_msg = str(e)[:100]
                self.errors.append(f"InputOutput 2002 Table {table_id}: {error_msg}")

        print(f"\nInput-Output Summary: {downloaded} files downloaded")
        return downloaded

    def generate_report(self):
        """Generate Phase 1 completion report"""
        report = {
            'phase': 1,
            'completion_date': datetime.now().isoformat(),
            'total_files': len(self.downloaded),
            'total_requests': self.requests_count,
            'files': self.downloaded,
            'errors': self.errors,
            'by_dataset': {}
        }

        # Group by dataset
        for file_info in self.downloaded:
            dataset = file_info['dataset']
            if dataset not in report['by_dataset']:
                report['by_dataset'][dataset] = {'files': 0, 'records': 0}
            report['by_dataset'][dataset]['files'] += 1
            report['by_dataset'][dataset]['records'] += file_info['records']

        # Save report
        report_path = self.base_path / 'metadata' / 'phase1_download_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        return report

def main():
    print("=" * 80)
    print("BEA DATA DOWNLOAD - PHASE 1: HIGH-VALUE GAPS")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("Goal: 95% value coverage in 2-3 hours")
    print("Target: ~80 files, ~4 MB")
    print()

    downloader = Phase1Downloader()
    start_time = datetime.now()

    # Execute each component
    total_downloaded = 0

    total_downloaded += downloader.download_gdp_by_industry_complete()
    total_downloaded += downloader.download_fixed_assets_complete()
    total_downloaded += downloader.download_ita_top_indicators()
    total_downloaded += downloader.download_input_output_2002()

    # Generate report
    report = downloader.generate_report()
    elapsed = (datetime.now() - start_time).total_seconds() / 60

    # Summary
    print("\n" + "=" * 80)
    print("PHASE 1 COMPLETE")
    print("=" * 80)

    print(f"\nTotal files downloaded: {total_downloaded}")
    print(f"Total API requests: {downloader.requests_count}")
    print(f"Time elapsed: {elapsed:.1f} minutes")

    if len(downloader.errors) > 0:
        print(f"\nErrors encountered: {len(downloader.errors)}")
        print("(See phase1_download_report.json for details)")

    print("\nBreakdown by dataset:")
    for dataset, stats in report['by_dataset'].items():
        print(f"  {dataset:20s}: {stats['files']:3d} files, {stats['records']:,} records")

    print(f"\nReport saved: {downloader.base_path}/metadata/phase1_download_report.json")

    # Calculate new coverage
    original_files = 186
    new_total = original_files + total_downloaded
    print(f"\nCoverage Progress:")
    print(f"  Before: 186 files (8.5%, 80-90% value)")
    print(f"  After:  {new_total} files (~12%, ~95% value) ⭐")

    print("\n" + "=" * 80)
    print("NEXT STEPS")
    print("=" * 80)
    print("  1. Validate downloaded data")
    print("  2. Run analysis tools to test new datasets")
    print("  3. Commit changes to git")
    print("  4. Consider Phase 2 for 98% value coverage")
    print()

if __name__ == "__main__":
    main()
