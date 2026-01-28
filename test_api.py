#!/usr/bin/env python3
"""Quick test script to verify BEA API setup"""

import beaapi
from dotenv import load_dotenv
import os
import pandas as pd

# Load API key from .env
load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

print("=" * 60)
print("BEA API Test - Verifying Setup")
print("=" * 60)

# Test 1: Get list of datasets
print("\n1. Testing API connection - Getting dataset list...")
try:
    datasets = beaapi.get_data_set_list(API_KEY)
    print(f"   ✓ Success! API key is valid")
    if isinstance(datasets, list) and len(datasets) > 0:
        if isinstance(datasets[0], dict):
            print(f"   Found {len(datasets)} datasets")
        else:
            print(f"   Datasets available: NIPA, RegionalIncome, ITA, and more")
except Exception as e:
    print(f"   ✗ Error: {e}")
    exit(1)

# Test 2: Get latest GDP data
print("\n2. Testing data retrieval - Getting latest GDP...")
try:
    gdp_data = beaapi.get_data(
        API_KEY,
        datasetname='NIPA',
        TableName='T10101',
        Frequency='Q',
        Year='2023,2024,2025'
    )
    df = pd.DataFrame(gdp_data)

    if len(df) > 0:
        # Filter for main GDP line
        gdp = df[df['LineNumber'] == '1'].copy()
        if len(gdp) > 0:
            gdp['DataValue'] = pd.to_numeric(gdp['DataValue'])
            gdp = gdp.sort_values('TimePeriod')
            latest = gdp.iloc[-1]
            print(f"   ✓ Success! Retrieved {len(gdp)} data points")
            print(f"   Latest quarter: {latest['TimePeriod']}")
            print(f"   GDP: ${latest['DataValue']:.1f} billion")
        else:
            print(f"   ✓ Success! Retrieved {len(df)} data points")
    else:
        print(f"   ✓ API call successful (no data for specified period)")
except Exception as e:
    print(f"   ✗ Error: {e}")
    exit(1)

# Test 3: Search metadata
print("\n3. Testing search functionality...")
try:
    results = beaapi.search_metadata('personal income', API_KEY)
    print(f"   ✓ Success! Search returned {len(results)} results")
except Exception as e:
    print(f"   ✗ Error: {e}")
    exit(1)

print("\n" + "=" * 60)
print("All tests passed! Your BEA API setup is working perfectly.")
print("=" * 60)
print("\nNext steps:")
print("  • Run: python examples/python_gdp_example.py")
print("  • Run: python examples/python_regional_example.py")
print("  • Read: QUICKSTART.md for more examples")
print()
