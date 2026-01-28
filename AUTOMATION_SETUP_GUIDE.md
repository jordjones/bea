# BEA Data Automation Setup Guide

**Last Updated:** 2026-01-28

---

## 📋 Overview

This guide shows you how to set up automated weekly/monthly updates for your BEA economic data.

**What Gets Updated:**
- Quarterly NIPA tables (weekly)
- Monthly NIPA tables (weekly)
- Regional data via FRED (monthly)
- Services trade data (monthly)

**Smart Updates:**
- Only downloads data that's changed
- Skips files updated recently
- Logs everything
- Sends notifications (optional)

---

## 🚀 Quick Setup (5 minutes)

### Step 1: Make Scripts Executable

```bash
cd /Users/jordanjones/Documents/GitHub/bea
chmod +x update_bea_data_v2.sh
chmod +x setup_automation.sh
```

### Step 2: Test the Update Script

```bash
./update_bea_data_v2.sh
```

This will:
- Check your API keys (BEA and FRED)
- Install required Python packages
- Run a test update
- Generate a log file

**Expected output:**
```
==========================================
BEA & FRED Data Update Started
==========================================
...
Updated: X files
Skipped: Y files (up to date)
Errors: 0
✓ Update Complete - SUCCESS
==========================================
```

### Step 3: Set Up Automated Schedule

**Option A: Weekly Updates (Recommended)**
```bash
# Edit crontab
crontab -e

# Add this line (runs every Monday at 6 AM):
0 6 * * 1 /Users/jordanjones/Documents/GitHub/bea/update_bea_data_v2.sh
```

**Option B: Monthly Updates**
```bash
# Add this line (runs 1st of every month at 6 AM):
0 6 1 * * /Users/jordanjones/Documents/GitHub/bea/update_bea_data_v2.sh
```

**Option C: Twice Weekly**
```bash
# Add this line (runs Monday and Thursday at 6 AM):
0 6 * * 1,4 /Users/jordanjones/Documents/GitHub/bea/update_bea_data_v2.sh
```

### Step 4: Verify Cron Job

```bash
# List your cron jobs
crontab -l

# You should see your BEA update job listed
```

---

## 📊 Update Frequency Guide

### Recommended Schedules by Dataset:

| Dataset | BEA Updates | Recommended Check |
|---------|-------------|-------------------|
| Quarterly NIPA | ~30 days after quarter end | Weekly |
| Monthly NIPA | ~30 days after month end | Weekly |
| Regional (FRED) | Quarterly | Monthly |
| Services Trade | Annually | Monthly |
| Fixed Assets | Annually (September) | Monthly |
| Input-Output | Every 5 years | Quarterly |

**Our Recommendation:** **Weekly** (every Monday)
- Catches quarterly NIPA updates promptly
- Doesn't over-query (smart skipping)
- Good balance of freshness vs. load

---

## 🔧 Advanced Configuration

### Custom Update Schedule

Edit `update_all_data.py` to change which datasets update and how often:

```python
# In update_all_data.py, modify should_update() calls:

# Check weekly (current default for NIPA-Q)
if not self.should_update(file_path, max_age_days=7):

# Check monthly (current default for regional)
if not self.should_update(file_path, max_age_days=30):

# Check quarterly
if not self.should_update(file_path, max_age_days=90):
```

### Update Only Specific Datasets

Create a custom update script:

```python
#!/usr/bin/env python3
# update_nipa_only.py

from update_all_data import DataUpdater

updater = DataUpdater()
updater.update_nipa_quarterly()  # Only NIPA quarterly
updater.generate_report()
```

### Add Email Notifications

Uncomment the email section in `update_bea_data_v2.sh`:

```bash
# At the end of the script, uncomment and configure:
if [ $UPDATE_EXIT_CODE -ne 0 ]; then
    echo "BEA data update completed with errors. See $LOG_FILE" | \
        mail -s "⚠️ BEA Data Update - Errors" your-email@example.com
fi
```

**Note:** Requires `mail` command configured on your system.

---

## 📝 Logs & Monitoring

### Log Files

**Location:** `bea_data/logs/`

**Format:** `update_YYYYMMDD_HHMMSS.log`

**Example:**
```bash
# View latest log
ls -lt bea_data/logs/ | head -1

# View specific log
cat bea_data/logs/update_20260128_060000.log

# View last 50 lines of latest log
tail -50 bea_data/logs/update_*.log
```

### Update Report

**Location:** `bea_data/metadata/last_update.json`

**Contains:**
```json
{
  "update_date": "2026-01-28T06:00:00",
  "updated_count": 15,
  "skipped_count": 580,
  "error_count": 0,
  "summary_by_dataset": {
    "NIPA-Q": {"files": 12, "records": 150000},
    "NIPA-M": {"files": 2, "records": 5000},
    "FRED": {"files": 1, "records": 96}
  }
}
```

**View report:**
```bash
cat bea_data/metadata/last_update.json | python3 -m json.tool
```

---

## 🔍 Troubleshooting

### Issue: Cron Job Not Running

**Check cron service:**
```bash
# macOS
sudo launchctl list | grep cron

# Linux
sudo systemctl status cron
```

**Check cron logs:**
```bash
# macOS
log show --predicate 'process == "cron"' --last 1h

# Linux
grep CRON /var/log/syslog
```

### Issue: Updates Failing

**Check the log file:**
```bash
tail -100 bea_data/logs/update_*.log
```

**Common errors:**

1. **"API key not found"**
   - Solution: Check `.env` file has both keys
   ```bash
   cat .env
   # Should contain:
   # BEA_API_KEY=your_key
   # FRED_API_KEY=your_key
   ```

2. **"Rate limit exceeded"**
   - Solution: Script already handles this with delays
   - If persistent, increase sleep times in update_all_data.py

3. **"Module not found"**
   - Solution: Reinstall dependencies
   ```bash
   pip3 install --upgrade beaapi fredapi pandas pyarrow python-dotenv
   ```

### Issue: Updates Taking Too Long

**Solution:** Reduce the number of datasets updated

Edit `update_all_data.py` and comment out datasets you don't need frequent updates for:

```python
def main():
    updater = DataUpdater()

    updater.update_nipa_quarterly()   # Keep - most important
    updater.update_monthly_nipa()     # Keep - updates often
    # updater.update_regional_fred()  # Comment out - updates quarterly only
    # updater.update_services_trade() # Comment out - updates annually
```

---

## 📊 Monitoring Dashboard

### Check Update Status

```bash
# Quick status check
cat << 'EOF' | python3
import json
from pathlib import Path
from datetime import datetime

report_path = Path('bea_data/metadata/last_update.json')
if report_path.exists():
    with open(report_path) as f:
        report = json.load(f)

    update_date = datetime.fromisoformat(report['update_date'])
    days_old = (datetime.now() - update_date).days

    print(f"Last Update: {update_date.strftime('%Y-%m-%d %H:%M')}")
    print(f"Age: {days_old} days old")
    print(f"Updated: {report['updated_count']} files")
    print(f"Errors: {report['error_count']}")

    if days_old > 14:
        print("\n⚠️  WARNING: Data is >2 weeks old!")
    elif report['error_count'] > 0:
        print(f"\n⚠️  WARNING: {report['error_count']} errors in last update")
    else:
        print("\n✓ Data is current and healthy")
else:
    print("❌ No update report found")
EOF
```

### Dataset Freshness Check

```bash
# Check when each dataset was last updated
find bea_data -name "*.parquet" -type f -exec stat -f "%m %N" {} \; | \
  sort -rn | head -20 | \
  while read timestamp file; do
    date -r $timestamp "+%Y-%m-%d %H:%M" | tr '\n' ' '
    echo "$file"
  done
```

---

## 🎯 Best Practices

### 1. Regular Monitoring

**Weekly:** Check that updates are running
```bash
ls -lt bea_data/logs/ | head -5
```

**Monthly:** Review update report for errors
```bash
cat bea_data/metadata/last_update.json | grep error_count
```

### 2. Backup Strategy

**Before major updates:**
```bash
# Create backup
tar -czf bea_data_backup_$(date +%Y%m%d).tar.gz bea_data/

# Keep last 3 backups
ls -t bea_data_backup_*.tar.gz | tail -n +4 | xargs rm -f
```

### 3. Test Updates

**Before relying on automation:**
```bash
# Run manual update first to ensure it works
./update_bea_data_v2.sh

# Check the output and logs
# Verify data updated correctly
```

### 4. Update Frequency

**Don't over-update:**
- BEA releases quarterly data ~30 days after quarter end
- Monthly data ~30 days after month end
- Checking weekly is sufficient

**Under-updating is OK:**
- Economic data doesn't change that fast
- Even monthly updates are fine for most research

---

## 📋 Quick Reference

### Key Files

| File | Purpose |
|------|---------|
| `update_all_data.py` | Main Python update script |
| `update_bea_data_v2.sh` | Shell wrapper with logging |
| `bea_data/metadata/last_update.json` | Update report |
| `bea_data/logs/update_*.log` | Update logs |

### Key Commands

```bash
# Manual update
./update_bea_data_v2.sh

# Check cron jobs
crontab -l

# Edit cron jobs
crontab -e

# View latest log
ls -lt bea_data/logs/ | head -1

# Check update status
cat bea_data/metadata/last_update.json

# Test Python script directly
python3 update_all_data.py
```

### Cron Schedule Format

```
# ┌───────────── minute (0 - 59)
# │ ┌───────────── hour (0 - 23)
# │ │ ┌───────────── day of month (1 - 31)
# │ │ │ ┌───────────── month (1 - 12)
# │ │ │ │ ┌───────────── day of week (0 - 6) (0=Sunday)
# │ │ │ │ │
# │ │ │ │ │
# * * * * * command to execute
```

**Examples:**
```bash
# Every Monday at 6 AM
0 6 * * 1 /path/to/update_bea_data_v2.sh

# Every day at midnight
0 0 * * * /path/to/update_bea_data_v2.sh

# First of every month at 3 AM
0 3 1 * * /path/to/update_bea_data_v2.sh

# Every 6 hours
0 */6 * * * /path/to/update_bea_data_v2.sh
```

---

## 🎓 Next Steps

After setting up automation:

1. ✅ **Run first manual update** - Verify everything works
2. ✅ **Set up cron job** - Automate weekly updates
3. ✅ **Check logs after first auto-run** - Ensure cron is working
4. ✅ **Optional: Add email notifications** - Get alerts on errors
5. ✅ **Schedule monthly review** - Check data freshness

---

## 📞 Support

If you encounter issues:

1. Check the log files in `bea_data/logs/`
2. Verify API keys in `.env`
3. Test manual update: `./update_bea_data_v2.sh`
4. Review troubleshooting section above

---

**Status:** Ready to use!
**Recommendation:** Weekly updates (every Monday 6 AM)
**Maintenance:** Monthly log review

**Your data will stay current automatically!** 🎉
