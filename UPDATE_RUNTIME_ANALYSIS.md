# Update Script Runtime Analysis

**Script:** `update_all_data.py` / `update_bea_data_v2.sh`

---

## ⏱️ Quick Answer

**Typical Weekly Run:** 30-90 seconds
**First Run (All Updates):** 2-3 minutes
**No Updates Needed:** 5-10 seconds

---

## 📊 Detailed Breakdown

### By Dataset (When Updates Are Needed):

| Dataset | Files Updated | API Calls | Delays | Estimated Time |
|---------|---------------|-----------|--------|----------------|
| **Quarterly NIPA** | ~15 tables | 15 | 10.5s | 30-45 seconds |
| **Monthly NIPA** | ~4 tables | 8 (2 years each) | 4s | 15-20 seconds |
| **Regional (FRED)** | ~15 series | 15 | 15s | 20-25 seconds |
| **Services Trade** | ~12 series | 12 | 7.2s | 15-20 seconds |
| **Reporting** | - | 0 | 0 | 2-3 seconds |
| **TOTAL** | ~46 files | 50 | 36.7s | **~90-120 seconds** |

### Rate Limiting Details:

**BEA API:**
- NIPA Quarterly: 0.7s between requests
- Services Trade: 0.6s between requests
- Monthly NIPA: 0.5s between requests

**FRED API:**
- Regional data: 1.0s between requests

**Total Delays:** ~37 seconds
**API Call Time:** ~40-60 seconds
**Processing Time:** ~10-15 seconds

---

## 🎯 Typical Scenarios

### Scenario 1: Normal Weekly Run

**What Happens:**
- Checks 630 files for freshness
- Only updates files >7 days old
- Typically 5-15 files need updates

**Runtime:** **30-60 seconds**

**Breakdown:**
- File checks: 5-10 seconds
- NIPA quarterly updates: 10-20 seconds (2-3 tables)
- Monthly NIPA: 5-10 seconds (1-2 tables)
- Regional: 0 seconds (skipped - monthly check)
- Services: 0 seconds (skipped - monthly check)
- Report generation: 2-3 seconds

**Example Output:**
```
Updated: 8 files
Skipped: 622 files (up to date)
Errors: 0
Time: 0.8 minutes
```

### Scenario 2: First of Month Run

**What Happens:**
- Quarterly NIPA updates
- Monthly NIPA updates
- Regional data updates (monthly check)
- Services trade updates (monthly check)

**Runtime:** **90-120 seconds (1.5-2 minutes)**

**Breakdown:**
- NIPA quarterly: 30-45 seconds
- NIPA monthly: 15-20 seconds
- Regional (FRED): 20-25 seconds
- Services trade: 15-20 seconds
- Report: 2-3 seconds

**Example Output:**
```
Updated: 46 files
Skipped: 584 files (up to date)
Errors: 0
Time: 1.8 minutes
```

### Scenario 3: Nothing to Update

**What Happens:**
- Checks all files
- All are current (< 7 days old)
- Skips all downloads

**Runtime:** **5-10 seconds**

**Breakdown:**
- File timestamp checks: 5-8 seconds
- Report generation: 2 seconds

**Example Output:**
```
Updated: 0 files
Skipped: 630 files (up to date)
Errors: 0
Time: 0.1 minutes
```

### Scenario 4: After Quarter End (Heavy Update)

**What Happens:**
- Major NIPA quarterly release
- Most quarterly tables update
- 50-100 files need updates

**Runtime:** **3-5 minutes**

**Note:** This only happens 4 times per year (~30 days after each quarter end)

---

## 📅 Expected Runtimes by Schedule

### Weekly Schedule (Recommended)

**Week 1:** 30-60 seconds
- Mid-quarter, minimal updates
- Mostly file checks

**Week 2:** 30-60 seconds
- Still mid-quarter
- Maybe 1-2 monthly tables

**Week 3:** 30-60 seconds
- End of quarter approaching
- Still minimal

**Week 4:** 30-60 seconds
- End of month
- Monthly updates trigger

**Week 5 (Post-Quarter):** 3-5 minutes
- Major quarterly release
- 50-100 files update

**Average:** ~1 minute per week

### Monthly Schedule

**Normal Month:** 90-120 seconds
- All checks run
- Regional + services update

**Quarter-End Month:** 3-5 minutes
- Major NIPA release
- All datasets update

**Average:** ~2 minutes per month

---

## ⚡ Performance Factors

### What Makes It Faster:

✅ **Smart Skipping**
- Checks file modification dates
- Only downloads if >7/30 days old
- Saves ~90% of API calls

✅ **Selective Updates**
- Only updates high-frequency data
- Skips annually-updated datasets
- Focused on what changes

✅ **Parquet Format**
- Fast file writes
- Efficient compression
- Quick timestamp checks

### What Makes It Slower:

⚠️ **Rate Limiting**
- BEA: Max 100 req/min (we use 90)
- FRED: Max 120 req/min (we use 60)
- Required delays: ~37 seconds minimum

⚠️ **API Response Time**
- Network latency: 200-500ms per call
- API processing: 500-1000ms per call
- Total: 1-2 seconds per API call

⚠️ **Large Tables**
- Some NIPA tables: 50,000+ records
- Download time: 1-3 seconds
- Processing time: 0.5-1 second

---

## 🔧 Optimization Options

### Option 1: Faster Updates (Trade-offs)

Reduce delays in `update_all_data.py`:

```python
# Current (safe)
time.sleep(0.7)  # NIPA

# Faster (risky - may hit rate limits)
time.sleep(0.5)

# Estimated savings: 10-15 seconds
# Risk: Rate limit errors
```

**Not Recommended** - Current delays are optimal.

### Option 2: Fewer Datasets

Update only critical datasets:

```python
# In main(), comment out less critical updates:
updater.update_nipa_quarterly()   # Keep
updater.update_monthly_nipa()     # Keep
# updater.update_regional_fred()  # Skip - updates quarterly anyway
# updater.update_services_trade() # Skip - updates annually

# Estimated savings: 30-40 seconds
# Trade-off: Less frequent updates for some data
```

**Recommended for:** Users who only need NIPA data

### Option 3: Selective Table Updates

Update only specific tables:

```python
# In update_nipa_quarterly(), reduce key_tables list:
key_tables = [
    'T10101', 'T10105',  # Just GDP overview
    # Remove others
]

# Estimated savings: 20-30 seconds
# Trade-off: Other tables update less frequently
```

**Recommended for:** Advanced users with specific needs

---

## 📊 Runtime by Day of Week

### Typical Weekly Pattern:

**Monday (6 AM - Cron Job):**
- Runtime: 30-60 seconds
- Updates: 5-10 files
- Purpose: Catch any Friday releases

**Tuesday-Thursday:**
- (No automatic runs)

**Friday:**
- (No automatic runs)
- Note: BEA often releases data on Fridays

**Weekend:**
- (No automatic runs)

### Monthly Pattern:

**Week 1:** 30-60s (minimal)
**Week 2:** 30-60s (minimal)
**Week 3:** 30-60s (minimal)
**Week 4:** 60-90s (monthly updates)
**Post-Quarter Week:** 3-5 min (major release)

---

## 🎯 Recommendations

### For Most Users:

**Schedule:** Weekly (Monday 6 AM)
**Expected Runtime:** 30-60 seconds average
**Peak Runtime:** 3-5 minutes (quarterly)

### For Light Users (NIPA only):

**Schedule:** Weekly
**Expected Runtime:** 20-30 seconds
**Modification:** Comment out regional/services updates

### For Heavy Users (All data):

**Schedule:** Twice weekly (Monday + Thursday)
**Expected Runtime:** 30-60 seconds each
**Benefit:** Catch mid-week releases faster

---

## 📈 Runtime History Tracking

Want to track actual runtimes? Add this to your log analysis:

```bash
# Extract runtimes from logs
grep "Time:" bea_data/logs/update_*.log | \
  awk '{print $NF}' | \
  sed 's/minutes//' | \
  awk '{sum+=$1; count++} END {print "Average: " sum/count " minutes"}'

# Example output:
# Average: 0.8 minutes
```

---

## ⏱️ Summary Table

| Scenario | Frequency | Files Updated | Runtime |
|----------|-----------|---------------|---------|
| **Normal Weekly** | Weekly | 5-15 | 30-60s ⭐ |
| **Normal Monthly** | Monthly | 30-50 | 90-120s |
| **Post-Quarter** | 4x/year | 50-100 | 3-5 min |
| **Nothing Changed** | Rare | 0 | 5-10s |
| **First Ever Run** | Once | 630 | 15-20 min |

**Most Common:** Normal weekly run = **30-60 seconds**

---

## 💡 Key Takeaways

1. **Average runtime: ~1 minute** for weekly updates
2. **Peak runtime: ~5 minutes** after quarterly releases (4x/year)
3. **Minimal runtime: ~10 seconds** when nothing needs updating
4. **Smart skipping** keeps it fast (only updates what changed)
5. **Rate limiting** is the main time factor (can't be eliminated)

**Bottom Line:** The update script is **fast enough to run weekly** without impacting your system. Most runs complete in under a minute.

---

**Recommendation:** Set up weekly automation and forget about it. The script handles everything efficiently! ✅
