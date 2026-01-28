# Quick Start Guide

Get up and running with the BEA API in 5 minutes.

## Step 1: Get Your API Key (2 minutes)

1. Visit https://apps.bea.gov/api/signup/
2. Enter your name and email address
3. Check your email for your 36-digit API key
4. Save it somewhere safe

## Step 2: Choose Your Language

### Python Quick Start

Install the library:
```bash
pip install beaapi
```

Create a file `test_bea.py`:
```python
import beaapi
import os

# Store your API key
API_KEY = 'YOUR-36-DIGIT-KEY-HERE'

# Get list of available datasets
datasets = beaapi.get_data_set_list(API_KEY)
print("Available datasets:", datasets)

# Get GDP data
gdp_data = beaapi.get_data(
    API_KEY,
    datasetname='NIPA',
    TableName='T10101',
    Frequency='Q',
    Year='2024'
)

print("\nGDP Data:")
print(gdp_data)
```

Run it:
```bash
python test_bea.py
```

### R Quick Start

Install the library:
```r
install.packages('bea.R')
```

Create a file `test_bea.R`:
```r
library(bea.R)

# Store your API key
beaKey <- 'YOUR-36-DIGIT-KEY-HERE'

# Search for GDP data
search_results <- beaSearch('gross domestic product', beaKey)
print(search_results)

# Get GDP data
beaSpecs <- list(
  'UserID' = beaKey,
  'Method' = 'GetData',
  'datasetname' = 'NIPA',
  'TableName' = 'T10101',
  'Frequency' = 'Q',
  'Year' = '2024',
  'ResultFormat' = 'json'
)

gdp_data <- beaGet(beaSpecs)
print(gdp_data)
```

Run it:
```r
source('test_bea.R')
```

## Step 3: Secure Your API Key

### Python with .env file

Install python-dotenv:
```bash
pip install python-dotenv
```

Create a `.env` file:
```
BEA_API_KEY=your-36-digit-key-here
```

Update your code:
```python
import beaapi
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Get API key from environment
API_KEY = os.getenv('BEA_API_KEY')

# Use as before
datasets = beaapi.get_data_set_list(API_KEY)
```

### R with .Renviron

Create a `.Renviron` file in your project directory:
```
BEA_API_KEY=your-36-digit-key-here
```

Update your code:
```r
library(bea.R)

# Get API key from environment
beaKey <- Sys.getenv('BEA_API_KEY')

# Use as before
search_results <- beaSearch('GDP', beaKey)
```

## Common First Tasks

### 1. Get Current GDP

```python
# Python
import beaapi

gdp = beaapi.get_data(
    api_key,
    datasetname='NIPA',
    TableName='T10101',  # GDP Summary
    Frequency='Q',        # Quarterly
    Year='X'             # All years
)
```

```r
# R
gdp_specs <- list(
  'UserID' = beaKey,
  'Method' = 'GetData',
  'datasetname' = 'NIPA',
  'TableName' = 'T10101',
  'Frequency' = 'Q',
  'Year' = 'X'
)
gdp <- beaGet(gdp_specs)
```

### 2. Get State Personal Income

```python
# Python
state_income = beaapi.get_data(
    api_key,
    datasetname='RegionalIncome',
    TableName='CA1',
    LineCode='1',        # Personal income
    GeoFIPS='STATE',     # All states
    Year='LAST5'         # Last 5 years
)
```

```r
# R
state_specs <- list(
  'UserID' = beaKey,
  'Method' = 'GetData',
  'datasetname' = 'RegionalIncome',
  'TableName' = 'CA1',
  'LineCode' = '1',
  'GeoFIPS' = 'STATE',
  'Year' = 'LAST5'
)
state_income <- beaGet(state_specs)
```

### 3. Get International Trade Data

```python
# Python
trade = beaapi.get_data(
    api_key,
    datasetname='ITA',
    Indicator='BalGds',        # Balance on goods
    AreaOrCountry='AllCountries',
    Frequency='A',              # Annual
    Year='2020,2021,2022,2023'
)
```

```r
# R
trade_specs <- list(
  'UserID' = beaKey,
  'Method' = 'GetData',
  'datasetname' = 'ITA',
  'Indicator' = 'BalGds',
  'AreaOrCountry' = 'AllCountries',
  'Frequency' = 'A',
  'Year' = '2020,2021,2022,2023'
)
trade <- beaGet(trade_specs)
```

## Understanding the Response

BEA API returns data in this structure:

### Python (JSON dict)
```python
{
    'BEAAPI': {
        'Results': {
            'Data': [
                {
                    'TableName': 'T10101',
                    'LineDescription': 'Gross domestic product',
                    'TimePeriod': '2024Q1',
                    'DataValue': '27610.1',
                    'UNIT_MULT': '9'  # Billions
                },
                # ... more data points
            ]
        }
    }
}
```

### R (data frame)
```r
  TableName LineDescription TimePeriod DataValue UNIT_MULT
1   T10101  Gross domestic product   2024Q1   27610.1         9
2   T10101  Gross domestic product   2024Q2   27788.3         9
```

The `beaapi` Python library and `bea.R` library handle parsing for you!

## Data Exploration Workflow

Follow this pattern:

```python
# 1. See what datasets exist
datasets = beaapi.get_data_set_list(api_key)

# 2. See what parameters a dataset needs
params = beaapi.get_parameter_list(api_key, 'NIPA')

# 3. See valid values for a parameter
tables = beaapi.get_parameter_values(
    api_key,
    'NIPA',
    'TableName'
)

# 4. Get the data
data = beaapi.get_data(
    api_key,
    datasetname='NIPA',
    TableName='T10101',
    Frequency='Q',
    Year='2024'
)
```

## Tips for Success

### 1. Start Small
- Request one year at a time initially
- Test with a single table before expanding
- Use 'LAST5' for recent data

### 2. Check Parameter Requirements
Different datasets need different parameters. Always check first:
```python
params = beaapi.get_parameter_list(api_key, 'YourDataset')
```

### 3. Use Descriptive Searches
```python
# Find what you need
results = beaapi.search_metadata('personal income', api_key)
```

### 4. Save Your Results
```python
import pandas as pd

# Convert to DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv('gdp_data.csv', index=False)
```

```r
# R automatically works with data frames
write.csv(gdp_data, 'gdp_data.csv', row.names = FALSE)
```

## Common Issues

### "Invalid UserID"
- Check that you've copied the full 36-digit key
- Make sure there are no extra spaces

### "Required parameter missing"
- Each dataset needs different parameters
- Use `get_parameter_list()` to see what's required

### Rate Limit Errors
- Maximum 100 requests per minute
- Add small delays between requests: `time.sleep(0.6)`

### Empty Results
- Check if data exists for your year/frequency combination
- Try 'X' for Year to see all available data
- Verify table names with `get_parameter_values()`

## Next Steps

1. **Explore the full documentation:**
   - [README.md](README.md) - Complete overview
   - [DATASETS.md](DATASETS.md) - All available datasets
   - [API_REFERENCE.md](API_REFERENCE.md) - Detailed API docs

2. **Try the examples:**
   - Check the `examples/` directory for specific use cases

3. **Build something!**
   - Create visualizations
   - Build economic dashboards
   - Perform analysis
   - Train models

## Getting Help

- **BEA API Documentation**: https://apps.bea.gov/api/
- **Python Library Issues**: https://github.com/us-bea/beaapi/issues
- **R Library Issues**: https://github.com/us-bea/bea.R/issues
- **BEA Support**: Contact through bea.gov

## Example: Complete Mini-Project

Here's a complete example that gets GDP data and creates a simple visualization:

### Python Version
```python
import beaapi
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

# Get GDP data
gdp_data = beaapi.get_data(
    API_KEY,
    datasetname='NIPA',
    TableName='T10101',
    Frequency='Q',
    Year='2020,2021,2022,2023,2024'
)

# Convert to DataFrame
df = pd.DataFrame(gdp_data)

# Filter for GDP line
gdp = df[df['LineNumber'] == '1'].copy()

# Create plot
plt.figure(figsize=(12, 6))
plt.plot(gdp['TimePeriod'], gdp['DataValue'].astype(float))
plt.title('U.S. GDP (Quarterly)')
plt.xlabel('Quarter')
plt.ylabel('GDP (Billions of Dollars)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('gdp_chart.png')
print("Chart saved as gdp_chart.png")
```

### R Version
```r
library(bea.R)
library(ggplot2)

# Load API key
beaKey <- Sys.getenv('BEA_API_KEY')

# Get GDP data
gdpSpecs <- list(
  'UserID' = beaKey,
  'Method' = 'GetData',
  'datasetname' = 'NIPA',
  'TableName' = 'T10101',
  'Frequency' = 'Q',
  'Year' = '2020,2021,2022,2023,2024'
)

gdp_data <- beaGet(gdpSpecs)

# Filter for GDP line
gdp <- subset(gdp_data, LineNumber == '1')

# Create plot
ggplot(gdp, aes(x = TimePeriod, y = as.numeric(DataValue))) +
  geom_line(color = 'blue', size = 1) +
  labs(
    title = 'U.S. GDP (Quarterly)',
    x = 'Quarter',
    y = 'GDP (Billions of Dollars)'
  ) +
  theme_minimal() +
  theme(axis.text.x = element_text(angle = 45, hjust = 1))

ggsave('gdp_chart.png', width = 12, height = 6)
print("Chart saved as gdp_chart.png")
```

You're ready to start exploring U.S. economic data! 🚀

---

Last Updated: January 27, 2026
