# BEA (Bureau of Economic Analysis) Data Access Guide

This repository contains documentation and resources for accessing data from the U.S. Bureau of Economic Analysis.

## Overview

The Bureau of Economic Analysis (BEA) provides comprehensive economic data through multiple access methods, including an official API, Python and R libraries, and interactive web tools.

## Table of Contents

- [Data Organization](#data-organization)
- [API Access](#api-access)
- [Official Libraries](#official-libraries)
- [Available Datasets](#available-datasets)
- [Getting Started](#getting-started)
- [Resources](#resources)

## Data Organization

BEA organizes economic data through three primary access routes:

### 1. By Topic
- Gross Domestic Product (GDP)
- Consumer Spending
- Income & Saving
- Industries
- International Trade & Investment
- Prices & Inflation
- Investment in Fixed Assets
- Employment
- Government
- Special Topics

### 2. By Place
- United States (National)
- United States & the World (International)
- States and Territories
- County/Metro/Local Areas

### 3. By Economic Account
- **National Accounts**: GDP, personal income, corporate profits
- **Regional Accounts**: State and local economic data
- **Industry Accounts**: GDP by industry, input-output tables
- **International Accounts**: Trade, investment, international transactions

## API Access

### Registration
1. Register for a free API key at: https://apps.bea.gov/api/signup/
2. You'll receive a 36-digit API key via email
3. API requests are limited to 100 requests per minute

### API Endpoint
Base URL: `https://apps.bea.gov/api/data`

### Authentication
Include your API key in all requests using the `UserID` parameter.

## Official Libraries

BEA maintains two official API client libraries:

### Python: beaapi
- **Repository**: https://github.com/us-bea/beaapi
- **Stars**: 51
- **License**: CC0-1.0
- **Last Updated**: July 2025

#### Installation
```bash
pip install beaapi
```

#### Quick Start
```python
import beaapi

# Get list of available datasets
datasets = beaapi.get_data_set_list(beakey)

# Search for specific data
results = beaapi.search_metadata('Gross domestic', beakey)

# Retrieve data
data = beaapi.get_data(
    beakey,
    datasetname='NIPA',
    TableName='T20305',
    Frequency='Q',
    Year='2015'
)

# Convert to wide format
wide_data = beaapi.to_wide_vars_in_cols(data)
```

#### Features
- Automatic rate limiting (100 requests/minute)
- Metadata caching for improved performance
- Support for all 13 BEA datasets
- Easy data format conversion

### R: bea.R
- **Repository**: https://github.com/us-bea/bea.R
- **Stars**: 128 (most popular)
- **Last Updated**: May 2025

#### Installation
```r
# Stable version
install.packages('bea.R')
library(bea.R)

# Development version
install.packages('devtools')
devtools::install_github('us-bea/bea.R')
```

#### Quick Start
```r
library(bea.R)

# Store your API key
beaKey <- 'YOUR-36-DIGIT-API-KEY'

# Search for data
beaSearch('personal consumption', beaKey)

# Retrieve data
beaSpecs <- list(
  'UserID' = beaKey,
  'Method' = 'GetData',
  'datasetname' = 'NIPA',
  'TableName' = 'T20305',
  'Frequency' = 'Q',
  'Year' = 'X',
  'ResultFormat' = 'json'
)
beaPayload <- beaGet(beaSpecs)

# Visualize data (experimental)
beaViz(beaKey)
```

#### Available Functions
- `beaSearch()`: Search datasets by keyword
- `beaGet()`: Retrieve data with customizable format
- `beaViz()`: Interactive dashboard visualization (NIPA and NIUnderlyingDetail only)

## Available Datasets

The BEA API provides access to 13 major datasets:

### 1. NIPA - National Income and Product Accounts
The most comprehensive dataset including GDP, personal income, corporate profits, and related economic indicators.

### 2. Regional Data
- State GDP and personal income
- County and metropolitan area data
- Regional economic indicators

### 3. International Data
- **ITA**: International Trade in Services
- **IIP**: International Investment Position
- Trade balances and foreign investment

### 4. Industry Data
- GDP by industry
- Input-Output tables
- Industry-specific economic metrics

### 5. Additional Datasets
- Fixed Assets
- Direct Investment
- Multinational Enterprises
- And more...

## Getting Started

### Step 1: Get an API Key
Visit https://apps.bea.gov/api/signup/ and register with your name and email.

### Step 2: Choose Your Tool
- **Python users**: Install `beaapi` with `pip install beaapi`
- **R users**: Install `bea.R` with `install.packages('bea.R')`
- **Other languages**: Use the REST API directly

### Step 3: Explore Available Data
```python
# Python
import beaapi
datasets = beaapi.get_data_set_list(your_api_key)
```

```r
# R
library(bea.R)
beaSearch('your search term', beaKey)
```

### Step 4: Retrieve and Analyze
Use the library functions to retrieve specific datasets and analyze the data.

## Best Practices

### API Key Security
- Store API keys in environment variables or config files
- Never commit API keys to version control
- Use `.env` files with python-dotenv for Python projects

### Rate Limiting
- Maximum 100 requests per minute
- The Python library (`beaapi`) includes automatic throttling
- Implement retry logic for production applications

### Data Caching
- Cache frequently accessed metadata
- Store retrieved datasets locally when appropriate
- Use data warehousing for large-scale applications

## Interactive Tools

BEA also provides several web-based interactive tools:

- **Interactive Data**: Explore datasets through web interface
- **BEARFACTS**: Regional data tool
- **Industry Facts**: Industry-specific statistics
- **Country Facts**: International comparisons
- **GDP & Personal Income Mapping**: Geographic visualization
- **Trade in Value Added Table Builder**: Trade analysis
- **RIMS II**: Regional Input-Output Modeling System

## Additional Resources

### Official Documentation
- Main Website: https://www.bea.gov
- Data Portal: https://www.bea.gov/data
- API Portal: https://apps.bea.gov/api
- GitHub Organization: https://github.com/us-bea

### Learning Resources
- BEA Learning Center: https://www.bea.gov/resources/learning-center
- Methodologies: https://www.bea.gov/resources/methodologies
- Glossary: https://www.bea.gov/resources/glossary

### Other Repositories
- **well-being**: Code for BEA's Prototype Measures of Economic Well-Being
- **eu.us.opendata**: EU-US comparable datasets (R library)
- **econ-visual-guide**: Economics educational resource

## Example Use Cases

### Tracking GDP Growth
```python
import beaapi

# Get quarterly GDP data
gdp_data = beaapi.get_data(
    api_key,
    datasetname='NIPA',
    TableName='T10101',  # GDP table
    Frequency='Q',
    Year='2024,2025'
)
```

### Regional Analysis
```r
# Get state-level personal income
stateSpecs <- list(
  'UserID' = beaKey,
  'Method' = 'GetData',
  'datasetname' = 'RegionalIncome',
  'LineCode' = '1',
  'GeoFIPS' = 'STATE',
  'Year' = 'ALL'
)
stateData <- beaGet(stateSpecs)
```

### Industry Comparison
```python
# Compare industry GDP contributions
industry_data = beaapi.get_data(
    api_key,
    datasetname='GDPbyIndustry',
    Industry='ALL',
    Year='2023,2024',
    Frequency='A'
)
```

## Contributing

This is a documentation repository. For issues with the official BEA libraries:
- Python beaapi: https://github.com/us-bea/beaapi/issues
- R bea.R: https://github.com/us-bea/bea.R/issues

## License

This documentation is provided for informational purposes. BEA data and official libraries use the CC0-1.0 license (public domain).

## Support

For BEA data or API questions, contact BEA directly through their website or official support channels.

---

Last Updated: January 27, 2026
