#!/usr/bin/env python3
"""
Detailed BEA Data Inventory - Sample actual data structures
"""

import beaapi
from dotenv import load_dotenv
import os
import json
import pandas as pd
from collections import defaultdict

load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

def analyze_nipa_structure():
    """Analyze NIPA data structure by sampling"""
    print("\n" + "=" * 80)
    print("NIPA DATA STRUCTURE ANALYSIS")
    print("=" * 80)

    # Sample one table to understand structure
    sample = beaapi.get_data(
        API_KEY,
        datasetname='NIPA',
        TableName='T10105',  # GDP in current dollars
        Frequency='Q',
        Year='2024'
    )

    df = pd.DataFrame(sample)

    print(f"\nSample table: T10105 (GDP Current Dollars)")
    print(f"Rows: {len(df)}")
    print(f"Columns: {list(df.columns)}")
    print(f"\nUnique values per column:")
    for col in df.columns:
        unique_count = df[col].nunique()
        print(f"  {col}: {unique_count} unique values")

    print(f"\nUnique frequencies available: {df['METRIC_NAME'].unique()}")
    print(f"Unique units: {df['UNIT_MULT'].unique()}")
    print(f"Line items in table: {df['LineNumber'].nunique()}")

    # Get all frequencies for this table
    freq_analysis = {}
    for freq in ['A', 'Q', 'M']:
        try:
            data = beaapi.get_data(
                API_KEY,
                datasetname='NIPA',
                TableName='T10105',
                Frequency=freq,
                Year='2023,2024'
            )
            freq_df = pd.DataFrame(data)
            freq_analysis[freq] = len(freq_df)
            print(f"  {freq}: {len(freq_df)} records")
        except:
            freq_analysis[freq] = 0
            print(f"  {freq}: Not available")

    return {
        'sample_table': 'T10105',
        'columns': list(df.columns),
        'frequency_analysis': freq_analysis
    }

def analyze_regional_structure():
    """Analyze regional data structure"""
    print("\n" + "=" * 80)
    print("REGIONAL DATA STRUCTURE ANALYSIS")
    print("=" * 80)

    try:
        # Try RegionalProduct instead (state GDP)
        sample = beaapi.get_data(
            API_KEY,
            datasetname='RegionalProduct',
            Component='SAGDP2N',  # GDP by state
            IndustryId='1',  # All industries
            GeoFIPS='STATE',
            Year='2023'
        )

        df = pd.DataFrame(sample)

        print(f"\nSample: State GDP 2023")
        print(f"Rows: {len(df)}")
        print(f"Columns: {list(df.columns)}")
        print(f"States: {df['GeoName'].nunique()}")

        return {
            'dataset': 'RegionalProduct',
            'columns': list(df.columns),
            'geographies': int(df['GeoName'].nunique())
        }
    except Exception as e:
        print(f"Error: {e}")
        return {}

def analyze_international_structure():
    """Analyze international data structure"""
    print("\n" + "=" * 80)
    print("INTERNATIONAL DATA STRUCTURE ANALYSIS")
    print("=" * 80)

    try:
        # Sample ITA data
        sample = beaapi.get_data(
            API_KEY,
            datasetname='ITA',
            Indicator='BalGds',  # Balance on goods
            AreaOrCountry='AllCountries',
            Frequency='A',
            Year='2023'
        )

        df = pd.DataFrame(sample)

        print(f"\nSample: International Trade (Balance on Goods)")
        print(f"Rows: {len(df)}")
        print(f"Columns: {list(df.columns)}")
        if 'AreaOrCountry' in df.columns:
            print(f"Countries: {df['AreaOrCountry'].nunique()}")

        return {
            'dataset': 'ITA',
            'columns': list(df.columns),
            'sample_size': len(df)
        }
    except Exception as e:
        print(f"Error: {e}")
        return {}

def catalog_all_datasets():
    """Create comprehensive catalog of all available data points"""
    print("\n" + "=" * 80)
    print("COMPREHENSIVE DATA CATALOG")
    print("=" * 80)

    catalog = {}

    # NIPA
    print("\n1. NIPA - National Income and Product Accounts")
    tables = beaapi.get_parameter_values(API_KEY, 'NIPA', 'TableName')
    if isinstance(tables, pd.DataFrame):
        nipa_tables = []
        for _, row in tables.iterrows():
            nipa_tables.append({
                'table_id': row.get('Key', ''),
                'description': row.get('Desc', '')[:100]
            })
        catalog['NIPA'] = {
            'table_count': len(nipa_tables),
            'frequencies': ['A', 'Q', 'M'],
            'year_range': '1929-2024',
            'tables': nipa_tables[:20]  # Sample first 20
        }
        print(f"  Tables: {len(nipa_tables)}")

    # GDPbyIndustry
    print("\n2. GDPbyIndustry")
    try:
        industries = beaapi.get_parameter_values(API_KEY, 'GDPbyIndustry', 'Industry')
        if isinstance(industries, pd.DataFrame):
            catalog['GDPbyIndustry'] = {
                'industry_count': len(industries),
                'frequencies': ['A', 'Q'],
                'year_range': '1947-2024'
            }
            print(f"  Industries: {len(industries)}")
    except Exception as e:
        print(f"  Error: {e}")

    # ITA
    print("\n3. ITA - International Transactions")
    try:
        indicators = beaapi.get_parameter_values(API_KEY, 'ITA', 'Indicator')
        areas = beaapi.get_parameter_values(API_KEY, 'ITA', 'AreaOrCountry')

        if isinstance(indicators, pd.DataFrame):
            print(f"  Indicators: {len(indicators)}")
        if isinstance(areas, pd.DataFrame):
            print(f"  Countries/Areas: {len(areas)}")

        catalog['ITA'] = {
            'indicator_count': len(indicators) if isinstance(indicators, pd.DataFrame) else 0,
            'area_count': len(areas) if isinstance(areas, pd.DataFrame) else 0,
            'frequencies': ['A', 'Q', 'QSA'],
            'year_range': '1960-2024'
        }
    except Exception as e:
        print(f"  Error: {e}")

    # FixedAssets
    print("\n4. FixedAssets")
    try:
        tables = beaapi.get_parameter_values(API_KEY, 'FixedAssets', 'TableName')
        if isinstance(tables, pd.DataFrame):
            catalog['FixedAssets'] = {
                'table_count': len(tables),
                'year_range': '1925-2024'
            }
            print(f"  Tables: {len(tables)}")
    except Exception as e:
        print(f"  Error: {e}")

    return catalog

def main():
    """Main analysis"""
    print("=" * 80)
    print("BEA DETAILED DATA INVENTORY")
    print("=" * 80)

    # Analyze data structures
    nipa_struct = analyze_nipa_structure()
    regional_struct = analyze_regional_structure()
    intl_struct = analyze_international_structure()

    # Create comprehensive catalog
    catalog = catalog_all_datasets()

    # Summary
    print("\n" + "=" * 80)
    print("INVENTORY SUMMARY")
    print("=" * 80)

    summary = {
        'total_datasets': 13,
        'estimated_total_size_gb': 1.0,
        'data_structures': {
            'nipa': nipa_struct,
            'regional': regional_struct,
            'international': intl_struct
        },
        'catalog': catalog
    }

    # Save to file
    os.makedirs('bea_metadata', exist_ok=True)
    with open('bea_metadata/detailed_inventory.json', 'w') as f:
        json.dump(summary, f, indent=2, default=str)

    print("\n✓ Inventory saved to: bea_metadata/detailed_inventory.json")

    return summary

if __name__ == "__main__":
    main()
