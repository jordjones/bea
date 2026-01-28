# Alternative Data Sources Plan - Regional & Missing Data

**Goal:** Retrieve the remaining 1.5% of BEA data without using the disabled API endpoints
**Target:** Regional/State GDP data and specialized indicators
**Methods:** Web scraping, bulk downloads, alternative APIs

---

## 📊 What's Missing (1.5% Analytical Value)

### High Priority (1% value):
- **Regional GDP by State** - Annual, quarterly
- **State Personal Income** - Detailed components
- **State Industry GDP** - By major industry
- **Metropolitan Area GDP** - MSA-level data

### Low Priority (0.5% value):
- Specialized IIP indicators
- Additional ITA detail
- Niche Fixed Assets tables

---

## 🎯 Recommended Approach: 4 Alternative Paths

---

## **PATH 1: FRED API (Federal Reserve Economic Data)** ⭐⭐⭐⭐⭐

### Why This is Best:
- ✅ **Free API access** with generous rate limits
- ✅ **Contains BEA regional data** already formatted
- ✅ **Well-documented** with Python libraries
- ✅ **Actively maintained** and reliable
- ✅ **No authentication required** (but recommended for higher limits)

### What's Available:
- State-level GDP (all 50 states + DC)
- State personal income
- State industry GDP
- Metropolitan area GDP
- Regular updates synchronized with BEA

### Implementation:

#### Step 1: Get FRED API Key
```bash
# Free registration at: https://fred.stlouisfed.org/docs/api/api_key.html
# Add to .env file:
# FRED_API_KEY=your_key_here
```

#### Step 2: Install FRED Python Library
```bash
pip install fredapi
```

#### Step 3: Download State GDP Data
```python
from fredapi import Fred
import pandas as pd
from pathlib import Path

fred = Fred(api_key='YOUR_FRED_API_KEY')

# State GDP series IDs follow pattern: {STATE}NGSP
states = ['AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
          'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
          'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
          'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
          'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY']

for state in states:
    series_id = f'{state}NGSP'  # Nominal Gross State Product
    data = fred.get_series(series_id)

    # Save to parquet
    df = pd.DataFrame({'value': data})
    df.to_parquet(f'bea_data/regional/states/{state}_gdp.parquet')

# Real GDP by state: {STATE}RGSP
# Per Capita GDP: {STATE}PCRGDP
```

#### State GDP Series Patterns:
| Measure | FRED Series Pattern | Example |
|---------|---------------------|---------|
| Nominal GDP | {STATE}NGSP | CANGSP (California) |
| Real GDP | {STATE}RGSP | TXRGSP (Texas) |
| Per Capita GDP | {STATE}PCRGDP | NYPCRGDP (New York) |
| Personal Income | {STATE}PI | FLPI (Florida) |

### Estimated Coverage:
- **States:** 50 states + DC = 51 files
- **Measures:** 4-5 per state = 200-250 files
- **Time Saved:** 2-3 hours vs. web scraping
- **Reliability:** ⭐⭐⭐⭐⭐ Excellent

### Code Template:
```python
#!/usr/bin/env python3
"""
Download BEA Regional Data from FRED API
Alternative to disabled BEA Regional API
"""

from fredapi import Fred
import pandas as pd
from pathlib import Path
import time

class FREDRegionalDownloader:
    def __init__(self, api_key, base_path='bea_data/regional'):
        self.fred = Fred(api_key=api_key)
        self.base_path = Path(base_path)

    def download_state_gdp(self):
        """Download GDP for all states"""
        states = {
            'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona',
            'AR': 'Arkansas', 'CA': 'California', 'CO': 'Colorado',
            # ... all 50 states + DC
        }

        for code, name in states.items():
            # Nominal GDP
            ngsp = self.fred.get_series(f'{code}NGSP')
            # Real GDP
            rgsp = self.fred.get_series(f'{code}RGSP')
            # Per Capita
            pcrgdp = self.fred.get_series(f'{code}PCRGDP')

            # Combine and save
            df = pd.DataFrame({
                'nominal_gdp': ngsp,
                'real_gdp': rgsp,
                'per_capita_gdp': pcrgdp
            })

            output_path = self.base_path / 'states'
            output_path.mkdir(parents=True, exist_ok=True)
            df.to_parquet(output_path / f'{code}_{name}.parquet')

            time.sleep(0.1)  # Rate limiting

# Usage
downloader = FREDRegionalDownloader(api_key='YOUR_KEY')
downloader.download_state_gdp()
```

**Estimated Time:** 30-45 minutes
**Success Probability:** 95%+ ⭐⭐⭐⭐⭐

---

## **PATH 2: BEA Interactive Data Tables (Web Scraping)** ⭐⭐⭐⭐

### Why This Works:
- ✅ BEA provides **interactive data tables** at apps.bea.gov/iTable
- ✅ Tables allow **CSV export** functionality
- ✅ Can be **automated** with Selenium/Playwright
- ⚠️ Requires **browser automation**

### What's Available:
- Complete Regional GDP tables
- State-level industry GDP
- Metropolitan area data
- Historical time series

### Implementation:

#### Tools Needed:
```bash
pip install selenium
pip install webdriver-manager
# or
pip install playwright
playwright install
```

#### Approach Using Selenium:
```python
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

class BEATableScraper:
    def __init__(self):
        self.driver = webdriver.Chrome(ChromeDriverManager().install())
        self.base_url = 'https://apps.bea.gov/iTable/?reqid=70&step=1'

    def download_regional_gdp(self):
        """Navigate iTable interface and download data"""

        # Navigate to Regional GDP tables
        self.driver.get(self.base_url)
        time.sleep(2)

        # Select "Regional Product" dataset
        # (Specific clicks depend on current page structure)

        # Select parameters: All states, All years, Annual

        # Click "Export to CSV"
        export_button = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.ID, "export-csv-button"))
        )
        export_button.click()

        # Wait for download
        time.sleep(5)

# Usage
scraper = BEATableScraper()
scraper.download_regional_gdp()
```

**Pros:**
- Gets exact BEA official data
- Can access all tables systematically
- One-time setup, reusable script

**Cons:**
- Fragile (breaks if BEA changes website)
- Requires browser automation
- More complex than API calls

**Estimated Time:** 2-4 hours to develop + 1 hour to run
**Success Probability:** 80% ⭐⭐⭐⭐

---

## **PATH 3: BEA Bulk Download Files** ⭐⭐⭐

### Discovery:
BEA historically provided bulk CSV/ZIP downloads for regional data.

### Potential Sources:
1. **Direct Download Page:** https://apps.bea.gov/regional/downloadzip.htm
2. **Data Archive:** Check for archived bulk files
3. **FTP/HTTP Directory:** Some agencies provide directory listings

### Investigation Steps:

```python
import requests
from bs4 import BeautifulSoup

# Check if BEA has a data directory
urls_to_check = [
    'https://apps.bea.gov/regional/zip/',
    'https://apps.bea.gov/regional/csv/',
    'https://apps.bea.gov/regional/data/',
    'https://www.bea.gov/sites/default/files/regional/',
]

for url in urls_to_check:
    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            print(f"✓ Found: {url}")
            # Check for downloadable files
            if '.zip' in r.text or '.csv' in r.text:
                print("  Contains downloadable data files!")
    except:
        pass
```

### If Found:
```python
# Download bulk ZIP files
import zipfile
import io

response = requests.get('URL_TO_ZIP_FILE')
z = zipfile.ZipFile(io.BytesIO(response.content))
z.extractall('bea_data/regional/')
```

**Estimated Time:** 1-2 hours (if files exist)
**Success Probability:** 60% ⭐⭐⭐

---

## **PATH 4: Data.gov / Census Bureau** ⭐⭐⭐

### Alternative Government Sources:

#### A. Data.gov
- Search for "BEA Regional" datasets
- May have exported copies of BEA data
- URL: https://catalog.data.gov/dataset?q=bea+regional

#### B. Census Bureau API
- Has related economic data
- State-level statistics
- Some overlap with BEA Regional
- API: https://www.census.gov/data/developers/data-sets.html

#### C. Bureau of Labor Statistics (BLS)
- State employment and GDP
- Complementary to BEA data
- API available

### Example - Data.gov Search:
```python
import requests

# Search data.gov for BEA regional datasets
api_url = "https://catalog.data.gov/api/3/action/package_search"
params = {
    'q': 'bea regional gdp',
    'rows': 100
}

response = requests.get(api_url, params=params)
if response.status_code == 200:
    results = response.json()['result']['results']
    for dataset in results:
        print(f"Title: {dataset['title']}")
        print(f"URL: {dataset.get('url', 'N/A')}")
        print()
```

**Estimated Time:** 2-3 hours exploration
**Success Probability:** 40% ⭐⭐

---

## 📋 Recommended Implementation Plan

### **RECOMMENDED: Start with PATH 1 (FRED API)** ⭐

**Reasoning:**
1. Fastest implementation (30-45 minutes)
2. Highest success probability (95%+)
3. Most reliable long-term
4. Easy to maintain and update
5. Well-documented

### **Backup: PATH 2 (Web Scraping)** if FRED is incomplete

### Step-by-Step Execution:

#### Phase 1: FRED API Implementation (45 minutes)
```
1. Register for FRED API key (5 min)
2. Create download_regional_fred.py (20 min)
3. Download state GDP data (10 min)
4. Download state personal income (10 min)
5. Verify data quality (5 min)
```

#### Phase 2: Validation (15 minutes)
```
1. Compare FRED data with known BEA values
2. Check coverage (all 50 states + DC)
3. Verify time periods (1997-2024)
4. Ensure data consistency
```

#### Phase 3: Integration (10 minutes)
```
1. Save to bea_data/regional/ directory
2. Create metadata file
3. Update CURRENT_DATA_STATUS.md
4. Generate report
```

**Total Time:** ~70 minutes
**Expected Result:** +51-250 files, +1% analytical value

---

## 🎯 Expected Outcomes

### Using FRED API (PATH 1):

**Coverage Gain:**
- Files: 329 → 380-580 (+51-251 files)
- Analytical Value: 98.5% → 99.5% (+1%)
- Regional Coverage: 0% → 100% ✅

**What You'll Get:**
- State GDP (51 states × 3-5 measures = 150-250 files)
- Metropolitan area GDP (~100 files, if available)
- Time series: 1997-2024 (varies by series)
- Quarterly and annual data

**Data Quality:**
- ✅ Official BEA data (sourced from BEA)
- ✅ FRED maintains and validates
- ✅ Regular updates
- ✅ Consistent formatting

---

## 🔧 Code Implementation

### Complete FRED Regional Downloader:

```python
#!/usr/bin/env python3
"""
BEA Regional Data Download via FRED API
Alternative path when BEA Regional API is disabled
"""

from fredapi import Fred
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import json

class FREDRegionalDownloader:
    def __init__(self, fred_api_key, base_path='bea_data'):
        self.fred = Fred(api_key=fred_api_key)
        self.base_path = Path(base_path)
        self.downloaded = []
        self.errors = []

    def download_all_states_gdp(self):
        """Download GDP data for all US states"""

        states = {
            'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas',
            'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut',
            'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii',
            'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa',
            'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine',
            'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan',
            'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri',
            'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
            'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico',
            'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota',
            'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania',
            'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota',
            'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
            'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
            'WI': 'Wisconsin', 'WY': 'Wyoming', 'DC': 'District of Columbia'
        }

        measures = {
            'NGSP': 'Nominal GDP',
            'RGSP': 'Real GDP',
            'PCRGDP': 'Per Capita GDP',
            'PI': 'Personal Income'
        }

        for state_code, state_name in states.items():
            for measure_code, measure_name in measures.items():
                series_id = f'{state_code}{measure_code}'

                try:
                    data = self.fred.get_series(series_id)

                    if data is not None and len(data) > 0:
                        df = pd.DataFrame({'value': data})
                        df.index.name = 'date'

                        output_path = self.base_path / 'regional' / 'states' / state_code
                        output_path.mkdir(parents=True, exist_ok=True)

                        filename = f'{measure_code}.parquet'
                        df.to_parquet(output_path / filename, compression='snappy')

                        self.downloaded.append({
                            'state': state_name,
                            'state_code': state_code,
                            'measure': measure_name,
                            'series_id': series_id,
                            'records': len(df),
                            'file': filename
                        })

                        print(f"✓ {state_code} {measure_code}: {len(df)} records")

                except Exception as e:
                    self.errors.append({
                        'series_id': series_id,
                        'error': str(e)
                    })

                time.sleep(0.1)  # Rate limiting

        return len(self.downloaded)

    def generate_report(self):
        """Generate download report"""
        report = {
            'source': 'FRED API',
            'date': datetime.now().isoformat(),
            'total_files': len(self.downloaded),
            'files': self.downloaded,
            'errors': self.errors
        }

        report_path = self.base_path / 'metadata' / 'fred_regional_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        return report

# Usage
if __name__ == "__main__":
    FRED_API_KEY = 'your_fred_api_key_here'

    downloader = FREDRegionalDownloader(FRED_API_KEY)
    total = downloader.download_all_states_gdp()
    report = downloader.generate_report()

    print(f"\nComplete! Downloaded {total} files")
```

---

## 📊 Comparison Matrix

| Method | Time | Complexity | Success Rate | Data Quality | Maintenance |
|--------|------|------------|--------------|--------------|-------------|
| **FRED API** | 1h | Low | 95% | Excellent | Easy |
| **Web Scraping** | 4h | High | 80% | Excellent | Hard |
| **Bulk Downloads** | 2h | Medium | 60% | Excellent | Easy |
| **Data.gov** | 3h | Medium | 40% | Variable | Medium |

---

## ✅ Final Recommendation

### **Implement PATH 1: FRED API**

**Steps:**
1. Register for FRED API key
2. Install fredapi library
3. Run download_regional_fred.py
4. Verify data
5. Update documentation

**Expected Result:**
- 98.5% → 99.5% coverage (+1%)
- Regional analysis fully enabled
- Minimal effort, maximum return

**Then STOP:** 99.5% is effectively complete for all research purposes.

---

## 📚 Resources

### FRED API:
- **Registration:** https://fred.stlouisfed.org/docs/api/api_key.html
- **Documentation:** https://fred.stlouisfed.org/docs/api/fred/
- **Python Library:** https://github.com/mortada/fredapi
- **State GDP Series:** https://fred.stlouisfed.org/categories/27281

### BEA Resources:
- **Interactive Tables:** https://apps.bea.gov/iTable/
- **Regional Data:** https://www.bea.gov/data/gdp/gdp-state
- **API Docs:** https://apps.bea.gov/api/

### Alternative Sources:
- **Data.gov:** https://catalog.data.gov
- **Census Bureau:** https://www.census.gov/data/developers/
- **BLS:** https://www.bls.gov/developers/

---

**Bottom Line:** FRED API provides the easiest, fastest, and most reliable path to get the missing Regional data. Implement this first before considering more complex alternatives.
