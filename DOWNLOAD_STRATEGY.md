# BEA Data Download Strategy

## Overview

Optimal sequence for downloading ~1.0 GB of BEA economic data, respecting API rate limits (100 requests/minute) and maximizing data utility.

## Download Priority Tiers

### Tier 1: Critical Economic Indicators (Priority 1)
**Est. Time: 10-15 minutes | Est. Size: ~150 MB**

Most frequently used and immediately valuable data.

1. **NIPA - GDP Tables** (Quarterly, Recent 10 years)
   - T10105: GDP in current dollars
   - T10106: GDP in chained dollars
   - T10101: GDP percent change
   - T20305: Personal income and outlays
   - Rationale: Core economic indicators, updated quarterly, highest demand

2. **NIPA - GDP Components** (Quarterly, Recent 10 years)
   - Personal consumption expenditures
   - Government spending
   - Investment
   - Net exports
   - Rationale: Understand GDP composition and drivers

3. **GDP by Industry** (Quarterly, Recent 5 years)
   - All industries summary
   - Major sector breakdowns
   - Rationale: Identify economic sector trends

### Tier 2: Regional & State Data (Priority 2)
**Est. Time: 20-30 minutes | Est. Size: ~200 MB**

State and local economic indicators.

4. **Regional Income - State Level** (Annual, Recent 20 years)
   - Personal income by state
   - Per capita income by state
   - Rationale: Regional analysis, state comparisons

5. **Regional Product - State GDP** (Annual, Recent 20 years)
   - Total GDP by state
   - GDP by major industries by state
   - Rationale: State-level economic output

6. **Regional Income - Metro Areas** (Annual, Recent 10 years)
   - Major metropolitan areas
   - Top 100 metros by population
   - Rationale: Urban economic analysis

### Tier 3: Historical National Data (Priority 3)
**Est. Time: 30-45 minutes | Est. Size: ~250 MB**

Extended historical data for trend analysis.

7. **NIPA - Full Historical** (Annual, 1929-2024)
   - All major GDP tables
   - Income tables
   - Expenditure tables
   - Rationale: Long-term trend analysis, research

8. **Fixed Assets** (Annual, Full history)
   - Equipment
   - Structures
   - Intellectual property
   - Rationale: Capital stock analysis, depreciation trends

9. **GDP by Industry - Full Historical** (Annual, 1947-2024)
   - All industries
   - Annual only (quarterly already in Tier 1)
   - Rationale: Long-term industry trends

### Tier 4: International Data (Priority 4)
**Est. Time: 20-30 minutes | Est. Size: ~200 MB**

Trade and international investment data.

10. **ITA - Major Trade Indicators** (Annual & Quarterly, Full history)
    - Balance on goods
    - Balance on services
    - Total exports
    - Total imports
    - Rationale: Trade analysis, current account

11. **ITA - Country Detail** (Annual, Recent 10 years)
    - Top 20 trading partners
    - Major regions
    - Rationale: Bilateral trade analysis

12. **IIP - Investment Position** (Annual & Quarterly, Full history)
    - US assets abroad
    - Foreign assets in US
    - Net position
    - Rationale: International investment tracking

### Tier 5: Specialized Datasets (Priority 5)
**Est. Time: 20-30 minutes | Est. Size: ~200 MB**

Specialized analysis datasets.

13. **Input-Output Tables** (Benchmark years: 2017, 2012, 2007)
    - Make tables
    - Use tables
    - Requirements tables
    - Rationale: Industry interdependency analysis

14. **Multinational Enterprises** (Annual, Full history)
    - Outward investment (US companies abroad)
    - Inward investment (Foreign companies in US)
    - By country and industry
    - Rationale: Corporate international activity

15. **Services Trade Detail** (Annual, Recent 10 years)
    - All service categories
    - Major countries
    - Rationale: Detailed services trade analysis

### Tier 6: Extended Historical & Complete Coverage (Optional)
**Est. Time: 30-60 minutes | Est. Size: ~200+ MB**

16. **Regional Income - All Counties** (Annual, Recent 10 years)
    - All 3,000+ counties
    - Rationale: Local economic analysis

17. **NIPA - All Tables, All Frequencies** (Complete)
    - All 251 tables
    - Monthly data where available
    - Rationale: Comprehensive coverage

18. **ITA - All Indicators, All Countries** (Complete)
    - All 879 indicators
    - All 131 countries
    - Rationale: Complete international dataset

## Detailed Download Sequence

### Phase 1: Core Indicators (Day 1, Morning)
**Duration: ~30 minutes**

```
Priority Order:
1. NIPA T10105 (GDP Current $) - Q, 2014-2024
2. NIPA T10106 (GDP Chained $) - Q, 2014-2024
3. NIPA T10101 (GDP % Change) - Q, 2014-2024
4. NIPA T20305 (Personal Income) - Q, 2014-2024
5. NIPA T10105 (GDP Current $) - A, 1929-2024
6. GDPbyIndustry (All) - Q, 2019-2024
```

**Why this order:**
- Most frequently accessed data first
- Quarterly before annual (more granular)
- Recent before historical
- GDP before components

### Phase 2: Regional Data (Day 1, Afternoon)
**Duration: ~45 minutes**

```
Priority Order:
7. RegionalIncome (State, Personal Income) - A, 2004-2024
8. RegionalProduct (State, GDP) - A, 2004-2024
9. RegionalIncome (Metro, Top 50) - A, 2014-2024
10. RegionalIncome (State, Per Capita) - A, 2004-2024
```

**Why this order:**
- States before metros/counties (aggregated = smaller)
- Recent 20 years covers most analysis needs
- Personal income before GDP (more stable, less revision)

### Phase 3: Historical Depth (Day 2, Morning)
**Duration: ~60 minutes**

```
Priority Order:
11. NIPA Major Tables - A, 1929-2024 (remainder)
12. FixedAssets - A, 1925-2024
13. GDPbyIndustry - A, 1947-2024
14. NIPA Monthly Data - M, 2019-2024 (if available)
```

**Why this order:**
- Annual historical for trend analysis
- Fixed assets (less frequently updated)
- Monthly data last (largest volume, least critical)

### Phase 4: International (Day 2, Afternoon)
**Duration: ~45 minutes**

```
Priority Order:
15. ITA Major Indicators - A & Q, 1960-2024
16. IIP Position - A & Q, 1976-2024
17. ITA Country Detail (Top 20) - A, 2014-2024
18. IntlServTrade - A, 2014-2024
```

**Why this order:**
- Summary indicators before country detail
- Annual & quarterly together (fewer requests)
- Top partners before all countries

### Phase 5: Specialized (Day 3)
**Duration: ~60 minutes**

```
Priority Order:
19. Input-Output 2017 (latest benchmark)
20. Input-Output 2012
21. MNE Outward - A, 1999-2024
22. MNE Inward - A, 1999-2024
```

**Why this order:**
- Latest I-O tables first (most relevant)
- MNE outward before inward (US perspective)

### Phase 6: Complete Coverage (Day 4, Optional)
**Duration: ~90 minutes**

```
Priority Order:
23. RegionalIncome All Counties - A, 2014-2024
24. NIPA All Remaining Tables
25. ITA All Indicators, All Countries
26. RegionalProduct Metro Detail
```

## Rate Limit Management

### API Constraints
- **Limit**: 100 requests/minute
- **Optimal**: 90 requests/minute (10% buffer)
- **Delay**: 0.67 seconds between requests

### Batch Strategy
```python
requests_per_minute = 90
delay_seconds = 60 / requests_per_minute  # 0.67 seconds

# For large datasets, batch by year
for year in years:
    make_request(year)
    time.sleep(delay_seconds)
```

### Error Handling
```python
max_retries = 3
retry_delay = 5  # seconds

for attempt in range(max_retries):
    try:
        data = api_call()
        break
    except RateLimitError:
        time.sleep(retry_delay * (attempt + 1))
    except ServerError:
        time.sleep(retry_delay)
```

## Data Validation

### After Each Download
1. **Record count check**: Verify expected number of records
2. **Date range check**: Confirm first and last dates
3. **Null value check**: Identify missing data
4. **Duplicate check**: Remove duplicate records

### Quality Checks
```python
def validate_download(df, expected_years):
    # Check years
    actual_years = df['Year'].unique()
    assert len(actual_years) >= len(expected_years) * 0.9

    # Check nulls
    null_pct = df['DataValue'].isnull().sum() / len(df)
    assert null_pct < 0.05  # Less than 5% nulls

    # Check duplicates
    assert df.duplicated().sum() == 0
```

## Download Resumption

### Checkpoint System
```json
{
  "last_completed_tier": 2,
  "last_completed_dataset": "RegionalProduct",
  "last_completed_table": "SAGDP2N",
  "last_completed_year": 2020,
  "timestamp": "2026-01-27T15:30:00",
  "next_action": "Continue with Tier 3"
}
```

### Resume Logic
```python
checkpoint = load_checkpoint()
start_tier = checkpoint['last_completed_tier'] + 1
start_dataset = checkpoint['last_completed_dataset']
start_year = checkpoint['last_completed_year'] + 1
```

## Parallel Download Strategy (Advanced)

### Concurrent Downloads
- **Not recommended** for respecting rate limits
- If using multiple API keys, can parallelize
- Better: Download different datasets in sequence

### Optimal Sequential
```python
# Better approach - optimize request grouping
def download_efficiently():
    # Group by dataset to minimize parameter lookups
    for dataset in datasets:
        params = cache_parameters(dataset)  # One-time lookup

        for table in tables:
            for year_chunk in chunk_years(start, end, chunk_size=5):
                download(dataset, table, year_chunk)
                time.sleep(0.67)
```

## Estimated Download Times

### By Tier
| Tier | Description | Requests | Time | Size |
|------|-------------|----------|------|------|
| 1 | Core GDP | ~150 | 15 min | 150 MB |
| 2 | Regional | ~200 | 25 min | 200 MB |
| 3 | Historical | ~250 | 30 min | 250 MB |
| 4 | International | ~200 | 25 min | 200 MB |
| 5 | Specialized | ~150 | 20 min | 200 MB |
| 6 | Complete | ~300 | 35 min | 200 MB |
| **Total** | **Full Download** | **~1,250** | **150 min** | **1.2 GB** |

### Breakdown by Dataset

**NIPA**: 40-50 minutes (largest dataset, most tables)
**Regional**: 30-40 minutes (many geographies)
**International**: 25-30 minutes (many countries)
**Industry**: 15-20 minutes (moderate size)
**Fixed Assets**: 15-20 minutes (many asset types)
**Input-Output**: 10-15 minutes (benchmark years only)
**MNE**: 10-15 minutes (annual only)

## Implementation Scripts

### Quick Start (Tier 1 Only)
```bash
python3 download_bea_data.py --tier 1
```

### Standard Download (Tiers 1-4)
```bash
python3 download_bea_data.py --tiers 1-4
```

### Complete Download
```bash
python3 download_bea_data.py --all
```

### Resume Download
```bash
python3 download_bea_data.py --resume
```

### Custom Selection
```bash
python3 download_bea_data.py --datasets NIPA,RegionalIncome --years 2020-2024
```

## Update Strategy

### Weekly Updates (Automated)
```bash
# Check for new quarterly data
python3 update_bea_data.py --frequency quarterly --recent
```

### Monthly Updates
```bash
# Update latest year for all datasets
python3 update_bea_data.py --year 2024
```

### Quarterly Updates (After BEA Releases)
```bash
# Full refresh of recent data
python3 update_bea_data.py --recent-years 5 --all-datasets
```

### Annual Comprehensive Update
```bash
# Complete refresh once per year
python3 download_bea_data.py --all --force-refresh
```

## Monitoring

### Download Progress
```
[=============================>        ] 75% (940/1250 requests)
Current: Tier 4 - ITA Country Detail
Est. Remaining: 15 minutes
Rate: 89 requests/minute
Errors: 0
```

### Log Files
```
logs/
├── download_2026-01-27.log
├── errors_2026-01-27.log
└── validation_2026-01-27.log
```

## Optimization Tips

1. **Cache parameter lists**: Fetch once, use multiple times
2. **Batch years**: Request 5-10 years per call when possible
3. **Compress on-the-fly**: Write to parquet directly
4. **Checkpoint frequently**: Save progress every 50 requests
5. **Validate incrementally**: Check data quality as you download

## Troubleshooting

### Slow Downloads
- Check network connection
- Verify API rate limiting not triggered
- Reduce concurrent operations

### Missing Data
- Check BEA release schedule
- Some historical data may not exist
- Monthly data often limited

### API Errors
- Regional datasets occasionally disabled
- Wait and retry
- Check BEA status page

## Next Steps

After download completion:
1. **Verify completeness**: Run validation script
2. **Create indices**: Generate table_index.json files
3. **Build derived datasets**: Create processed/ directory files
4. **Set up updates**: Configure automated update schedule
5. **Document**: Note any missing data or issues

---

**Created**: January 27, 2026
**Est. Full Download Time**: 2.5 hours
**Est. Total Size**: 1.2 GB
