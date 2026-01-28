#!/bin/bash
#
# Setup BEA Data Automation
# Installs cron job for weekly data updates
#

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
UPDATE_SCRIPT="$SCRIPT_DIR/update_bea_data.sh"

echo "=========================================="
echo "BEA Data Automation Setup"
echo "=========================================="
echo ""

# Check if update script exists
if [ ! -f "$UPDATE_SCRIPT" ]; then
    echo "ERROR: update_bea_data.sh not found!"
    exit 1
fi

# Make sure update script is executable
chmod +x "$UPDATE_SCRIPT"

echo "This will set up a weekly cron job to update BEA data."
echo "The job will run every Monday at 6:00 AM."
echo ""
echo "Update script location: $UPDATE_SCRIPT"
echo ""

# Create cron job entry
CRON_JOB="0 6 * * 1 $UPDATE_SCRIPT"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "$UPDATE_SCRIPT"; then
    echo "Cron job already exists!"
    echo ""
    echo "Current cron jobs:"
    crontab -l | grep "$UPDATE_SCRIPT"
    echo ""
    read -p "Do you want to reinstall? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled."
        exit 0
    fi

    # Remove existing cron job
    crontab -l | grep -v "$UPDATE_SCRIPT" | crontab -
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✓ Cron job installed successfully!"
echo ""
echo "Schedule: Every Monday at 6:00 AM"
echo "Command: $UPDATE_SCRIPT"
echo ""
echo "To view all cron jobs: crontab -l"
echo "To remove this job: crontab -e (then delete the line)"
echo ""
echo "You can also run the update manually:"
echo "  $UPDATE_SCRIPT"
echo ""
echo "Logs will be saved to: $SCRIPT_DIR/logs/"
echo ""

# Test run option
read -p "Do you want to run a test update now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "Running test update..."
    "$UPDATE_SCRIPT"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
