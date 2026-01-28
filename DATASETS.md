# BEA Available Datasets

Comprehensive list of datasets available through the BEA API.

## National Accounts

### NIPA - National Income and Product Accounts
The flagship dataset containing comprehensive national economic data.

**Key Tables:**
- GDP and components
- Personal income and outlays
- Corporate profits
- Government receipts and expenditures
- Foreign transactions

**Frequencies:** Annual (A), Quarterly (Q), Monthly (M)

**Coverage:** 1929-present (varies by table)

**Common Parameters:**
- `TableName`: Specific NIPA table (e.g., 'T10101' for GDP)
- `Frequency`: 'A', 'Q', or 'M'
- `Year`: Specific years or 'X' for all available

### NIUnderlyingDetail
Detailed underlying data for National Income accounts.

**Features:**
- More granular breakdowns than standard NIPA
- Supports beaViz() visualization in R
- Detailed component analysis

## Regional Accounts

### RegionalIncome
State and local area personal income data.

**Geographic Levels:**
- State
- Metropolitan Statistical Area (MSA)
- County
- Combined Statistical Area (CSA)

**Data Types:**
- Personal income by component
- Per capita income
- Employment by industry
- Earnings by industry

**Parameters:**
- `GeoFIPS`: Geographic FIPS codes
- `LineCode`: Specific income components
- `Year`: Time period

### RegionalProduct
Gross Domestic Product by state and metropolitan area.

**Coverage:**
- All 50 states plus DC
- Metropolitan areas
- Industry contributions to state GDP

**Frequencies:** Annual

## Industry Accounts

### GDPbyIndustry
GDP broken down by industry sectors.

**Industries Covered:**
- Agriculture, forestry, fishing, hunting
- Mining
- Utilities
- Construction
- Manufacturing (detailed breakdown)
- Wholesale trade
- Retail trade
- Transportation and warehousing
- Information
- Finance and insurance
- Real estate
- Professional and business services
- Educational services
- Health care
- Arts, entertainment, recreation
- Accommodation and food services
- Government

**Metrics:**
- Value added by industry
- Compensation of employees
- Gross operating surplus
- Real vs. nominal values

### InputOutput
Input-Output accounts showing industry interdependencies.

**Table Types:**
- Supply tables
- Use tables
- Make tables
- Direct requirements
- Total requirements

**Years Available:** Benchmark years (every 5 years) plus annual updates

## International Accounts

### ITA - International Transactions Accounts
U.S. international trade in goods and services.

**Categories:**
- Exports of goods and services
- Imports of goods and services
- Primary income receipts and payments
- Secondary income receipts and payments

**Frequencies:** Quarterly, Annual

**Detail Levels:**
- Summary data
- Detailed goods categories
- Detailed services categories

### IIP - International Investment Position
U.S. assets and liabilities with foreign countries.

**Components:**
- U.S. assets abroad
  - Financial derivatives
  - Direct investment
  - Portfolio investment
  - Other investment
  - Reserve assets

- Foreign assets in the U.S.
  - Financial derivatives
  - Direct investment
  - Portfolio investment
  - Other investment

**Valuation:** Market value, book value, historical cost (varies by component)

### IntlServTrade
International trade in services (detailed).

**Service Types:**
- Maintenance and repair services
- Transport
- Travel
- Insurance services
- Financial services
- Charges for use of intellectual property
- Telecommunications
- Computer and information services
- Research and development
- Professional and management consulting
- Technical, trade-related services
- Other business services
- Personal, cultural, recreational services
- Government goods and services

**Geographic Detail:** By country and region

## Fixed Assets

### FixedAssets
Current-cost net stock, depreciation, and investment in fixed assets.

**Asset Types:**
- Equipment
- Structures
- Intellectual property products
- Consumer durables

**Sectors:**
- Private (nonresidential, residential)
- Government (federal, state/local)

**Metrics:**
- Net stocks
- Depreciation
- Investment
- Chain-type quantity indexes

## Direct Investment

### MNE - Multinational Enterprises
Activities of multinational enterprises.

**Data Categories:**
- Operations of U.S. parent companies
- Operations of U.S. affiliates of foreign companies
- Financial and operating data
- Employment data

**Geographic Coverage:** Major countries and regions

**Industries:** Detailed industry breakdowns

## Additional Datasets

### UnderlyingGDPbyIndustry
More detailed GDP by industry data.

**Features:**
- Additional industry detail
- Supporting calculations
- Chain-type quantity indexes

### APIDatasetMetaData
Metadata about available datasets.

**Information Provided:**
- Dataset descriptions
- Available parameters
- Data vintages
- Update schedules

## Data Frequencies

Different datasets support different update frequencies:

- **Annual (A)**: Updated once per year
- **Quarterly (Q)**: Updated four times per year
- **Monthly (M)**: Updated twelve times per year

## Common Parameters Across Datasets

### Geographic Parameters
- `GeoFIPS`: FIPS codes for geographic areas
  - 'STATE' for all states
  - '00000' for U.S. total
  - Specific codes for counties/MSAs

### Time Parameters
- `Year`:
  - Specific year: '2024'
  - Multiple years: '2023,2024,2025'
  - All years: 'X' or 'ALL'

### Format Parameters
- `ResultFormat`: 'JSON' or 'XML'
- Most libraries default to JSON

### Detail Level
- `TableName` or `TableID`: Specific table identifiers
- `LineCode`: Specific data series within tables
- `Frequency`: Aggregation period

## Dataset Selection Guide

### For National Economic Analysis
→ Use **NIPA** for comprehensive national accounts

### For State/Local Analysis
→ Use **RegionalIncome** for income data
→ Use **RegionalProduct** for state GDP

### For Industry Analysis
→ Use **GDPbyIndustry** for value-added by industry
→ Use **InputOutput** for industry relationships

### For International Trade
→ Use **ITA** for trade balances
→ Use **IIP** for investment positions
→ Use **IntlServTrade** for detailed services trade

### For Investment Analysis
→ Use **FixedAssets** for capital stock data

### For Corporate Analysis
→ Use **MNE** for multinational enterprise data

## Data Retrieval Examples

### Python (beaapi)
```python
import beaapi

# Get parameter list for a dataset
params = beaapi.get_parameter_list(api_key, 'NIPA')

# Get parameter values
values = beaapi.get_parameter_values(
    api_key,
    'NIPA',
    'TableName'
)

# Retrieve specific data
data = beaapi.get_data(
    api_key,
    datasetname='NIPA',
    TableName='T10101',
    Frequency='Q',
    Year='2024,2025'
)
```

### R (bea.R)
```r
library(bea.R)

# Get metadata for RegionalIncome
specs <- list(
  'UserID' = beaKey,
  'Method' = 'GetParameterList',
  'datasetname' = 'RegionalIncome'
)
params <- beaGet(specs)

# Get regional data
dataSpecs <- list(
  'UserID' = beaKey,
  'Method' = 'GetData',
  'datasetname' = 'RegionalIncome',
  'LineCode' = '1',
  'GeoFIPS' = 'STATE',
  'Year' = 'LAST5'
)
regionData <- beaGet(dataSpecs)
```

## Update Schedule

Most BEA datasets follow regular release schedules:

- **GDP**: Released ~30 days after quarter end (advance), with revisions
- **Personal Income**: Released monthly
- **International Transactions**: Released quarterly
- **Regional Data**: Released annually (usually in December)
- **Industry Accounts**: Released annually with quarterly updates

Check BEA's news release calendar for specific dates: https://www.bea.gov/news/schedule

## Data Revisions

BEA regularly revises data as new information becomes available:

- **Advance estimates**: First release, subject to revision
- **Preliminary estimates**: Second release with more complete data
- **Final estimates**: Third release for quarterly data
- **Annual revisions**: Usually in July/August
- **Comprehensive revisions**: Every 5 years with methodological updates

Always note the data vintage when conducting analysis.

---

Last Updated: January 27, 2026
