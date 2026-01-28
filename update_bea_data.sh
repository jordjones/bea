#!/bin/bash
#
# BEA Data Weekly Update Script
# Updates BEA economic data with latest releases
# Designed to run as a cron job
#

# Configuration
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
DATA_DIR="$SCRIPT_DIR/bea_data"
LOG_DIR="$SCRIPT_DIR/logs"
LOG_FILE="$LOG_DIR/update_$(date +%Y%m%d_%H%M%S).log"

# Create log directory
mkdir -p "$LOG_DIR"

# Logging function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "=========================================="
log "BEA Data Update Started"
log "=========================================="

# Check if virtual environment exists, create if not
if [ ! -d "$SCRIPT_DIR/venv" ]; then
    log "Creating virtual environment..."
    python3 -m venv "$SCRIPT_DIR/venv"
fi

# Activate virtual environment
source "$SCRIPT_DIR/venv/bin/activate"

# Install/update dependencies
log "Checking dependencies..."
pip install -q --upgrade beaapi pandas pyarrow python-dotenv

# Run update for NIPA (most frequently updated)
log "Updating NIPA dataset..."
python3 "$SCRIPT_DIR/download_bea_data.py" --tier 1 >> "$LOG_FILE" 2>&1

# Run additional datasets update
log "Updating additional datasets..."
python3 "$SCRIPT_DIR/download_additional_datasets.py" >> "$LOG_FILE" 2>&1

# Generate summary statistics
log "Generating update summary..."
python3 - << EOF >> "$LOG_FILE" 2>&1
import json
from pathlib import Path
from datetime import datetime

data_dir = Path('$DATA_DIR')
files = list(data_dir.rglob('*.parquet'))

summary = {
    'update_date': datetime.now().isoformat(),
    'total_files': len(files),
    'total_size_bytes': sum(f.stat().st_size for f in files),
    'datasets': {}
}

for f in files:
    parts = f.relative_to(data_dir).parts
    dataset = parts[0] if len(parts) > 0 else 'unknown'

    if dataset not in summary['datasets']:
        summary['datasets'][dataset] = {'files': 0, 'size_bytes': 0}

    summary['datasets'][dataset]['files'] += 1
    summary['datasets'][dataset]['size_bytes'] += f.stat().st_size

# Save summary
with open(data_dir / 'metadata' / 'last_update.json', 'w') as f:
    json.dump(summary, f, indent=2)

print(f"Total files: {summary['total_files']}")
print(f"Total size: {summary['total_size_bytes'] / 1024 / 1024:.1f} MB")
for dataset, stats in summary['datasets'].items():
    print(f"  {dataset}: {stats['files']} files, {stats['size_bytes'] / 1024:.0f} KB")
EOF

# Cleanup old logs (keep last 30 days)
log "Cleaning up old logs..."
find "$LOG_DIR" -name "update_*.log" -mtime +30 -delete

log "=========================================="
log "BEA Data Update Complete"
log "=========================================="
log "Log saved to: $LOG_FILE"

# Deactivate virtual environment
deactivate

# Email notification (optional - configure with your email)
# If you want email notifications, uncomment and configure:
# echo "BEA data update completed. See $LOG_FILE for details." | \
#   mail -s "BEA Data Update - $(date +%Y-%m-%d)" your-email@example.com

exit 0
