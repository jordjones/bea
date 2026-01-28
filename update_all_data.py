#!/usr/bin/env python3
"""
Comprehensive BEA & FRED Data Update Script
Updates all datasets: NIPA, Regional (FRED), Services Trade, Industry, etc.
Designed to run weekly/monthly as automated job
"""

import beaapi
from fredapi import Fred
import pandas as pd
from pathlib import Path
import time
from datetime import datetime, timedelta
import json
import os
from dotenv import load_dotenv
import sys

load_dotenv()

class DataUpdater:
    def __init__(self):
        self.bea_api_key = os.getenv('BEA_API_KEY')
        self.fred_api_key = os.getenv('FRED_API_KEY')

        if not self.bea_api_key:
            raise ValueError("BEA_API_KEY not found in environment")
        if not self.fred_api_key:
            raise ValueError("FRED_API_KEY not found in environment")

        self.fred = Fred(api_key=self.fred_api_key)
        self.base_path = Path('bea_data')

        self.updated = []
        self.errors = []
        self.skipped = []

    def log(self, message):
        """Log with timestamp"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] {message}")
        sys.stdout.flush()

    def should_update(self, file_path, max_age_days=7):
        """Check if file should be updated based on age"""
        if not file_path.exists():
            return True

        file_age = datetime.now() - datetime.fromtimestamp(file_path.stat().st_mtime)
        return file_age > timedelta(days=max_age_days)

    def update_nipa_quarterly(self):
        """Update quarterly NIPA tables (most frequently updated)"""
        self.log("=" * 80)
        self.log("UPDATING QUARTERLY NIPA TABLES")
        self.log("=" * 80)

        # Key quarterly tables that update frequently
        key_tables = [
            'T10101', 'T10102', 'T10103', 'T10104', 'T10105',  # GDP overview
            'T20100', 'T20200', 'T20300', 'T20400', 'T20500',  # Income & spending
            'T30100', 'T30200', 'T30300',  # Government
            'T50100', 'T50200',  # Investment
        ]

        updated_count = 0

        for table_id in key_tables:
            output_path = self.base_path / 'national' / 'nipa' / 'quarterly'
            filename = f'{table_id}_X_Q.parquet'
            file_path = output_path / filename

            # Check if update needed (weekly for quarterly data)
            if not self.should_update(file_path, max_age_days=7):
                self.log(f"  {table_id}: Skipped (updated < 7 days ago)")
                self.skipped.append(f"NIPA-Q-{table_id}")
                continue

            try:
                self.log(f"  {table_id}: Updating...", end='')

                data = beaapi.get_data(
                    self.bea_api_key,
                    datasetname='NIPA',
                    TableName=table_id,
                    Frequency='Q',
                    Year='X'
                )

                if isinstance(data, pd.DataFrame) and len(data) > 0:
                    data.attrs = {}
                    output_path.mkdir(parents=True, exist_ok=True)
                    data.to_parquet(file_path, index=False, compression='snappy')

                    self.updated.append({
                        'dataset': 'NIPA-Q',
                        'table': table_id,
                        'records': len(data),
                        'file': str(file_path)
                    })

                    updated_count += 1
                    print(f" ✓ {len(data)} records")
                else:
                    print(" ✗ No data")

            except Exception as e:
                self.errors.append({
                    'dataset': 'NIPA-Q',
                    'table': table_id,
                    'error': str(e)[:100]
                })
                print(f" ✗ {str(e)[:50]}")

            time.sleep(0.7)

        self.log(f"Quarterly NIPA: {updated_count} tables updated")
        return updated_count

    def update_monthly_nipa(self):
        """Update monthly NIPA tables"""
        self.log("=" * 80)
        self.log("UPDATING MONTHLY NIPA TABLES")
        self.log("=" * 80)

        monthly_tables = ['T20600', 'T20700B', 'T20805', 'T20806']
        current_year = datetime.now().year
        updated_count = 0

        for table_id in monthly_tables:
            output_path = self.base_path / 'national' / 'nipa' / 'monthly'
            filename = f'{table_id}_M.parquet'
            file_path = output_path / filename

            # Monthly data updates more frequently - check weekly
            if not self.should_update(file_path, max_age_days=7):
                self.log(f"  {table_id}: Skipped (updated < 7 days ago)")
                self.skipped.append(f"NIPA-M-{table_id}")
                continue

            try:
                self.log(f"  {table_id}: Updating...", end='')

                # Get current and previous year
                all_data = []
                for year in [current_year - 1, current_year]:
                    try:
                        data = beaapi.get_data(
                            self.bea_api_key,
                            datasetname='NIPA',
                            TableName=table_id,
                            Frequency='M',
                            Year=str(year)
                        )
                        if isinstance(data, pd.DataFrame) and len(data) > 0:
                            all_data.append(data)
                    except:
                        continue
                    time.sleep(0.5)

                if all_data:
                    combined = pd.concat(all_data, ignore_index=True)
                    combined.attrs = {}

                    output_path.mkdir(parents=True, exist_ok=True)
                    combined.to_parquet(file_path, index=False, compression='snappy')

                    self.updated.append({
                        'dataset': 'NIPA-M',
                        'table': table_id,
                        'records': len(combined)
                    })

                    updated_count += 1
                    print(f" ✓ {len(combined)} records")
                else:
                    print(" ✗ No data")

            except Exception as e:
                self.errors.append({
                    'dataset': 'NIPA-M',
                    'table': table_id,
                    'error': str(e)[:100]
                })
                print(f" ✗ {str(e)[:50]}")

        self.log(f"Monthly NIPA: {updated_count} tables updated")
        return updated_count

    def update_regional_fred(self):
        """Update state data from FRED (GDP and income)"""
        self.log("=" * 80)
        self.log("UPDATING REGIONAL DATA (FRED)")
        self.log("=" * 80)

        states = ['CA', 'TX', 'NY', 'FL', 'IL']  # Top 5 for quick update
        measures = ['NGSP', 'RGSP', 'PCPI']
        updated_count = 0

        for state in states:
            for measure in measures:
                series_id = f'{state}{measure}'
                output_path = self.base_path / 'regional' / 'states' / state
                filename = f'{measure}.parquet'
                file_path = output_path / filename

                # Regional data updates quarterly - check monthly
                if not self.should_update(file_path, max_age_days=30):
                    self.skipped.append(f"FRED-{series_id}")
                    continue

                try:
                    time.sleep(1)  # Rate limiting
                    data = self.fred.get_series(series_id)

                    if data is not None and len(data) > 0:
                        df = pd.DataFrame({'value': data})
                        df.index.name = 'date'
                        df = df.reset_index()

                        output_path.mkdir(parents=True, exist_ok=True)
                        df.to_parquet(file_path, index=False, compression='snappy')

                        self.updated.append({
                            'dataset': 'FRED',
                            'series': series_id,
                            'records': len(df)
                        })

                        updated_count += 1
                        self.log(f"  {series_id}: ✓ {len(df)} records")

                except Exception as e:
                    self.errors.append({
                        'dataset': 'FRED',
                        'series': series_id,
                        'error': str(e)[:100]
                    })

        self.log(f"Regional FRED: {updated_count} series updated")
        return updated_count

    def update_services_trade(self):
        """Update international services trade data"""
        self.log("=" * 80)
        self.log("UPDATING SERVICES TRADE")
        self.log("=" * 80)

        # Key countries and services for quick update
        countries = ['Canada', 'China', 'Mexico']
        services = ['AllServicesTrade', 'FinancialServices']
        trade_types = ['Exports', 'Imports']

        updated_count = 0

        for country in countries:
            for service in services:
                for trade in trade_types:
                    output_path = self.base_path / 'international' / 'services_trade'
                    filename = f'{service}_{country}_{trade}_A.parquet'
                    file_path = output_path / filename

                    # Services trade updates quarterly - check monthly
                    if not self.should_update(file_path, max_age_days=30):
                        self.skipped.append(f"ServTrade-{country}-{service}")
                        continue

                    try:
                        data = beaapi.get_data(
                            self.bea_api_key,
                            datasetname='IntlServTrade',
                            Indicator=service,
                            AreaOrCountry=country,
                            TradeDirection=trade,
                            Year='ALL',
                            Frequency='A'
                        )

                        if isinstance(data, pd.DataFrame) and len(data) > 0:
                            data.attrs = {}
                            output_path.mkdir(parents=True, exist_ok=True)
                            data.to_parquet(file_path, index=False, compression='snappy')

                            self.updated.append({
                                'dataset': 'ServTrade',
                                'series': f'{country}-{service}-{trade}',
                                'records': len(data)
                            })

                            updated_count += 1
                            self.log(f"  {country}-{service}-{trade}: ✓")

                    except Exception as e:
                        self.errors.append({
                            'dataset': 'ServTrade',
                            'series': f'{country}-{service}',
                            'error': str(e)[:100]
                        })

                    time.sleep(0.6)

        self.log(f"Services Trade: {updated_count} series updated")
        return updated_count

    def generate_report(self):
        """Generate update report"""
        report = {
            'update_date': datetime.now().isoformat(),
            'updated_count': len(self.updated),
            'skipped_count': len(self.skipped),
            'error_count': len(self.errors),
            'updated_files': self.updated,
            'errors': self.errors,
            'summary_by_dataset': {}
        }

        # Group by dataset
        for item in self.updated:
            dataset = item['dataset']
            if dataset not in report['summary_by_dataset']:
                report['summary_by_dataset'][dataset] = {'files': 0, 'records': 0}
            report['summary_by_dataset'][dataset]['files'] += 1
            if 'records' in item:
                report['summary_by_dataset'][dataset]['records'] += item['records']

        # Save report
        report_path = self.base_path / 'metadata' / 'last_update.json'
        report_path.parent.mkdir(parents=True, exist_ok=True)

        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        return report

def main():
    print("=" * 80)
    print("BEA & FRED DATA UPDATE")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    try:
        updater = DataUpdater()
        start_time = datetime.now()

        # Update datasets in order of update frequency
        nipa_q = updater.update_nipa_quarterly()
        nipa_m = updater.update_monthly_nipa()
        fred = updater.update_regional_fred()
        services = updater.update_services_trade()

        # Generate report
        report = updater.generate_report()
        elapsed = (datetime.now() - start_time).total_seconds() / 60

        # Summary
        print()
        print("=" * 80)
        print("UPDATE COMPLETE")
        print("=" * 80)
        print()
        print(f"Updated: {len(updater.updated)} files")
        print(f"Skipped: {len(updater.skipped)} files (up to date)")
        print(f"Errors: {len(updater.errors)}")
        print(f"Time: {elapsed:.1f} minutes")
        print()

        if report['summary_by_dataset']:
            print("By dataset:")
            for dataset, stats in report['summary_by_dataset'].items():
                records = stats.get('records', 0)
                print(f"  {dataset:15s}: {stats['files']:3d} files, {records:,} records")

        print()
        print(f"Report saved: {updater.base_path}/metadata/last_update.json")
        print()

        # Exit code based on errors
        if len(updater.errors) > 0:
            print(f"⚠️  WARNING: {len(updater.errors)} errors occurred")
            return 1
        else:
            print("✓ All updates successful")
            return 0

    except Exception as e:
        print()
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
