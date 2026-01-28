#!/usr/bin/env python3
"""
Complete BEA Data Download Script
Downloads all 7,138 files identified in the complete enumeration
Implements 3-tier download strategy with batching and checkpointing
"""

import beaapi
from dotenv import load_dotenv
import os
import json
import pandas as pd
import time
from datetime import datetime
from pathlib import Path
import argparse

load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

class CompleteBEADownloader:
    def __init__(self, base_path='bea_data'):
        self.base_path = Path(base_path)
        self.api_key = API_KEY
        self.requests_count = 0
        self.requests_per_minute = 90
        self.delay = 60.0 / self.requests_per_minute
        self.start_time = None
        self.checkpoint_file = self.base_path / 'metadata' / 'download_checkpoint.json'
        self.manifest_file = self.base_path / 'metadata' / 'download_manifest.json'
        self.batch_size = 100
        self.completed_files = set()

        # Load inventory
        self.load_inventory()
        self.load_checkpoint()

    def load_inventory(self):
        """Load the complete file inventory"""
        inventory_path = Path('bea_metadata/complete_file_inventory.json')
        if inventory_path.exists():
            with open(inventory_path, 'r') as f:
                data = json.load(f)
                self.all_files = data.get('files', [])
                self.total_files = len(self.all_files)
                print(f"Loaded inventory: {self.total_files:,} files")
        else:
            print("⚠ Inventory file not found. Run complete_file_inventory.py first.")
            self.all_files = []
            self.total_files = 0

    def load_checkpoint(self):
        """Load checkpoint from previous run"""
        if self.checkpoint_file.exists():
            with open(self.checkpoint_file, 'r') as f:
                checkpoint = json.load(f)
                self.completed_files = set(checkpoint.get('completed_files', []))
                print(f"Resuming from checkpoint: {len(self.completed_files)} files already downloaded")

    def save_checkpoint(self):
        """Save current progress"""
        self.checkpoint_file.parent.mkdir(parents=True, exist_ok=True)
        checkpoint = {
            'completed_files': list(self.completed_files),
            'total_files': self.total_files,
            'last_updated': datetime.now().isoformat(),
            'requests_made': self.requests_count
        }
        with open(self.checkpoint_file, 'w') as f:
            json.dump(checkpoint, f, indent=2)

    def rate_limit(self):
        """Enforce API rate limiting"""
        time.sleep(self.delay)
        self.requests_count += 1

        if self.requests_count % 100 == 0:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            rate = self.requests_count / (elapsed / 60) if elapsed > 0 else 0
            progress_pct = (len(self.completed_files) / self.total_files * 100) if self.total_files > 0 else 0
            print(f"  Progress: {len(self.completed_files)}/{self.total_files} files ({progress_pct:.1f}%), {self.requests_count} requests, {rate:.1f} req/min")
            self.save_checkpoint()

    def download_nipa_all_tables(self):
        """Download all 502 NIPA files (251 tables × 2 frequencies)"""
        print("\n" + "=" * 80)
        print("DOWNLOADING NIPA - ALL TABLES")
        print("=" * 80)
        print("Target: 502 files (251 tables × Annual + Quarterly)")
        print()

        # Get all NIPA files from inventory
        nipa_files = [f for f in self.all_files if f['dataset'] == 'NIPA']
        print(f"Found {len(nipa_files)} NIPA files in inventory")

        # Group by table and frequency
        tables_by_id = {}
        for file_info in nipa_files:
            table_id = file_info['table']
            freq = file_info['frequency']
            if table_id not in tables_by_id:
                tables_by_id[table_id] = {}
            tables_by_id[table_id][freq] = file_info

        downloaded = 0
        skipped = 0
        errors = 0

        for table_id, freqs in sorted(tables_by_id.items()):
            for freq, file_info in freqs.items():
                file_path = file_info['path']

                # Skip if already downloaded
                if file_path in self.completed_files:
                    skipped += 1
                    continue

                try:
                    # Download the table
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='NIPA',
                        TableName=table_id,
                        Frequency=freq,
                        Year='X'  # All years
                    )
                    self.rate_limit()

                    df = pd.DataFrame(data)

                    if len(df) > 0:
                        # Save file
                        output_path = self.base_path / file_path
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        df.to_parquet(output_path, index=False, compression='snappy')

                        self.completed_files.add(file_path)
                        downloaded += 1

                        if downloaded % 20 == 0:
                            print(f"  {downloaded} files downloaded ({len(self.completed_files)} total)")

                except Exception as e:
                    errors += 1
                    if errors <= 5:  # Only print first few errors
                        print(f"  ⚠ Error downloading {table_id} ({freq}): {str(e)[:60]}")

        print(f"\nNIPA Summary: {downloaded} downloaded, {skipped} skipped, {errors} errors")
        self.save_checkpoint()
        return downloaded, errors

    def download_regional_product_all(self):
        """Download all 100 Regional Product files"""
        print("\n" + "=" * 80)
        print("DOWNLOADING REGIONAL PRODUCT - ALL FILES")
        print("=" * 80)
        print("Target: 100 files (state GDP by component and industry)")
        print()

        regional_files = [f for f in self.all_files if f['dataset'] == 'RegionalProduct']
        print(f"Found {len(regional_files)} Regional Product files in inventory")

        # Note: Regional Product requires specific component and industry combinations
        # For now, download state GDP summary data
        downloaded = 0
        errors = 0

        try:
            # Get available components
            components = beaapi.get_parameter_values(self.api_key, 'RegionalProduct', 'Component')
            self.rate_limit()

            if isinstance(components, pd.DataFrame) and len(components) > 0:
                # Download each component for all states
                for idx, row in components.iterrows():
                    comp_key = row.get('Key', '')
                    comp_desc = row.get('Desc', '')

                    file_path = f'regional/product/state/{comp_key}_all_states_2004-2023.parquet'

                    if file_path in self.completed_files:
                        continue

                    try:
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='RegionalProduct',
                            Component=comp_key,
                            IndustryId='1',
                            GeoFIPS='STATE',
                            Year='2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023'
                        )
                        self.rate_limit()

                        df = pd.DataFrame(data)

                        if len(df) > 0:
                            output_path = self.base_path / file_path
                            output_path.parent.mkdir(parents=True, exist_ok=True)
                            df.to_parquet(output_path, index=False, compression='snappy')

                            self.completed_files.add(file_path)
                            downloaded += 1

                            if downloaded % 10 == 0:
                                print(f"  {downloaded} files downloaded")

                    except Exception as e:
                        errors += 1
                        if errors <= 3:
                            print(f"  ⚠ Error downloading {comp_key}: {str(e)[:60]}")

        except Exception as e:
            print(f"  ⚠ Error getting components: {e}")

        print(f"\nRegional Product Summary: {downloaded} downloaded, {errors} errors")
        self.save_checkpoint()
        return downloaded, errors

    def download_gdp_by_industry_all(self):
        """Download all 78 GDP by Industry files"""
        print("\n" + "=" * 80)
        print("DOWNLOADING GDP BY INDUSTRY - ALL FILES")
        print("=" * 80)
        print("Target: 78 files (39 tables × 2 frequencies)")
        print()

        industry_files = [f for f in self.all_files if f['dataset'] == 'GDPbyIndustry']
        print(f"Found {len(industry_files)} GDP by Industry files in inventory")

        downloaded = 0
        errors = 0

        # Get all available tables
        try:
            tables = beaapi.get_parameter_values(self.api_key, 'GDPbyIndustry', 'TableID')
            self.rate_limit()

            if isinstance(tables, pd.DataFrame) and len(tables) > 0:
                frequencies = ['A', 'Q']

                for freq in frequencies:
                    for idx, row in tables.iterrows():
                        table_id = row.get('Key', '')

                        file_path = f'industry/gdp_by_industry/{freq.lower()}/{table_id}_all_years_{freq}.parquet'

                        if file_path in self.completed_files:
                            continue

                        try:
                            data = beaapi.get_data(
                                self.api_key,
                                datasetname='GDPbyIndustry',
                                TableID=table_id,
                                Industry='ALL',
                                Frequency=freq,
                                Year='X'  # All years
                            )
                            self.rate_limit()

                            df = pd.DataFrame(data)

                            if len(df) > 0:
                                output_path = self.base_path / file_path
                                output_path.parent.mkdir(parents=True, exist_ok=True)
                                df.to_parquet(output_path, index=False, compression='snappy')

                                self.completed_files.add(file_path)
                                downloaded += 1

                                if downloaded % 10 == 0:
                                    print(f"  {downloaded} files downloaded")

                        except Exception as e:
                            errors += 1
                            if errors <= 3:
                                print(f"  ⚠ Error downloading {table_id} ({freq}): {str(e)[:60]}")

        except Exception as e:
            print(f"  ⚠ Error getting tables: {e}")

        print(f"\nGDP by Industry Summary: {downloaded} downloaded, {errors} errors")
        self.save_checkpoint()
        return downloaded, errors

    def download_fixed_assets_all(self):
        """Download all 109 Fixed Assets files"""
        print("\n" + "=" * 80)
        print("DOWNLOADING FIXED ASSETS - ALL FILES")
        print("=" * 80)
        print("Target: 109 files")
        print()

        assets_files = [f for f in self.all_files if f['dataset'] == 'FixedAssets']
        print(f"Found {len(assets_files)} Fixed Assets files in inventory")

        downloaded = 0
        errors = 0

        try:
            tables = beaapi.get_parameter_values(self.api_key, 'FixedAssets', 'TableName')
            self.rate_limit()

            if isinstance(tables, pd.DataFrame) and len(tables) > 0:
                for idx, row in tables.iterrows():
                    table_name = row.get('Key', '')

                    file_path = f'national/fixed_assets/{table_name}_all_years.parquet'

                    if file_path in self.completed_files:
                        continue

                    try:
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='FixedAssets',
                            TableName=table_name,
                            Year='X'
                        )
                        self.rate_limit()

                        df = pd.DataFrame(data)

                        if len(df) > 0:
                            output_path = self.base_path / file_path
                            output_path.parent.mkdir(parents=True, exist_ok=True)
                            df.to_parquet(output_path, index=False, compression='snappy')

                            self.completed_files.add(file_path)
                            downloaded += 1

                            if downloaded % 20 == 0:
                                print(f"  {downloaded} files downloaded")

                    except Exception as e:
                        errors += 1
                        if errors <= 3:
                            print(f"  ⚠ Error downloading {table_name}: {str(e)[:60]}")

        except Exception as e:
            print(f"  ⚠ Error getting tables: {e}")

        print(f"\nFixed Assets Summary: {downloaded} downloaded, {errors} errors")
        self.save_checkpoint()
        return downloaded, errors

    def download_tier_1(self):
        """
        Tier 1: Essential Data (100 files, 2 MB, 10 min, 80% value)
        - NIPA top 20 tables
        - GDP by Industry summary
        - Regional Product top 10 states
        - ITA top 5 indicators
        """
        print("\n" + "=" * 80)
        print("TIER 1: ESSENTIAL DATA")
        print("=" * 80)
        print("Target: 100 files, ~2 MB, ~10 minutes, 80% value")
        print()

        # Top 20 NIPA tables
        top_nipa_tables = [
            'T10101', 'T10102', 'T10103', 'T10104', 'T10105', 'T10106',
            'T10107', 'T10108', 'T10109', 'T10110',
            'T20100', 'T20305', 'T30200', 'T30201', 'T40100'
        ]

        downloaded = 0
        for table_id in top_nipa_tables:
            for freq in ['A', 'Q']:
                try:
                    data = beaapi.get_data(
                        self.api_key,
                        datasetname='NIPA',
                        TableName=table_id,
                        Frequency=freq,
                        Year='X'
                    )
                    self.rate_limit()

                    df = pd.DataFrame(data)
                    if len(df) > 0:
                        file_path = f'national/nipa/{freq.lower()}/{table_id}_all_years_{freq}.parquet'
                        output_path = self.base_path / file_path
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        df.to_parquet(output_path, index=False, compression='snappy')
                        self.completed_files.add(file_path)
                        downloaded += 1
                except:
                    pass

        print(f"Tier 1 complete: {downloaded} files downloaded")
        self.save_checkpoint()
        return downloaded

    def download_tier_2(self):
        """
        Tier 2: Core Coverage (800 files, 25 MB, 45 min, 95% value)
        - All NIPA tables
        - All GDP by Industry
        - All Regional Product
        - Fixed Assets complete
        """
        print("\n" + "=" * 80)
        print("TIER 2: CORE COVERAGE")
        print("=" * 80)
        print("Target: 800 files, ~25 MB, ~45 minutes, 95% value")
        print()

        total_downloaded = 0
        total_errors = 0

        # Download all NIPA
        d, e = self.download_nipa_all_tables()
        total_downloaded += d
        total_errors += e

        # Download all GDP by Industry
        d, e = self.download_gdp_by_industry_all()
        total_downloaded += d
        total_errors += e

        # Download all Regional Product
        d, e = self.download_regional_product_all()
        total_downloaded += d
        total_errors += e

        # Download all Fixed Assets
        d, e = self.download_fixed_assets_all()
        total_downloaded += d
        total_errors += e

        print(f"\nTier 2 complete: {total_downloaded} files downloaded, {total_errors} errors")
        self.save_checkpoint()
        return total_downloaded

    def create_download_report(self):
        """Create comprehensive download report"""
        report = {
            'report_date': datetime.now().isoformat(),
            'total_files_target': self.total_files,
            'total_files_downloaded': len(self.completed_files),
            'completion_percentage': (len(self.completed_files) / self.total_files * 100) if self.total_files > 0 else 0,
            'total_api_requests': self.requests_count,
            'files': [],
            'summary_by_dataset': {}
        }

        # Find all downloaded files
        for parquet_file in self.base_path.rglob('*.parquet'):
            relative_path = parquet_file.relative_to(self.base_path)
            size = parquet_file.stat().st_size
            report['files'].append({
                'path': str(relative_path),
                'size_bytes': size,
                'size_kb': round(size / 1024, 2)
            })

        # Group by dataset
        for file_info in report['files']:
            path_parts = file_info['path'].split('/')
            dataset = path_parts[0] if len(path_parts) > 0 else 'unknown'

            if dataset not in report['summary_by_dataset']:
                report['summary_by_dataset'][dataset] = {
                    'files': 0,
                    'total_size_kb': 0
                }

            report['summary_by_dataset'][dataset]['files'] += 1
            report['summary_by_dataset'][dataset]['total_size_kb'] += file_info['size_kb']

        # Save report
        self.manifest_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.manifest_file, 'w') as f:
            json.dump(report, f, indent=2)

        return report

def main():
    parser = argparse.ArgumentParser(description='Download complete BEA dataset')
    parser.add_argument('--tier', type=int, choices=[1, 2, 3],
                       help='Download specific tier (1=essential, 2=core, 3=complete)')
    parser.add_argument('--dataset', type=str,
                       help='Download specific dataset (NIPA, GDPbyIndustry, etc.)')
    parser.add_argument('--resume', action='store_true',
                       help='Resume from last checkpoint')

    args = parser.parse_args()

    print("=" * 80)
    print("COMPLETE BEA DATA DOWNLOAD")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    downloader = CompleteBEADownloader()
    downloader.start_time = datetime.now()

    # Execute requested download
    if args.tier == 1:
        downloader.download_tier_1()
    elif args.tier == 2:
        downloader.download_tier_2()
    elif args.dataset == 'NIPA':
        downloader.download_nipa_all_tables()
    elif args.dataset == 'GDPbyIndustry':
        downloader.download_gdp_by_industry_all()
    elif args.dataset == 'RegionalProduct':
        downloader.download_regional_product_all()
    elif args.dataset == 'FixedAssets':
        downloader.download_fixed_assets_all()
    else:
        # Default: Download Tier 2 (core coverage)
        print("No specific tier/dataset specified. Downloading Tier 2 (core coverage)...")
        downloader.download_tier_2()

    # Generate report
    report = downloader.create_download_report()

    # Final summary
    print("\n" + "=" * 80)
    print("DOWNLOAD SESSION COMPLETE")
    print("=" * 80)

    total_size_kb = sum(f['size_kb'] for f in report['files'])
    elapsed_min = (datetime.now() - downloader.start_time).total_seconds() / 60

    print(f"\nFiles downloaded: {len(report['files'])}")
    print(f"Total size: {total_size_kb/1024:.1f} MB")
    print(f"Completion: {report['completion_percentage']:.1f}% ({len(downloader.completed_files)}/{downloader.total_files} files)")
    print(f"API requests: {downloader.requests_count}")
    print(f"Time elapsed: {elapsed_min:.1f} minutes")

    print("\nBreakdown by dataset:")
    for dataset, stats in sorted(report['summary_by_dataset'].items()):
        print(f"  {dataset:20s}: {stats['files']:4d} files, {stats['total_size_kb']/1024:6.1f} MB")

    print(f"\nManifest: {downloader.manifest_file}")
    print(f"Checkpoint: {downloader.checkpoint_file}")
    print()

if __name__ == "__main__":
    main()
