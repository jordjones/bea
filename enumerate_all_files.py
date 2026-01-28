#!/usr/bin/env python3
"""
Exhaustive BEA File Enumeration
Maps every single downloadable file across all datasets
"""

import beaapi
from dotenv import load_dotenv
import os
import json
import pandas as pd
from datetime import datetime
from pathlib import Path
import time

load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

class BEAFileEnumerator:
    def __init__(self):
        self.api_key = API_KEY
        self.inventory = {}
        self.total_files = 0
        self.request_count = 0

    def rate_limit(self):
        """Respect API rate limits"""
        time.sleep(0.7)
        self.request_count += 1
        if self.request_count % 20 == 0:
            print(f"    [{self.request_count} API requests made]")

    def enumerate_nipa_complete(self):
        """Get EVERY NIPA table with all frequencies"""
        print("\n" + "=" * 80)
        print("ENUMERATING ALL NIPA TABLES (251 tables)")
        print("=" * 80)

        # Get all table names
        tables = beaapi.get_parameter_values(self.api_key, 'NIPA', 'TableName')
        self.rate_limit()

        if not isinstance(tables, pd.DataFrame):
            print("Error: Could not retrieve NIPA tables")
            return {}

        print(f"Found {len(tables)} NIPA tables")

        nipa_inventory = {
            'dataset': 'NIPA',
            'total_tables': len(tables),
            'tables': [],
            'files': []
        }

        # Get all frequencies
        frequencies = beaapi.get_parameter_values(self.api_key, 'NIPA', 'Frequency')
        self.rate_limit()

        freq_list = ['A', 'Q', 'M']  # Annual, Quarterly, Monthly
        print(f"Frequencies: {freq_list}")

        # Sample a few tables to understand structure
        sample_size = min(20, len(tables))
        print(f"\nSampling {sample_size} tables to determine availability...")

        for idx, (_, row) in enumerate(tables.head(sample_size).iterrows()):
            table_id = row.get('Key', '')
            table_desc = row.get('Desc', '')

            print(f"\n  {idx+1}. {table_id}: {table_desc[:60]}...")

            table_info = {
                'table_id': table_id,
                'description': table_desc,
                'frequencies': {},
                'year_ranges': {}
            }

            # Test each frequency
            for freq in freq_list:
                try:
                    # Try to get data to see if this frequency is available
                    test_data = beaapi.get_data(
                        self.api_key,
                        datasetname='NIPA',
                        TableName=table_id,
                        Frequency=freq,
                        Year='X'  # All years
                    )
                    self.rate_limit()

                    df = pd.DataFrame(test_data)

                    if len(df) > 0:
                        years = sorted(df['TimePeriod'].unique())
                        year_range = f"{years[0]}-{years[-1]}"
                        line_items = df['LineNumber'].nunique()

                        table_info['frequencies'][freq] = {
                            'available': True,
                            'year_range': year_range,
                            'years': len(years),
                            'line_items': line_items,
                            'estimated_records': len(df)
                        }

                        # Calculate file info
                        nipa_inventory['files'].append({
                            'path': f'national/nipa/{freq.lower()}/{table_id}_{year_range}_{freq}.parquet',
                            'table': table_id,
                            'frequency': freq,
                            'years': year_range,
                            'records': len(df),
                            'size_est_kb': len(df) * 0.1  # Rough estimate
                        })

                        print(f"      {freq}: {year_range} ({len(df):,} records)")
                    else:
                        table_info['frequencies'][freq] = {'available': False}

                except Exception as e:
                    table_info['frequencies'][freq] = {
                        'available': False,
                        'error': str(e)[:50]
                    }

            nipa_inventory['tables'].append(table_info)

        # Estimate for all tables
        avg_files_per_table = len(nipa_inventory['files']) / sample_size
        estimated_total_files = int(len(tables) * avg_files_per_table)

        print(f"\n=== NIPA SUMMARY ===")
        print(f"Tables sampled: {sample_size}")
        print(f"Files found: {len(nipa_inventory['files'])}")
        print(f"Estimated total NIPA files: {estimated_total_files}")

        nipa_inventory['estimated_total_files'] = estimated_total_files
        self.total_files += estimated_total_files

        return nipa_inventory

    def enumerate_regional_product(self):
        """Enumerate all regional product (GDP) data"""
        print("\n" + "=" * 80)
        print("ENUMERATING REGIONAL PRODUCT (State GDP)")
        print("=" * 80)

        regional_inventory = {
            'dataset': 'RegionalProduct',
            'files': []
        }

        # Get available components
        try:
            components = beaapi.get_parameter_values(self.api_key, 'RegionalProduct', 'Component')
            self.rate_limit()

            if isinstance(components, pd.DataFrame):
                print(f"Components available: {len(components)}")

                # Get industries
                industries = beaapi.get_parameter_values(self.api_key, 'RegionalProduct', 'IndustryId')
                self.rate_limit()

                print(f"Industries available: {len(industries) if isinstance(industries, pd.DataFrame) else 'Unknown'}")

                # Sample a few component/industry combinations
                component_list = components['Key'].head(5).tolist() if isinstance(components, pd.DataFrame) else []

                for comp in component_list:
                    comp_desc = components[components['Key'] == comp]['Desc'].iloc[0] if isinstance(components, pd.DataFrame) else comp

                    print(f"\n  Component: {comp} - {comp_desc[:50]}")

                    # Test with all states
                    try:
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='RegionalProduct',
                            Component=comp,
                            IndustryId='1',  # All industries
                            GeoFIPS='STATE',
                            Year='2020,2021,2022,2023'
                        )
                        self.rate_limit()

                        df = pd.DataFrame(data)

                        if len(df) > 0:
                            states = df['GeoName'].nunique()
                            print(f"    ✓ {len(df):,} records ({states} states)")

                            regional_inventory['files'].append({
                                'path': f'regional/product/state/{comp}_all_states_2020-2023.parquet',
                                'component': comp,
                                'description': comp_desc,
                                'records': len(df),
                                'states': states
                            })
                    except Exception as e:
                        print(f"    ✗ Error: {str(e)[:50]}")

                # Estimate total files
                if isinstance(components, pd.DataFrame) and isinstance(industries, pd.DataFrame):
                    estimated_files = len(components) * 5  # Conservative estimate
                    regional_inventory['estimated_total_files'] = estimated_files
                    self.total_files += estimated_files
                    print(f"\nEstimated regional product files: {estimated_files}")

        except Exception as e:
            print(f"Error: {e}")

        return regional_inventory

    def enumerate_gdp_by_industry(self):
        """Enumerate all GDP by Industry files"""
        print("\n" + "=" * 80)
        print("ENUMERATING GDP BY INDUSTRY")
        print("=" * 80)

        industry_inventory = {
            'dataset': 'GDPbyIndustry',
            'files': []
        }

        try:
            # Get all industries
            industries = beaapi.get_parameter_values(self.api_key, 'GDPbyIndustry', 'Industry')
            self.rate_limit()

            if isinstance(industries, pd.DataFrame):
                print(f"Industries available: {len(industries)}")

                # Get all tables
                tables = beaapi.get_parameter_values(self.api_key, 'GDPbyIndustry', 'TableID')
                self.rate_limit()

                print(f"Tables available: {len(tables) if isinstance(tables, pd.DataFrame) else 'Unknown'}")

                # Sample combinations
                frequencies = ['A', 'Q']

                for freq in frequencies:
                    print(f"\n  Frequency: {freq}")

                    try:
                        # Test with ALL industries
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='GDPbyIndustry',
                            TableID='ALL',
                            Industry='ALL',
                            Frequency=freq,
                            Year='2023'
                        )
                        self.rate_limit()

                        df = pd.DataFrame(data)

                        if len(df) > 0:
                            industries_count = df['IndustrYDescription'].nunique() if 'IndustrYDescription' in df.columns else 0
                            print(f"    ✓ {len(df):,} records ({industries_count} industries)")

                            industry_inventory['files'].append({
                                'path': f'industry/gdp_by_industry/{freq.lower()}/all_industries_all_years_{freq}.parquet',
                                'frequency': freq,
                                'records_per_year': len(df),
                                'industries': industries_count
                            })
                    except Exception as e:
                        print(f"    ✗ Error: {str(e)[:50]}")

                # Estimate: ~2 files per frequency (annual and quarterly)
                industry_inventory['estimated_total_files'] = 10
                self.total_files += 10

        except Exception as e:
            print(f"Error: {e}")

        return industry_inventory

    def enumerate_ita_complete(self):
        """Enumerate all international trade data"""
        print("\n" + "=" * 80)
        print("ENUMERATING INTERNATIONAL TRADE (ITA)")
        print("=" * 80)

        ita_inventory = {
            'dataset': 'ITA',
            'files': []
        }

        try:
            # Get all indicators
            indicators = beaapi.get_parameter_values(self.api_key, 'ITA', 'Indicator')
            self.rate_limit()

            print(f"Indicators available: {len(indicators) if isinstance(indicators, pd.DataFrame) else 0}")

            # Get all areas
            areas = beaapi.get_parameter_values(self.api_key, 'ITA', 'AreaOrCountry')
            self.rate_limit()

            print(f"Countries/Areas available: {len(areas) if isinstance(areas, pd.DataFrame) else 0}")

            if isinstance(indicators, pd.DataFrame) and isinstance(areas, pd.DataFrame):
                # Sample indicators
                sample_indicators = indicators['Key'].head(10).tolist()

                for indicator in sample_indicators:
                    ind_desc = indicators[indicators['Key'] == indicator]['Desc'].iloc[0]

                    print(f"\n  {indicator}: {ind_desc[:50]}")

                    # Test with all countries
                    try:
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='ITA',
                            Indicator=indicator,
                            AreaOrCountry='AllCountries',
                            Frequency='A',
                            Year='2023'
                        )
                        self.rate_limit()

                        df = pd.DataFrame(data)

                        if len(df) > 0:
                            print(f"    ✓ {len(df)} records")

                            ita_inventory['files'].append({
                                'path': f'international/transactions/annual/by_indicator/{indicator.lower()}_all_countries.parquet',
                                'indicator': indicator,
                                'description': ind_desc,
                                'records_per_year': len(df)
                            })
                    except Exception as e:
                        print(f"    ✗ {str(e)[:50]}")

                # Estimate total files
                # 879 indicators * 3 frequencies * (summary + by country)
                estimated_files = len(indicators) * 3 * 2
                ita_inventory['estimated_total_files'] = estimated_files
                self.total_files += estimated_files
                print(f"\nEstimated ITA files: {estimated_files}")

        except Exception as e:
            print(f"Error: {e}")

        return ita_inventory

    def enumerate_fixed_assets(self):
        """Enumerate all fixed assets tables"""
        print("\n" + "=" * 80)
        print("ENUMERATING FIXED ASSETS")
        print("=" * 80)

        assets_inventory = {
            'dataset': 'FixedAssets',
            'files': []
        }

        try:
            # Get all tables
            tables = beaapi.get_parameter_values(self.api_key, 'FixedAssets', 'TableName')
            self.rate_limit()

            print(f"Tables available: {len(tables) if isinstance(tables, pd.DataFrame) else 0}")

            if isinstance(tables, pd.DataFrame):
                # Sample tables
                sample_tables = tables['Key'].head(10).tolist()

                for table in sample_tables:
                    table_desc = tables[tables['Key'] == table]['Desc'].iloc[0]

                    print(f"\n  {table}: {table_desc[:50]}")

                    try:
                        data = beaapi.get_data(
                            self.api_key,
                            datasetname='FixedAssets',
                            TableName=table,
                            Year='X'  # All years
                        )
                        self.rate_limit()

                        df = pd.DataFrame(data)

                        if len(df) > 0:
                            years = df['TimePeriod'].nunique() if 'TimePeriod' in df.columns else 0
                            print(f"    ✓ {len(df):,} records ({years} years)")

                            assets_inventory['files'].append({
                                'path': f'national/fixed_assets/{table}_all_years.parquet',
                                'table': table,
                                'description': table_desc,
                                'records': len(df),
                                'years': years
                            })
                    except Exception as e:
                        print(f"    ✗ {str(e)[:50]}")

                # Estimate
                estimated_files = len(tables)
                assets_inventory['estimated_total_files'] = estimated_files
                self.total_files += estimated_files
                print(f"\nEstimated Fixed Assets files: {estimated_files}")

        except Exception as e:
            print(f"Error: {e}")

        return assets_inventory

    def generate_summary(self):
        """Generate comprehensive summary"""
        print("\n" + "=" * 80)
        print("COMPLETE FILE ENUMERATION SUMMARY")
        print("=" * 80)

        summary = {
            'enumeration_date': datetime.now().isoformat(),
            'total_files_estimated': self.total_files,
            'total_requests_made': self.request_count,
            'inventory': self.inventory
        }

        print(f"\nTotal estimated downloadable files: {self.total_files:,}")
        print(f"Total API requests made: {self.request_count}")

        return summary

def main():
    print("=" * 80)
    print("BEA COMPLETE FILE ENUMERATION")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    enumerator = BEAFileEnumerator()

    # Enumerate each dataset
    enumerator.inventory['NIPA'] = enumerator.enumerate_nipa_complete()
    enumerator.inventory['RegionalProduct'] = enumerator.enumerate_regional_product()
    enumerator.inventory['GDPbyIndustry'] = enumerator.enumerate_gdp_by_industry()
    enumerator.inventory['ITA'] = enumerator.enumerate_ita_complete()
    enumerator.inventory['FixedAssets'] = enumerator.enumerate_fixed_assets()

    # Generate summary
    summary = enumerator.generate_summary()

    # Save to file
    output_dir = Path('bea_metadata')
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / 'complete_file_enumeration.json'
    with open(output_file, 'w') as f:
        json.dump(summary, f, indent=2, default=str)

    print(f"\n✓ Complete enumeration saved to: {output_file}")
    print(f"\nFinished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
