#!/usr/bin/env python3
"""
Comprehensive BEA API Crawler
Systematically discovers all available data points across all datasets
"""

import beaapi
from dotenv import load_dotenv
import os
import json
import pandas as pd
from datetime import datetime

# Load API key
load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

def get_all_datasets():
    """Get list of all available datasets"""
    print("=" * 80)
    print("STEP 1: Retrieving All Datasets")
    print("=" * 80)

    datasets = beaapi.get_data_set_list(API_KEY)
    print(f"\nFound {len(datasets)} datasets\n")

    return datasets

def get_dataset_parameters(dataset_name):
    """Get all parameters for a specific dataset"""
    print(f"\n--- Parameters for {dataset_name} ---")

    try:
        params = beaapi.get_parameter_list(API_KEY, dataset_name)

        if isinstance(params, list):
            print(f"Found {len(params)} parameters:")
            for param in params:
                if isinstance(param, dict):
                    param_name = param.get('ParameterName', 'Unknown')
                    param_desc = param.get('ParameterDescription', 'No description')
                    required = param.get('ParameterIsRequiredFlag', '0')
                    print(f"  • {param_name}: {param_desc} [Required: {required == '1'}]")

        return params
    except Exception as e:
        print(f"  Error getting parameters: {e}")
        return None

def get_parameter_values(dataset_name, param_name):
    """Get valid values for a specific parameter"""
    try:
        values = beaapi.get_parameter_values(API_KEY, dataset_name, param_name)
        return values
    except Exception as e:
        print(f"    Error getting values for {param_name}: {e}")
        return None

def crawl_nipa_tables():
    """Detailed crawl of NIPA dataset tables"""
    print("\n" + "=" * 80)
    print("DETAILED CRAWL: NIPA Dataset")
    print("=" * 80)

    tables = get_parameter_values('NIPA', 'TableName')

    nipa_inventory = []

    if tables is not None:
        # Handle DataFrame or list
        if isinstance(tables, pd.DataFrame):
            print(f"\nFound {len(tables)} NIPA tables")
            for i, (_, row) in enumerate(tables.head(10).iterrows(), 1):
                table_name = row.get('Key', 'Unknown')
                table_desc = row.get('Desc', 'No description')
                print(f"{i}. {table_name}: {table_desc[:80]}...")

                nipa_inventory.append({
                    'TableName': table_name,
                    'Description': table_desc
                })
        elif isinstance(tables, list):
            print(f"\nFound {len(tables)} NIPA tables")
            for i, table in enumerate(tables[:10], 1):
                if isinstance(table, dict):
                    table_name = table.get('Key', 'Unknown')
                    table_desc = table.get('Desc', 'No description')
                    print(f"{i}. {table_name}: {table_desc[:80]}...")

                    nipa_inventory.append({
                        'TableName': table_name,
                        'Description': table_desc
                    })

    return nipa_inventory

def crawl_regional_data():
    """Detailed crawl of regional datasets"""
    print("\n" + "=" * 80)
    print("DETAILED CRAWL: Regional Data")
    print("=" * 80)

    # Regional Income
    print("\n--- Regional Income ---")
    tables = get_parameter_values('RegionalIncome', 'TableName')
    if tables is not None:
        table_count = len(tables) if isinstance(tables, (list, pd.DataFrame)) else 'Unknown'
        print(f"Tables available: {table_count}")

    # Get GeoFIPS options
    print("\nGeographic levels available:")
    geofips = get_parameter_values('RegionalIncome', 'GeoFIPS')
    if geofips is not None:
        geo_count = len(geofips) if isinstance(geofips, (list, pd.DataFrame)) else 'Unknown'
        print(f"GeoFIPS options: {geo_count}")

    return {'RegionalIncome': 'tables_available'}

def crawl_international_data():
    """Detailed crawl of international datasets"""
    print("\n" + "=" * 80)
    print("DETAILED CRAWL: International Data")
    print("=" * 80)

    international_data = {}

    # ITA - International Transactions
    print("\n--- ITA (International Transactions) ---")
    try:
        indicators = get_parameter_values('ITA', 'Indicator')
        areas = get_parameter_values('ITA', 'AreaOrCountry')

        if indicators is not None:
            ind_count = len(indicators) if isinstance(indicators, (list, pd.DataFrame)) else 'Unknown'
            print(f"Indicators: {ind_count}")
        if areas is not None:
            area_count = len(areas) if isinstance(areas, (list, pd.DataFrame)) else 'Unknown'
            print(f"Countries/Areas: {area_count}")

        international_data['ITA'] = 'available'
    except Exception as e:
        print(f"Error: {e}")

    return international_data

def estimate_data_volume():
    """Estimate total data volume available"""
    print("\n" + "=" * 80)
    print("DATA VOLUME ESTIMATION")
    print("=" * 80)

    estimates = {
        'NIPA': {
            'tables': '~300 tables',
            'frequencies': '3 (Annual, Quarterly, Monthly)',
            'years': '1929-2024 (~95 years)',
            'estimated_records': '~100,000+',
            'size_estimate': '50-100 MB'
        },
        'RegionalIncome': {
            'geographies': '~3,200 (states, counties, metros)',
            'years': '1969-2024 (~55 years)',
            'estimated_records': '~500,000+',
            'size_estimate': '100-200 MB'
        },
        'RegionalProduct': {
            'geographies': '~400 (states, metros)',
            'industries': '~70 sectors',
            'years': '1997-2024 (~27 years)',
            'estimated_records': '~200,000+',
            'size_estimate': '50-100 MB'
        },
        'GDPbyIndustry': {
            'industries': '~70 sectors',
            'frequencies': '2 (Annual, Quarterly)',
            'years': '1947-2024 (~77 years)',
            'estimated_records': '~50,000+',
            'size_estimate': '25-50 MB'
        },
        'ITA': {
            'indicators': '~100 indicators',
            'countries': '~200 countries/regions',
            'frequencies': '2 (Annual, Quarterly)',
            'years': '1960-2024 (~64 years)',
            'estimated_records': '~500,000+',
            'size_estimate': '100-200 MB'
        },
        'IIP': {
            'components': '~100 components',
            'years': '1976-2024 (~48 years)',
            'estimated_records': '~50,000+',
            'size_estimate': '25-50 MB'
        },
        'InputOutput': {
            'tables': '~15 major tables',
            'industries': '~70 sectors',
            'years': '1997-2024 (5-year intervals)',
            'estimated_records': '~100,000+',
            'size_estimate': '50-100 MB'
        },
        'FixedAssets': {
            'asset_types': '~100 categories',
            'years': '1925-2024 (~99 years)',
            'estimated_records': '~100,000+',
            'size_estimate': '50-100 MB'
        },
        'MNE': {
            'countries': '~100 countries',
            'industries': '~40 sectors',
            'years': '1999-2024 (~25 years)',
            'estimated_records': '~100,000+',
            'size_estimate': '50-100 MB'
        }
    }

    total_estimated_mb = 0
    for dataset, info in estimates.items():
        print(f"\n{dataset}:")
        for key, value in info.items():
            print(f"  {key}: {value}")

        # Extract size estimate
        if 'size_estimate' in info:
            size_str = info['size_estimate']
            # Take upper bound
            if '-' in size_str:
                upper = size_str.split('-')[1].strip()
                mb = int(upper.replace(' MB', ''))
                total_estimated_mb += mb

    print("\n" + "-" * 80)
    print(f"TOTAL ESTIMATED SIZE: {total_estimated_mb} MB (~{total_estimated_mb/1024:.1f} GB)")
    print("-" * 80)

    return estimates

def main():
    """Main crawl execution"""
    print("\n" + "=" * 80)
    print("BEA API COMPREHENSIVE CRAWLER")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # Create output directory
    os.makedirs('bea_metadata', exist_ok=True)

    # Step 1: Get all datasets
    datasets = get_all_datasets()

    # Step 2: Get parameters for each dataset
    all_metadata = {}

    for dataset in datasets[:13]:  # All 13 main datasets
        if isinstance(dataset, dict):
            dataset_name = dataset.get('DatasetName', 'Unknown')
            dataset_desc = dataset.get('DatasetDescription', 'No description')

            print(f"\n{'=' * 80}")
            print(f"Dataset: {dataset_name}")
            print(f"Description: {dataset_desc}")
            print('=' * 80)

            # Get parameters
            params = get_dataset_parameters(dataset_name)

            all_metadata[dataset_name] = {
                'description': dataset_desc,
                'parameters': params
            }

    # Step 3: Detailed crawls
    nipa_inventory = crawl_nipa_tables()
    regional_data = crawl_regional_data()
    international_data = crawl_international_data()

    # Step 4: Estimate data volume
    volume_estimates = estimate_data_volume()

    # Step 5: Save comprehensive report
    report = {
        'crawl_date': datetime.now().isoformat(),
        'datasets': all_metadata,
        'nipa_sample': nipa_inventory,
        'volume_estimates': volume_estimates
    }

    with open('bea_metadata/comprehensive_inventory.json', 'w') as f:
        json.dump(report, f, indent=2)

    print("\n" + "=" * 80)
    print("CRAWL COMPLETE")
    print("=" * 80)
    print(f"\nMetadata saved to: bea_metadata/comprehensive_inventory.json")
    print(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    return report

if __name__ == "__main__":
    report = main()
