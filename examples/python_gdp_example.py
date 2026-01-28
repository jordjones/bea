"""
Example: Fetch and analyze U.S. GDP data using the BEA API

This script demonstrates how to:
1. Connect to the BEA API
2. Retrieve GDP data
3. Process and analyze the data
4. Create a simple visualization
"""

import beaapi
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os

# Load API key from environment
load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

if not API_KEY:
    print("Error: BEA_API_KEY not found in environment variables")
    print("Create a .env file with: BEA_API_KEY=your-key-here")
    exit(1)

def get_gdp_data(years='2020,2021,2022,2023,2024'):
    """
    Fetch GDP data from BEA API

    Args:
        years: Comma-separated string of years or 'X' for all

    Returns:
        pandas DataFrame with GDP data
    """
    print(f"Fetching GDP data for years: {years}")

    data = beaapi.get_data(
        API_KEY,
        datasetname='NIPA',
        TableName='T10101',  # GDP Summary table
        Frequency='Q',        # Quarterly data
        Year=years
    )

    df = pd.DataFrame(data)
    return df

def analyze_gdp(df):
    """
    Perform basic analysis on GDP data

    Args:
        df: DataFrame with GDP data
    """
    # Filter for main GDP line (Line 1)
    gdp = df[df['LineNumber'] == '1'].copy()

    # Convert DataValue to numeric
    gdp['DataValue'] = pd.to_numeric(gdp['DataValue'])

    # Calculate quarter-over-quarter growth
    gdp = gdp.sort_values('TimePeriod')
    gdp['QoQ_Growth'] = gdp['DataValue'].pct_change() * 100

    print("\n=== GDP Summary Statistics ===")
    print(f"Latest Quarter: {gdp.iloc[-1]['TimePeriod']}")
    print(f"Latest GDP: ${gdp.iloc[-1]['DataValue']:.1f} billion")
    print(f"Latest QoQ Growth: {gdp.iloc[-1]['QoQ_Growth']:.2f}%")
    print(f"\nAverage GDP: ${gdp['DataValue'].mean():.1f} billion")
    print(f"Min GDP: ${gdp['DataValue'].min():.1f} billion")
    print(f"Max GDP: ${gdp['DataValue'].max():.1f} billion")

    return gdp

def visualize_gdp(gdp):
    """
    Create visualization of GDP trends

    Args:
        gdp: DataFrame with GDP data
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

    # Plot 1: GDP Level
    ax1.plot(range(len(gdp)), gdp['DataValue'],
             marker='o', linewidth=2, markersize=4, color='#1f77b4')
    ax1.set_title('U.S. Gross Domestic Product (Quarterly)', fontsize=16, fontweight='bold')
    ax1.set_xlabel('Quarter', fontsize=12)
    ax1.set_ylabel('GDP (Billions of Dollars)', fontsize=12)
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(range(0, len(gdp), 2))
    ax1.set_xticklabels(gdp['TimePeriod'].iloc[::2], rotation=45, ha='right')

    # Add annotations for min and max
    max_idx = gdp['DataValue'].idxmax()
    min_idx = gdp['DataValue'].idxmin()
    max_val = gdp.loc[max_idx, 'DataValue']
    min_val = gdp.loc[min_idx, 'DataValue']
    max_period = gdp.loc[max_idx, 'TimePeriod']
    min_period = gdp.loc[min_idx, 'TimePeriod']

    # Plot 2: Quarter-over-Quarter Growth Rate
    growth_data = gdp[gdp['QoQ_Growth'].notna()]
    colors = ['green' if x >= 0 else 'red' for x in growth_data['QoQ_Growth']]
    ax2.bar(range(len(growth_data)), growth_data['QoQ_Growth'], color=colors, alpha=0.7)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax2.set_title('Quarter-over-Quarter GDP Growth Rate', fontsize=16, fontweight='bold')
    ax2.set_xlabel('Quarter', fontsize=12)
    ax2.set_ylabel('Growth Rate (%)', fontsize=12)
    ax2.grid(True, alpha=0.3, axis='y')
    ax2.set_xticks(range(0, len(growth_data), 2))
    ax2.set_xticklabels(growth_data['TimePeriod'].iloc[::2], rotation=45, ha='right')

    plt.tight_layout()
    plt.savefig('gdp_analysis.png', dpi=300, bbox_inches='tight')
    print("\n=== Visualization saved as 'gdp_analysis.png' ===")

    # Optionally display the plot
    # plt.show()

def main():
    """Main execution function"""
    print("=== BEA GDP Data Analysis Example ===\n")

    # Fetch data
    df = get_gdp_data()
    print(f"Retrieved {len(df)} data points")

    # Analyze
    gdp = analyze_gdp(df)

    # Visualize
    visualize_gdp(gdp)

    # Save to CSV
    output_file = 'gdp_data.csv'
    gdp.to_csv(output_file, index=False)
    print(f"\n=== Data saved to '{output_file}' ===")

if __name__ == "__main__":
    main()
