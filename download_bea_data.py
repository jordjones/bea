#!/usr/bin/env python3
"""
BEA Data Download Script
Implements tier-based download strategy with rate limiting and progress tracking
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

# Load API key
load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

class BEADownloader:
    def __init__(self, base_path='bea_data'):
        self.base_path = Path(base_path)
        self.api_key = API_KEY
        self.requests_count = 0
        self.requests_per_minute = 90  # 10% buffer under limit
        self.delay = 60.0 / self.requests_per_minute
        self.start_time = None
        self.progress_file = self.base_path / 'metadata' / 'download_progress.json'

    def load_progress(self):
        """Load download progress"""
        if self.progress_file.exists():
            with open(self.progress_file, 'r') as f:
                return json.load(f)
        return None

    def save_progress(self, tier, dataset, table, year, status):
        """Save download progress"""
        progress = self.load_progress() or {}
        progress.update({
            'tier_completed': tier,
            'last_dataset': dataset,
            'last_table': table,
            'last_year': year,
            'status': status,
            'requests_made': self.requests_count,
            'last_updated': datetime.now().isoformat()
        })

        with open(self.progress_file, 'w') as f:
            json.dump(progress, f, indent=2)

    def rate_limit(self):
        """Enforce rate limiting"""
        time.sleep(self.delay)
        self.requests_count += 1

        if self.requests_count % 50 == 0:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            rate = self.requests_count / (elapsed / 60)
            print(f"  Progress: {self.requests_count} requests, {rate:.1f} req/min")

    def download_nipa_table(self, table_name, frequency, years, output_dir):
        """Download a specific NIPA table"""
        try:
            print(f"    Downloading {table_name} ({frequency}, {years})...")

            data = beaapi.get_data(
                self.api_key,
                datasetname='NIPA',
                TableName=table_name,
                Frequency=frequency,
                Year=years
            )

            self.rate_limit()

            df = pd.DataFrame(data)

            if len(df) > 0:
                # Create output directory
                output_path = self.base_path / output_dir
                output_path.mkdir(parents=True, exist_ok=True)

                # Save as parquet (primary)
                filename = f"{table_name}_{years.replace(',', '-')}_{frequency}.parquet"
                df.to_parquet(output_path / filename, index=False, compression='snappy')

                print(f"      ✓ Saved: {filename} ({len(df)} records)")
                return df
            else:
                print(f"      ⚠ No data returned")
                return None

        except Exception as e:
            print(f"      ✗ Error: {e}")
            return None

    def download_gdp_by_industry(self, frequency, years, output_dir):
        """Download GDP by Industry data"""
        try:
            print(f"    Downloading GDP by Industry ({frequency}, {years})...")

            data = beaapi.get_data(
                self.api_key,
                datasetname='GDPbyIndustry',
                TableID='ALL',
                Industry='ALL',
                Frequency=frequency,
                Year=years
            )

            self.rate_limit()

            df = pd.DataFrame(data)

            if len(df) > 0:
                output_path = self.base_path / output_dir
                output_path.mkdir(parents=True, exist_ok=True)

                filename = f"all_industries_{years.replace(',', '-')}_{frequency}.parquet"
                df.to_parquet(output_path / filename, index=False, compression='snappy')

                print(f"      ✓ Saved: {filename} ({len(df)} records)")
                return df
            else:
                print(f"      ⚠ No data returned")
                return None

        except Exception as e:
            print(f"      ✗ Error: {e}")
            return None

    def download_regional_income(self, years, output_dir):
        """Download state personal income data"""
        try:
            print(f"    Downloading Regional Income - States ({years})...")

            data = beaapi.get_data(
                self.api_key,
                datasetname='RegionalProduct',  # Using RegionalProduct as RegionalIncome is disabled
                Component='SAGDP2N',
                IndustryId='1',
                GeoFIPS='STATE',
                Year=years
            )

            self.rate_limit()

            df = pd.DataFrame(data)

            if len(df) > 0:
                output_path = self.base_path / output_dir
                output_path.mkdir(parents=True, exist_ok=True)

                filename = f"state_gdp_{years.replace(',', '-')}.parquet"
                df.to_parquet(output_path / filename, index=False, compression='snappy')

                print(f"      ✓ Saved: {filename} ({len(df)} records)")
                return df
            else:
                print(f"      ⚠ No data returned")
                return None

        except Exception as e:
            print(f"      ✗ Error: {e}")
            return None

    def download_tier_1(self):
        """
        Tier 1: Critical Economic Indicators
        - NIPA GDP tables (quarterly, recent 10 years)
        - GDP by industry (quarterly, recent 5 years)
        """
        print("\n" + "=" * 80)
        print("TIER 1: CRITICAL ECONOMIC INDICATORS")
        print("=" * 80)
        print("Expected: ~150 MB, ~10-15 minutes")
        print()

        self.start_time = datetime.now()
        tier_data = []

        # Key NIPA tables - Quarterly, Recent 10 years
        nipa_tables = [
            ('T10105', 'GDP in current dollars'),
            ('T10106', 'GDP in chained dollars'),
            ('T10101', 'GDP percent change'),
            ('T20305', 'Personal income and outlays'),
        ]

        years_recent = '2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024'

        print("1. NIPA Tables - Quarterly Data (2014-2024)")
        for table_id, description in nipa_tables:
            print(f"  {description}")
            df = self.download_nipa_table(
                table_id,
                'Q',
                years_recent,
                'national/nipa/quarterly/gdp'
            )
            if df is not None:
                tier_data.append(('NIPA', table_id, len(df)))

            self.save_progress(1, 'NIPA', table_id, years_recent, 'in_progress')

        # NIPA - Annual historical (key table only)
        print("\n2. NIPA GDP Historical - Annual (1929-2024)")
        df = self.download_nipa_table(
            'T10105',
            'A',
            'X',  # All years
            'national/nipa/annual/gdp'
        )
        if df is not None:
            tier_data.append(('NIPA', 'T10105_annual', len(df)))

        # GDP by Industry - Quarterly, Recent 5 years
        years_recent_5 = '2019,2020,2021,2022,2023,2024'
        print("\n3. GDP by Industry - Quarterly (2019-2024)")
        df = self.download_gdp_by_industry(
            'Q',
            years_recent_5,
            'industry/gdp_by_industry/quarterly'
        )
        if df is not None:
            tier_data.append(('GDPbyIndustry', 'quarterly', len(df)))

        # Summary
        self.save_progress(1, 'Complete', 'Tier1', 'All', 'completed')

        print("\n" + "=" * 80)
        print("TIER 1 DOWNLOAD COMPLETE")
        print("=" * 80)

        total_records = sum(count for _, _, count in tier_data)
        elapsed = (datetime.now() - self.start_time).total_seconds() / 60

        print(f"\nDatasets downloaded: {len(tier_data)}")
        print(f"Total records: {total_records:,}")
        print(f"Total requests: {self.requests_count}")
        print(f"Time elapsed: {elapsed:.1f} minutes")
        print(f"Average rate: {self.requests_count / elapsed:.1f} requests/minute")

        return tier_data

    def download_tier_2(self):
        """
        Tier 2: Regional Data
        - State GDP (annual, recent 20 years)
        - State personal income (annual, recent 20 years)
        """
        print("\n" + "=" * 80)
        print("TIER 2: REGIONAL DATA")
        print("=" * 80)
        print("Expected: ~200 MB, ~25 minutes")
        print()

        if self.start_time is None:
            self.start_time = datetime.now()

        tier_data = []

        # State GDP - Recent 20 years
        years_20 = '2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023'

        print("1. State GDP (2004-2023)")
        df = self.download_regional_income(
            years_20,
            'regional/product/state'
        )
        if df is not None:
            tier_data.append(('RegionalProduct', 'state_gdp', len(df)))

        self.save_progress(2, 'Complete', 'Tier2', 'All', 'completed')

        print("\n" + "=" * 80)
        print("TIER 2 DOWNLOAD COMPLETE")
        print("=" * 80)

        total_records = sum(count for _, _, count in tier_data)

        print(f"\nDatasets downloaded: {len(tier_data)}")
        print(f"Total records: {total_records:,}")

        return tier_data

    def validate_download(self, tier_data):
        """Validate downloaded data"""
        print("\n" + "=" * 80)
        print("VALIDATION")
        print("=" * 80)

        for dataset, table, count in tier_data:
            status = "✓" if count > 0 else "✗"
            print(f"{status} {dataset} - {table}: {count:,} records")

        total = sum(count for _, _, count in tier_data)
        print(f"\nTotal records: {total:,}")

        if total > 0:
            print("\n✓ Download validation passed")
            return True
        else:
            print("\n✗ Download validation failed - no data retrieved")
            return False

    def create_summary_report(self):
        """Create download summary report"""
        report_path = self.base_path / 'metadata' / 'download_report.json'

        report = {
            'download_date': datetime.now().isoformat(),
            'total_requests': self.requests_count,
            'tiers_completed': [],
            'files_created': []
        }

        # Find all parquet files
        for parquet_file in self.base_path.rglob('*.parquet'):
            relative_path = parquet_file.relative_to(self.base_path)
            size = parquet_file.stat().st_size
            report['files_created'].append({
                'path': str(relative_path),
                'size_bytes': size,
                'size_mb': round(size / (1024 * 1024), 2)
            })

        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"\n✓ Summary report saved to: {report_path}")

        return report

def main():
    parser = argparse.ArgumentParser(description='Download BEA economic data')
    parser.add_argument('--tier', type=int, choices=[1, 2, 3, 4, 5, 6],
                       help='Download specific tier')
    parser.add_argument('--tiers', type=str,
                       help='Download tier range (e.g., 1-4)')
    parser.add_argument('--all', action='store_true',
                       help='Download all tiers')
    parser.add_argument('--resume', action='store_true',
                       help='Resume from last checkpoint')

    args = parser.parse_args()

    print("=" * 80)
    print("BEA DATA DOWNLOAD")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"API Key: {API_KEY[:8]}...{API_KEY[-4:]}")
    print()

    downloader = BEADownloader()

    # Determine what to download
    if args.tier:
        tiers_to_download = [args.tier]
    elif args.tiers:
        start, end = map(int, args.tiers.split('-'))
        tiers_to_download = list(range(start, end + 1))
    elif args.all:
        tiers_to_download = [1, 2, 3, 4, 5, 6]
    else:
        # Default to Tier 1
        tiers_to_download = [1]

    print(f"Downloading tiers: {tiers_to_download}")
    print()

    all_tier_data = []

    # Download requested tiers
    for tier in tiers_to_download:
        if tier == 1:
            tier_data = downloader.download_tier_1()
            all_tier_data.extend(tier_data)
        elif tier == 2:
            tier_data = downloader.download_tier_2()
            all_tier_data.extend(tier_data)
        else:
            print(f"\nTier {tier} not yet implemented")

    # Validate
    if all_tier_data:
        downloader.validate_download(all_tier_data)

    # Create summary
    report = downloader.create_summary_report()

    # Final summary
    print("\n" + "=" * 80)
    print("DOWNLOAD COMPLETE")
    print("=" * 80)

    total_size_mb = sum(f['size_mb'] for f in report['files_created'])

    print(f"\nFiles created: {len(report['files_created'])}")
    print(f"Total size: {total_size_mb:.1f} MB")
    print(f"Total requests: {downloader.requests_count}")
    print(f"\nData location: {downloader.base_path}")
    print(f"Report: {downloader.base_path}/metadata/download_report.json")

    print("\nNext steps:")
    print("  • Validate: python3 validate_data.py")
    print("  • Analyze: python3 examples/python_gdp_example.py")
    print("  • View files: ls -lh bea_data/national/nipa/quarterly/gdp/")
    print()

if __name__ == "__main__":
    main()
