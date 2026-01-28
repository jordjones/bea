# BEA Economic Data System - Quick Reference Card

## 📊 Quick Start (Choose One)

```bash
# 1. View Current Economic Indicators (1 second)
cd analysis && python3 quick_dashboard.py

# 2. Generate Full Economic Analysis (30 seconds)
cd analysis && python3 economic_models.py

# 3. Create GDP Forecasts (20 seconds)
cd analysis && python3 forecasting.py

# 4. Update Data Manually
./update_bea_data.sh

# 5. Install Weekly Automation
./setup_automation.sh
```

## 🎯 Common Tasks

### Access GDP Data
```python
import pandas as pd

# Annual GDP (1929-2024)
gdp = pd.read_parquet('bea_data/national/nipa/annual/T10105_all_years_A.parquet')
gdp_total = gdp[gdp['LineNumber'] == 1]  # Line 1 = GDP total

# Quarterly GDP (recent)
gdp_q = pd.read_parquet('bea_data/national/nipa/quarterly/T10105_all_years_Q.parquet')

# Latest value
print(f"Latest GDP: ${gdp_total.iloc[-1]['DataValue']/1_000_000:.2f}T")
```

### Get Growth Rates
```python
# Growth rates table
growth = pd.read_parquet('bea_data/national/nipa/quarterly/T10101_all_years_Q.parquet')
growth_rate = growth[growth['LineNumber'] == 1]
print(f"Latest growth: {growth_rate.iloc[-1]['DataValue']:.2f}%")
```

### Access Personal Consumption
```python
# Personal income and outlays
pce = pd.read_parquet('bea_data/national/nipa/quarterly/T20305_all_years_Q.parquet')
```

## 📂 Key File Locations

```
Analysis Tools:          analysis/
  - quick_dashboard.py   (Fast indicators)
  - economic_models.py   (Full analysis)
  - forecasting.py       (GDP forecasts)

Visualizations:          analysis/visualizations/
  - gdp_historical.png
  - gdp_components.png
  - growth_rates.png
  - savings_rate.png
  - gdp_forecast_trend.png
  - forecast_comparison.png

Reports:                 analysis/reports/
  - economic_report.txt

Data Files:              bea_data/national/nipa/
  - annual/              (85 tables)
  - quarterly/           (72 tables)

Automation:
  - update_bea_data.sh   (Weekly updater)
  - setup_automation.sh  (Install cron job)

Logs:                    logs/
```

## 📋 Important NIPA Tables

| Table | Description | Path |
|-------|-------------|------|
| T10105 | GDP (current $) | `nipa/annual/T10105_all_years_A.parquet` |
| T10101 | GDP growth rates | `nipa/quarterly/T10101_all_years_Q.parquet` |
| T20305 | Personal income/outlays | `nipa/quarterly/T20305_all_years_Q.parquet` |
| T10106 | GDP (chained $) | `nipa/annual/T10106_all_years_A.parquet` |
| T20100 | Personal income by source | `nipa/quarterly/T20100_all_years_Q.parquet` |

## 🔢 Key Economic Indicators (Latest)

```
GDP (2025Q3):           $31.10 trillion
Growth Rate:            4.40%
3-Year Average:         2.79%
Personal Consumption:   67.9% of GDP
Savings Rate:           14.22%
```

## 🚀 Automation Schedule

```
Weekly Updates:  Every Monday 6:00 AM
Logs:            logs/update_YYYYMMDD_HHMMSS.log
Manual Update:   ./update_bea_data.sh
```

## 🛠️ Troubleshooting

### Data not loading?
```bash
# Check file exists
ls bea_data/national/nipa/annual/T10105_all_years_A.parquet

# Check path in script
# Use: 'annual' not 'a', 'quarterly' not 'q'
```

### Need to redownload?
```bash
python3 download_bea_data.py --tier 1
```

### Automation not working?
```bash
# Check cron
crontab -l | grep update_bea_data

# Test manually
./update_bea_data.sh

# Reinstall
./setup_automation.sh
```

## 📊 Analysis Outputs

**Dashboard** → `dashboard_summary.json`
**Models** → 4 PNG visualizations + `economic_report.txt`
**Forecasts** → 2 PNG visualizations + console report

## 🆘 Getting Help

```bash
# View documentation
cat README.md
cat COMPLETE_SYSTEM_SUMMARY.md

# Check API reference
cat API_REFERENCE.md

# View dataset info
cat DATASETS.md
```

## ⚡ One-Liners

```bash
# Current GDP
python3 -c "import pandas as pd; df=pd.read_parquet('bea_data/national/nipa/quarterly/T10105_all_years_Q.parquet'); print(f'GDP: \${df[df.LineNumber==1].iloc[-1].DataValue/1e6:.2f}T')"

# Latest growth rate
python3 -c "import pandas as pd; df=pd.read_parquet('bea_data/national/nipa/quarterly/T10101_all_years_Q.parquet'); print(f'Growth: {df[df.LineNumber==1].iloc[-1].DataValue:.2f}%')"

# File count
find bea_data -name "*.parquet" | wc -l

# Total size
du -sh bea_data
```

## 📈 Quick Analysis Example

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load GDP
gdp = pd.read_parquet('bea_data/national/nipa/annual/T10105_all_years_A.parquet')
gdp_total = gdp[gdp['LineNumber'] == 1]

# Convert to trillions
gdp_total['GDP_T'] = gdp_total['DataValue'] / 1_000_000

# Plot
plt.figure(figsize=(12, 6))
plt.plot(gdp_total['TimePeriod'], gdp_total['GDP_T'])
plt.title('U.S. GDP (1929-2024)')
plt.xlabel('Year')
plt.ylabel('Trillions $')
plt.grid(True, alpha=0.3)
plt.savefig('my_gdp_chart.png', dpi=300)
print("Chart saved!")
```

---

**Location**: `/Users/jordanjones/Documents/GitHub/bea`
**Status**: ✅ Fully Operational
**Last Updated**: January 27, 2026
