#!/usr/bin/env python3
"""
PHASE 3: Download International Services Trade Data
Key indicators for services trade analysis
"""

import beaapi
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import json
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('BEA_API_KEY')
base_path = Path('bea_data')

# Key service trade indicators
indicators = [
    ('AllServicesTrade', 'Total Services Trade'),
    ('TravelServices', 'Travel Services'),
    ('TransportServices', 'Transport Services'),
    ('InsuranceServices', 'Insurance Services'),
    ('FinancialServices', 'Financial Services'),
    ('Telecommunications', 'Telecommunications'),
    ('ComputerServices', 'Computer Services'),
    ('RoyaltiesLicenseFees', 'Royalties and License Fees'),
    ('OtherBusinessServices', 'Other Business Services'),
    ('GovernmentServices', 'Government Services'),
]

# Trade partners
partners = ['All', 'Canada', 'Mexico', 'China', 'Japan', 'Germany', 'UnitedKingdom']

# Trade types
trade_types = ['Exports', 'Imports']

print("=" * 80)
print("PHASE 3: INTERNATIONAL SERVICES TRADE")
print("=" * 80)
print()

downloaded = []
errors = []

print(f"Downloading {len(indicators)} indicators × {len(partners)} partners × {len(trade_types)} types")
print(f"Total combinations to try: {len(indicators) * len(partners) * len(trade_types)}")
print()

count = 0

for indicator, desc in indicators:
    for partner in partners:
        for trade_type in trade_types:
            count += 1

            try:
                print(f"[{count:3d}] {indicator} - {partner} - {trade_type}...", end='')

                # Try to download
                data = beaapi.get_data(
                    api_key,
                    datasetname='IntlServTrade',
                    Indicator=indicator,
                    AreaOrCountry=partner,
                    TradeDirection=trade_type,
                    Year='ALL',
                    Frequency='A'
                )

                if isinstance(data, pd.DataFrame) and len(data) > 0:
                    data.attrs = {}

                    # Save
                    output_path = base_path / 'international' / 'services_trade'
                    output_path.mkdir(parents=True, exist_ok=True)

                    filename = f'{indicator}_{partner}_{trade_type}_A.parquet'
                    data.to_parquet(output_path / filename, index=False, compression='snappy')

                    downloaded.append({
                        'indicator': indicator,
                        'description': desc,
                        'partner': partner,
                        'trade_type': trade_type,
                        'records': len(data),
                        'file': str(output_path / filename)
                    })

                    print(f" ✓ {len(data)} rec")
                else:
                    print(f" ✗ No data")

            except Exception as e:
                error_msg = str(e)[:50]
                if 'does not exist' not in error_msg and 'invalid' not in error_msg.lower():
                    errors.append({
                        'indicator': indicator,
                        'partner': partner,
                        'trade_type': trade_type,
                        'error': error_msg
                    })
                print(f" ✗ {error_msg}")

            time.sleep(0.6)  # Rate limiting

print()
print("=" * 80)
print(f"Downloaded: {len(downloaded)} files")
print(f"Errors: {len(errors)}")

if downloaded:
    total_records = sum(d['records'] for d in downloaded)
    print(f"Total records: {total_records:,}")

# Save report
report = {
    'phase': 'intl-services-trade',
    'date': datetime.now().isoformat(),
    'downloaded': downloaded,
    'errors': errors
}

report_path = base_path / 'metadata' / 'intl_services_trade_report.json'
with open(report_path, 'w') as f:
    json.dump(report, f, indent=2)

print(f"Report saved: {report_path}")
