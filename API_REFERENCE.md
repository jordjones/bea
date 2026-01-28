# BEA API Reference

Complete reference for the Bureau of Economic Analysis API.

## Base Information

**Base URL:** `https://apps.bea.gov/api/data`

**Authentication:** API Key (36-digit unique identifier)

**Registration:** https://apps.bea.gov/api/signup/

**Rate Limit:** 100 requests per minute

**Response Formats:** JSON, XML

## API Methods

The BEA API uses a method-based approach where different methods provide different types of information.

### GetDataSetList

Returns a list of all available datasets.

**Purpose:** Discover what datasets are available

**Parameters:**
- `UserID` (required): Your API key
- `ResultFormat` (optional): 'JSON' or 'XML' (default: XML)

**Example Request:**
```
https://apps.bea.gov/api/data?UserID=YOUR-API-KEY&method=GetDataSetList&ResultFormat=JSON
```

**Response Structure:**
```json
{
  "BEAAPI": {
    "Results": {
      "Dataset": [
        {
          "DatasetName": "NIPA",
          "DatasetDescription": "National Income and Product Accounts"
        },
        {
          "DatasetName": "RegionalIncome",
          "DatasetDescription": "Regional Income"
        }
        // ... more datasets
      ]
    }
  }
}
```

### GetParameterList

Returns parameters available for a specific dataset.

**Purpose:** Discover what parameters you can use to filter data

**Parameters:**
- `UserID` (required): Your API key
- `DatasetName` (required): Name of the dataset
- `ResultFormat` (optional): 'JSON' or 'XML'

**Example Request:**
```
https://apps.bea.gov/api/data?UserID=YOUR-API-KEY&method=GetParameterList&datasetname=NIPA&ResultFormat=JSON
```

**Response Structure:**
```json
{
  "BEAAPI": {
    "Results": {
      "Parameter": [
        {
          "ParameterName": "Frequency",
          "ParameterDataType": "string",
          "ParameterDescription": "A - Annual, Q - Quarterly, M - Monthly",
          "ParameterIsRequiredFlag": "1"
        }
        // ... more parameters
      ]
    }
  }
}
```

### GetParameterValues

Returns valid values for a specific parameter.

**Purpose:** Get the list of valid values for a parameter (e.g., all table names)

**Parameters:**
- `UserID` (required): Your API key
- `DatasetName` (required): Name of the dataset
- `ParameterName` (required): Name of the parameter
- `ResultFormat` (optional): 'JSON' or 'XML'

**Example Request:**
```
https://apps.bea.gov/api/data?UserID=YOUR-API-KEY&method=GetParameterValues&datasetname=NIPA&ParameterName=TableName&ResultFormat=JSON
```

**Response Structure:**
```json
{
  "BEAAPI": {
    "Results": {
      "ParamValue": [
        {
          "Key": "1",
          "Desc": "Table 1.1.1. Percent Change From Preceding Period in Real Gross Domestic Product"
        }
        // ... more values
      ]
    }
  }
}
```

### GetParameterValuesFiltered

Returns parameter values filtered by other parameters.

**Purpose:** Get parameter values that depend on other parameter selections

**Parameters:**
- `UserID` (required): Your API key
- `DatasetName` (required): Name of the dataset
- `TargetParameter` (required): Parameter to get values for
- Additional filtering parameters (dataset-specific)
- `ResultFormat` (optional): 'JSON' or 'XML'

**Example Request:**
```
https://apps.bea.gov/api/data?UserID=YOUR-API-KEY&method=GetParameterValuesFiltered&datasetname=RegionalIncome&TargetParameter=LineCode&TableName=CA1&ResultFormat=JSON
```

### GetData

Retrieves actual economic data.

**Purpose:** Get the actual dataset values

**Parameters:**
- `UserID` (required): Your API key
- `DatasetName` (required): Name of the dataset
- Dataset-specific parameters (varies by dataset)
- `ResultFormat` (optional): 'JSON' or 'XML'

**Example Request:**
```
https://apps.bea.gov/api/data?UserID=YOUR-API-KEY&method=GetData&datasetname=NIPA&TableName=T10101&Frequency=Q&Year=2024&ResultFormat=JSON
```

**Response Structure:**
```json
{
  "BEAAPI": {
    "Results": {
      "Data": [
        {
          "TableName": "T10101",
          "SeriesCode": "A191RL",
          "LineNumber": "1",
          "LineDescription": "Gross domestic product",
          "TimePeriod": "2024Q1",
          "METRIC_NAME": "Current Dollars",
          "CL_UNIT": "Level",
          "UNIT_MULT": "9",
          "DataValue": "27610.1"
        }
        // ... more data points
      ]
    }
  }
}
```

## Dataset-Specific Parameters

### NIPA Parameters

**Required:**
- `Frequency`: 'A' (Annual), 'Q' (Quarterly), or 'M' (Monthly)
- `Year`: Year or comma-separated years, or 'X' for all

**Optional:**
- `TableName`: Specific NIPA table (e.g., 'T10101')
- `TableID`: Alternative to TableName

**Example:**
```
datasetname=NIPA&TableName=T10101&Frequency=Q&Year=2023,2024
```

### RegionalIncome Parameters

**Required:**
- `LineCode`: Specific data line
- `GeoFIPS`: Geographic FIPS code or 'STATE' for all states
- `Year`: Year, 'LAST5', 'LAST10', or 'ALL'

**Optional:**
- `TableName`: Specific regional table

**Example:**
```
datasetname=RegionalIncome&TableName=CA1&LineCode=1&GeoFIPS=STATE&Year=LAST5
```

**Common GeoFIPS Values:**
- `STATE`: All states
- `00000`: United States total
- `06000`: California (state codes)
- `06037`: Los Angeles County (county codes)

### RegionalProduct Parameters

**Required:**
- `Component`: 'SAGDP' for state GDP
- `IndustryId`: Industry code or 'ALL'
- `GeoFIPS`: Geographic code
- `Year`: Year or range

**Example:**
```
datasetname=RegionalProduct&Component=SAGDP&IndustryId=ALL&GeoFIPS=STATE&Year=2020,2021,2022
```

### GDPbyIndustry Parameters

**Required:**
- `Industry`: Industry code or 'ALL'
- `Frequency`: 'A' (Annual) or 'Q' (Quarterly)
- `Year`: Year or years

**Optional:**
- `TableID`: Specific table

**Example:**
```
datasetname=GDPbyIndustry&Industry=ALL&Frequency=A&Year=2023
```

### ITA (International Transactions) Parameters

**Required:**
- `Indicator`: Specific indicator code
- `AreaOrCountry`: Geographic area
- `Frequency`: 'A', 'Q', or 'QSA' (seasonally adjusted)
- `Year`: Year or years

**Example:**
```
datasetname=ITA&Indicator=BalGds&AreaOrCountry=AllCountries&Frequency=A&Year=2023
```

### IIP (International Investment Position) Parameters

**Required:**
- `TypeOfInvestment`: Investment type code
- `Component`: Component code
- `Frequency`: 'A' or 'Q'
- `Year`: Year or years

**Example:**
```
datasetname=IIP&TypeOfInvestment=FinAcct&Component=ChgPosPrice&Frequency=A&Year=2023
```

### InputOutput Parameters

**Required:**
- `TableID`: Specific I-O table
- `Year`: Year

**Example:**
```
datasetname=InputOutput&TableID=1&Year=2017
```

### FixedAssets Parameters

**Required:**
- `TableName`: Specific fixed assets table
- `Year`: Year or 'ALL'

**Example:**
```
datasetname=FixedAssets&TableName=FAAt201&Year=ALL
```

### MNE (Multinational Enterprises) Parameters

**Required:**
- `DirectionOfInvestment`: 'Inward' or 'Outward'
- `Classification`: Classification type
- `Year`: Year or 'ALL'

**Optional:**
- `Country`: Specific country code
- `Industry`: Industry code

**Example:**
```
datasetname=MNE&DirectionOfInvestment=Outward&Classification=Country&Year=2022
```

## Error Handling

### Common Error Codes

**Invalid API Key:**
```json
{
  "BEAAPI": {
    "Error": {
      "APIErrorCode": "40",
      "APIErrorDescription": "Invalid UserID"
    }
  }
}
```

**Missing Required Parameter:**
```json
{
  "BEAAPI": {
    "Error": {
      "APIErrorCode": "50",
      "APIErrorDescription": "Required parameter is missing"
    }
  }
}
```

**Invalid Parameter Value:**
```json
{
  "BEAAPI": {
    "Error": {
      "APIErrorCode": "51",
      "APIErrorDescription": "Invalid parameter value"
    }
  }
}
```

**Rate Limit Exceeded:**
```json
{
  "BEAAPI": {
    "Error": {
      "APIErrorCode": "30",
      "APIErrorDescription": "Rate limit exceeded"
    }
  }
}
```

## Best Practices

### 1. Discovery Workflow

Follow this pattern to discover available data:

```
1. GetDataSetList → See all datasets
2. GetParameterList → See parameters for your dataset
3. GetParameterValues → See valid values for each parameter
4. GetData → Retrieve the actual data
```

### 2. Rate Limiting

Implement exponential backoff:

```python
import time
import requests

def api_call_with_retry(url, max_retries=3):
    for attempt in range(max_retries):
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 429:  # Rate limit
            wait_time = 2 ** attempt
            time.sleep(wait_time)
        else:
            break
    return None
```

### 3. Caching

Cache metadata and infrequently changing data:

```python
import json
from datetime import datetime, timedelta

class BEACache:
    def __init__(self, cache_duration_hours=24):
        self.cache = {}
        self.duration = timedelta(hours=cache_duration_hours)

    def get(self, key):
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now() - timestamp < self.duration:
                return data
        return None

    def set(self, key, data):
        self.cache[key] = (data, datetime.now())
```

### 4. Error Handling

Always check for errors in responses:

```python
def parse_bea_response(response_json):
    if 'Error' in response_json.get('BEAAPI', {}):
        error = response_json['BEAAPI']['Error']
        raise Exception(f"BEA API Error {error['APIErrorCode']}: {error['APIErrorDescription']}")
    return response_json['BEAAPI']['Results']
```

### 5. Batch Requests

Request multiple years at once:

```python
# Instead of separate calls for each year
years = ','.join(['2020', '2021', '2022', '2023'])
# Use: Year=2020,2021,2022,2023
```

### 6. Response Size Management

For large datasets:
- Request specific tables rather than all data
- Use year ranges strategically
- Filter by geography when possible

## URL Construction

### Manual URL Building

```python
from urllib.parse import urlencode

def build_bea_url(method, dataset=None, **params):
    base_url = "https://apps.bea.gov/api/data"

    query_params = {
        'UserID': params.pop('api_key'),
        'method': method,
        'ResultFormat': 'JSON'
    }

    if dataset:
        query_params['datasetname'] = dataset

    query_params.update(params)

    return f"{base_url}?{urlencode(query_params)}"

# Usage
url = build_bea_url(
    'GetData',
    dataset='NIPA',
    api_key='YOUR-KEY',
    TableName='T10101',
    Frequency='Q',
    Year='2024'
)
```

### URL Encoding

Always URL-encode special characters:
- Spaces: `%20`
- Commas: `%2C` (though often accepted unencoded)
- Ampersands: `%26`

## Testing

### Test Your API Key

```bash
curl "https://apps.bea.gov/api/data?UserID=YOUR-API-KEY&method=GetDataSetList&ResultFormat=JSON"
```

### Validate Parameter Values

Before requesting data, validate your parameters:

```python
def validate_parameters(api_key, dataset, **params):
    # Get valid parameters
    param_list = get_parameter_list(api_key, dataset)

    # Get valid values for each parameter
    for param_name, param_value in params.items():
        valid_values = get_parameter_values(api_key, dataset, param_name)
        if param_value not in valid_values:
            raise ValueError(f"Invalid value '{param_value}' for parameter '{param_name}'")
```

## Complete Examples

### Python with requests

```python
import requests

API_KEY = 'YOUR-API-KEY'
BASE_URL = 'https://apps.bea.gov/api/data'

def get_gdp_data(year):
    params = {
        'UserID': API_KEY,
        'method': 'GetData',
        'datasetname': 'NIPA',
        'TableName': 'T10101',
        'Frequency': 'Q',
        'Year': year,
        'ResultFormat': 'JSON'
    }

    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()

    data = response.json()
    return data['BEAAPI']['Results']['Data']

# Get data
gdp_data = get_gdp_data('2024')
```

### R with httr

```r
library(httr)
library(jsonlite)

API_KEY <- 'YOUR-API-KEY'
BASE_URL <- 'https://apps.bea.gov/api/data'

get_gdp_data <- function(year) {
  response <- GET(
    BASE_URL,
    query = list(
      UserID = API_KEY,
      method = 'GetData',
      datasetname = 'NIPA',
      TableName = 'T10101',
      Frequency = 'Q',
      Year = year,
      ResultFormat = 'JSON'
    )
  )

  content <- content(response, as = 'text', encoding = 'UTF-8')
  data <- fromJSON(content)

  return(data$BEAAPI$Results$Data)
}

# Get data
gdp_data <- get_gdp_data('2024')
```

### JavaScript/Node.js

```javascript
const axios = require('axios');

const API_KEY = 'YOUR-API-KEY';
const BASE_URL = 'https://apps.bea.gov/api/data';

async function getGDPData(year) {
  const params = {
    UserID: API_KEY,
    method: 'GetData',
    datasetname: 'NIPA',
    TableName: 'T10101',
    Frequency: 'Q',
    Year: year,
    ResultFormat: 'JSON'
  };

  const response = await axios.get(BASE_URL, { params });
  return response.data.BEAAPI.Results.Data;
}

// Get data
getGDPData('2024')
  .then(data => console.log(data))
  .catch(err => console.error(err));
```

## Rate Limit Management

### Request Tracker

```python
from collections import deque
from datetime import datetime, timedelta
import time

class RateLimiter:
    def __init__(self, max_requests=100, time_window=60):
        self.max_requests = max_requests
        self.time_window = time_window  # seconds
        self.requests = deque()

    def wait_if_needed(self):
        now = datetime.now()
        cutoff = now - timedelta(seconds=self.time_window)

        # Remove old requests
        while self.requests and self.requests[0] < cutoff:
            self.requests.popleft()

        # Wait if at limit
        if len(self.requests) >= self.max_requests:
            sleep_time = (self.requests[0] - cutoff).total_seconds()
            if sleep_time > 0:
                time.sleep(sleep_time)
                self.wait_if_needed()

        self.requests.append(now)

# Usage
limiter = RateLimiter()

for request in my_requests:
    limiter.wait_if_needed()
    response = make_api_call(request)
```

---

Last Updated: January 27, 2026
