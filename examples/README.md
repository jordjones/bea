# BEA API Examples

This directory contains practical examples for using the BEA API with Python and R.

## Prerequisites

### Python Examples
```bash
# Install required packages
pip install beaapi pandas matplotlib python-dotenv
```

### R Examples
```r
# Install required packages
install.packages(c('bea.R', 'ggplot2', 'dplyr', 'tidyr', 'gridExtra'))
```

### API Key Setup

Create a `.env` file in the project root (one level up from examples/):
```
BEA_API_KEY=your-36-digit-api-key-here
```

Or for R, create a `.Renviron` file:
```
BEA_API_KEY=your-36-digit-api-key-here
```

## Available Examples

### Python Examples

#### 1. GDP Analysis (`python_gdp_example.py`)
**What it does:**
- Fetches quarterly GDP data
- Calculates growth rates
- Creates visualizations showing GDP trends and QoQ growth
- Exports data to CSV

**Run it:**
```bash
cd examples
python python_gdp_example.py
```

**Output:**
- `gdp_analysis.png` - Visualization with two charts
- `gdp_data.csv` - Raw data export
- Console output with summary statistics

**Key features demonstrated:**
- Basic API data retrieval
- Data processing with pandas
- Time series analysis
- Visualization with matplotlib

---

#### 2. Regional Income Analysis (`python_regional_example.py`)
**What it does:**
- Fetches state-level personal income data
- Identifies top states by per capita income
- Compares trends across multiple states
- Calculates growth rates between years
- Exports data for mapping tools

**Run it:**
```bash
cd examples
python python_regional_example.py
```

**Output:**
- `state_comparison.png` - Multi-state trend comparison
- `state_income_data.csv` - Full dataset
- `state_growth.csv` - Growth rates by state
- Console output with rankings and analysis

**Key features demonstrated:**
- Regional data retrieval
- State comparisons
- Growth rate calculations
- Data export for external tools

---

### R Examples

#### 3. GDP Analysis (`r_gdp_example.R`)
**What it does:**
- Same functionality as Python GDP example
- Uses ggplot2 for publication-quality graphics
- Demonstrates R-specific data manipulation with dplyr

**Run it:**
```r
setwd("examples")
source("r_gdp_example.R")
```

**Output:**
- `gdp_analysis.png` - ggplot2 visualization
- `gdp_data.csv` - Data export

**Key features demonstrated:**
- bea.R package usage
- Data manipulation with dplyr
- Visualization with ggplot2

---

## Example Modifications

### Change Time Period

**Python:**
```python
# In the script, modify:
df = get_gdp_data(years='2022,2023,2024')  # Specific years
df = get_gdp_data(years='X')               # All available years
```

**R:**
```r
# In the script, modify:
df <- get_gdp_data(years = "2022,2023,2024")  # Specific years
df <- get_gdp_data(years = "X")               # All available years
```

### Change States in Comparison

**Python:**
```python
# Modify the compare_states call:
compare_states(df, states=['California', 'Texas', 'Ohio', 'Michigan'])
```

**R:**
```r
# Add similar functionality by filtering:
states_to_compare <- c('California', 'Texas', 'Ohio', 'Michigan')
filtered_data <- df %>% filter(GeoName %in% states_to_compare)
```

### Change Data Frequency

**Python:**
```python
# For annual data instead of quarterly:
data = beaapi.get_data(
    API_KEY,
    datasetname='NIPA',
    TableName='T10101',
    Frequency='A',  # Changed from 'Q'
    Year='2020,2021,2022,2023'
)
```

## Common Issues and Solutions

### Issue: "BEA_API_KEY not found"
**Solution:** Make sure your `.env` or `.Renviron` file is in the correct location (project root, not examples directory)

### Issue: "ModuleNotFoundError" or "Package not found"
**Solution:** Install missing packages:
```bash
# Python
pip install beaapi pandas matplotlib python-dotenv

# R
install.packages(c('bea.R', 'ggplot2', 'dplyr'))
```

### Issue: Rate limit errors
**Solution:** Add delays between requests if making multiple calls:
```python
import time
time.sleep(1)  # Wait 1 second between requests
```

### Issue: Empty or unexpected data
**Solution:**
1. Verify the table name and parameters are correct
2. Check if data exists for your requested time period
3. Use `get_parameter_values()` to see valid options

## Creating Your Own Examples

### Template for New Python Example

```python
import beaapi
from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

def get_my_data():
    """Fetch your specific data"""
    data = beaapi.get_data(
        API_KEY,
        datasetname='DATASET_NAME',
        # Add required parameters here
    )
    return data

def analyze_my_data(data):
    """Add your analysis logic"""
    pass

def main():
    data = get_my_data()
    results = analyze_my_data(data)
    return results

if __name__ == "__main__":
    main()
```

### Template for New R Example

```r
library(bea.R)

beaKey <- Sys.getenv('BEA_API_KEY')

get_my_data <- function() {
  specs <- list(
    'UserID' = beaKey,
    'Method' = 'GetData',
    'datasetname' = 'DATASET_NAME',
    # Add required parameters here
  )
  data <- beaGet(specs)
  return(data)
}

analyze_my_data <- function(data) {
  # Add your analysis logic
}

main <- function() {
  data <- get_my_data()
  results <- analyze_my_data(data)
  return(results)
}

# Run
results <- main()
```

## Additional Resources

- **NIPA Tables**: https://apps.bea.gov/iTable/index_nipa.cfm
- **Regional Data**: https://apps.bea.gov/itable/iTable.cfm?ReqID=70
- **API Documentation**: https://apps.bea.gov/api/
- **BEA Data Portal**: https://www.bea.gov/data

## Contributing

Have a useful example to share? Consider:
1. Following the existing code structure
2. Adding clear comments and docstrings
3. Including example output
4. Testing with the latest API version
5. Documenting any special requirements

## Next Steps

After running these examples:
1. Modify them for your specific needs
2. Explore other BEA datasets (see ../DATASETS.md)
3. Combine multiple datasets for comprehensive analysis
4. Build dashboards or automated reports
5. Integrate with your existing data pipelines

Happy analyzing! 📊

---

Last Updated: January 27, 2026
