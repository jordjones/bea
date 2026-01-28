import beaapi
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

bea_api_key = os.getenv('BEA_API_KEY')

# Get parameter values
params = beaapi.get_parameter_values(bea_api_key, 'NIPA', 'TableName')

# Check structure
print(f"Total tables: {len(params)}")
print(f"First entry type: {type(params[0])}")
print(f"First entry: {params[0]}")

# Get downloaded
downloaded_path = Path('bea_data/national/nipa')
downloaded_files = list(downloaded_path.rglob('*.parquet'))
downloaded_tables = set()

for f in downloaded_files:
    table_id = f.stem.split('_')[0]
    downloaded_tables.add(table_id)

print(f"\nDownloaded: {len(downloaded_tables)}")

# Find missing
if isinstance(params[0], str):
    all_tables = set(params)
else:
    all_tables = set([p['Key'] if isinstance(p, dict) else p for p in params])

missing = all_tables - downloaded_tables
print(f"Missing: {len(missing)}")
print(f"\nFirst 10 missing: {sorted(list(missing))[:10]}")
