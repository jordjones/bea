#!/bin/bash
#
# BEA & FRED Data Update Script - Version 2
# Comprehensive update for all datasets
# Designed to run as automated job (weekly/monthly)
#

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
DATA_DIR="$SCRIPT_DIR/bea_data"
LOG_DIR="$SCRIPT_DIR/bea_data/logs"
LOG_FILE="$LOG_DIR/update_$(date +%Y%m%d_%H%M%S).log"

# Create log directory
mkdir -p "$LOG_DIR"

# Logging function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "=========================================="
log "BEA & FRED Data Update Started"
log "=========================================="
log "Script: $0"
log "Data Directory: $DATA_DIR"
log ""

# Check for .env file with API keys
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    log "ERROR: .env file not found!"
    log "Please create .env with BEA_API_KEY and FRED_API_KEY"
    exit 1
fi

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    log "ERROR: python3 not found!"
    exit 1
fi

# Check/install dependencies
log "Checking Python dependencies..."
python3 -m pip install --quiet --upgrade beaapi pandas pyarrow python-dotenv fredapi >> "$LOG_FILE" 2>&1

if [ $? -ne 0 ]; then
    log "ERROR: Failed to install dependencies"
    exit 1
fi

# Run update script
log ""
log "Running data update..."
log "────────────────────────────────────────"

cd "$SCRIPT_DIR"
python3 update_all_data.py 2>&1 | tee -a "$LOG_FILE"

UPDATE_EXIT_CODE=${PIPESTATUS[0]}

log "────────────────────────────────────────"
log ""

# Generate statistics
log "Collecting statistics..."
python3 - << 'EOF' >> "$LOG_FILE" 2>&1
import json
from pathlib import Path
from datetime import datetime

data_dir = Path('bea_data')
files = list(data_dir.rglob('*.parquet'))

print(f"\nDataset Statistics:")
print(f"  Total Files: {len(files)}")
print(f"  Total Size: {sum(f.stat().st_size for f in files) / 1024 / 1024:.1f} MB")

# By category
categories = {}
for f in files:
    parts = f.relative_to(data_dir).parts
    category = parts[0] if len(parts) > 0 else 'unknown'

    if category not in categories:
        categories[category] = {'files': 0, 'size': 0}

    categories[category]['files'] += 1
    categories[category]['size'] += f.stat().st_size

print(f"\nBy Category:")
for cat in sorted(categories.keys()):
    files_count = categories[cat]['files']
    size_mb = categories[cat]['size'] / 1024 / 1024
    print(f"  {cat:20s}: {files_count:4d} files, {size_mb:6.1f} MB")
EOF

# Cleanup old logs (keep last 60 days)
log ""
log "Cleaning up old logs..."
find "$LOG_DIR" -name "update_*.log" -mtime +60 -delete

# Final status
log ""
log "=========================================="
if [ $UPDATE_EXIT_CODE -eq 0 ]; then
    log "✓ Update Complete - SUCCESS"
else
    log "⚠️  Update Complete - WITH ERRORS"
fi
log "=========================================="
log "Log saved: $LOG_FILE"
log "Last update: $DATA_DIR/metadata/last_update.json"
log ""

# Optional: Email notification
# Uncomment and configure if you want email alerts
# if [ $UPDATE_EXIT_CODE -ne 0 ]; then
#     echo "BEA data update completed with errors. See $LOG_FILE" | \
#         mail -s "⚠️ BEA Data Update - Errors" your-email@example.com
# fi

exit $UPDATE_EXIT_CODE
