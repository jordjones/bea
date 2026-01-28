"""
Example: Analyze state-level personal income data using the BEA API

This script demonstrates how to:
1. Fetch regional (state) data
2. Compare states
3. Analyze trends
4. Create comparative visualizations
"""

import beaapi
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()
API_KEY = os.getenv('BEA_API_KEY')

if not API_KEY:
    print("Error: BEA_API_KEY not found in environment variables")
    exit(1)

def get_state_income(years='LAST10'):
    """
    Fetch state personal income data

    Args:
        years: 'LAST5', 'LAST10', 'ALL', or specific years

    Returns:
        pandas DataFrame with state income data
    """
    print(f"Fetching state personal income data...")

    data = beaapi.get_data(
        API_KEY,
        datasetname='RegionalIncome',
        TableName='CA1',       # Personal Income
        LineCode='1',          # Total personal income
        GeoFIPS='STATE',       # All states
        Year=years
    )

    df = pd.DataFrame(data)
    return df

def get_per_capita_income(years='LAST10'):
    """
    Fetch per capita personal income by state

    Args:
        years: 'LAST5', 'LAST10', 'ALL', or specific years

    Returns:
        pandas DataFrame with per capita income
    """
    print(f"Fetching per capita income data...")

    data = beaapi.get_data(
        API_KEY,
        datasetname='RegionalIncome',
        TableName='CA1',
        LineCode='3',          # Per capita personal income
        GeoFIPS='STATE',
        Year=years
    )

    df = pd.DataFrame(data)
    return df

def analyze_top_states(df, year=None, top_n=10):
    """
    Analyze and display top states by income

    Args:
        df: DataFrame with state income data
        year: Specific year to analyze (default: most recent)
        top_n: Number of top states to show
    """
    # Filter for specific year or get latest
    if year:
        year_data = df[df['TimePeriod'] == str(year)]
    else:
        latest_year = df['TimePeriod'].max()
        year_data = df[df['TimePeriod'] == latest_year]
        year = latest_year

    # Convert DataValue to numeric
    year_data = year_data.copy()
    year_data['DataValue'] = pd.to_numeric(year_data['DataValue'])

    # Sort and get top states
    top_states = year_data.nlargest(top_n, 'DataValue')

    print(f"\n=== Top {top_n} States by Per Capita Personal Income ({year}) ===")
    for idx, (_, row) in enumerate(top_states.iterrows(), 1):
        print(f"{idx:2d}. {row['GeoName']:20s} ${row['DataValue']:>8,.0f}")

    return top_states

def compare_states(df, states=['California', 'Texas', 'New York', 'Florida']):
    """
    Compare trends for specific states

    Args:
        df: DataFrame with state data
        states: List of state names to compare
    """
    # Filter for selected states
    state_data = df[df['GeoName'].isin(states)].copy()
    state_data['DataValue'] = pd.to_numeric(state_data['DataValue'])
    state_data = state_data.sort_values(['GeoName', 'TimePeriod'])

    print(f"\n=== Comparing States: {', '.join(states)} ===")

    # Create comparison plot
    fig, ax = plt.subplots(figsize=(14, 8))

    for state in states:
        state_subset = state_data[state_data['GeoName'] == state]
        ax.plot(state_subset['TimePeriod'],
                state_subset['DataValue'],
                marker='o', linewidth=2, label=state)

    ax.set_title('Per Capita Personal Income by State', fontsize=16, fontweight='bold')
    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Per Capita Income ($)', fontsize=12)
    ax.legend(loc='best', fontsize=10)
    ax.grid(True, alpha=0.3)

    # Rotate x-axis labels for better readability
    plt.xticks(rotation=45, ha='right')

    # Format y-axis as currency
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

    plt.tight_layout()
    plt.savefig('state_comparison.png', dpi=300, bbox_inches='tight')
    print("\n=== Chart saved as 'state_comparison.png' ===")

    return state_data

def calculate_growth_rates(df, start_year, end_year):
    """
    Calculate growth rates for all states between two years

    Args:
        df: DataFrame with state data
        start_year: Starting year
        end_year: Ending year

    Returns:
        DataFrame with growth rates
    """
    start_data = df[df['TimePeriod'] == str(start_year)].copy()
    end_data = df[df['TimePeriod'] == str(end_year)].copy()

    start_data['DataValue'] = pd.to_numeric(start_data['DataValue'])
    end_data['DataValue'] = pd.to_numeric(end_data['DataValue'])

    # Merge and calculate growth
    growth = pd.merge(
        start_data[['GeoName', 'DataValue']],
        end_data[['GeoName', 'DataValue']],
        on='GeoName',
        suffixes=('_start', '_end')
    )

    growth['Growth_Rate'] = ((growth['DataValue_end'] - growth['DataValue_start']) /
                             growth['DataValue_start'] * 100)

    growth = growth.sort_values('Growth_Rate', ascending=False)

    print(f"\n=== Fastest Growing States ({start_year}-{end_year}) ===")
    for idx, (_, row) in enumerate(growth.head(10).iterrows(), 1):
        print(f"{idx:2d}. {row['GeoName']:20s} {row['Growth_Rate']:>6.2f}%")

    print(f"\n=== Slowest Growing States ({start_year}-{end_year}) ===")
    for idx, (_, row) in enumerate(growth.tail(10).iterrows(), 1):
        print(f"{idx:2d}. {row['GeoName']:20s} {row['Growth_Rate']:>6.2f}%")

    return growth

def create_growth_map_data(growth_df, output_file='state_growth.csv'):
    """
    Export growth data for mapping

    Args:
        growth_df: DataFrame with growth rates
        output_file: Output CSV filename
    """
    # Export for use with mapping tools
    growth_df.to_csv(output_file, index=False)
    print(f"\n=== Growth data exported to '{output_file}' ===")
    print("This file can be imported into mapping tools like Tableau, Power BI, or Python mapping libraries")

def main():
    """Main execution function"""
    print("=== BEA Regional Income Analysis Example ===\n")

    # Fetch per capita income data
    df = get_per_capita_income()
    print(f"Retrieved {len(df)} data points")

    # Analyze top states for most recent year
    top_states = analyze_top_states(df, top_n=15)

    # Compare specific states over time
    compare_states(df, states=['California', 'Texas', 'New York', 'Florida', 'Illinois'])

    # Calculate growth rates
    available_years = sorted(df['TimePeriod'].unique())
    if len(available_years) >= 5:
        start_year = available_years[-6]  # 5 years ago
        end_year = available_years[-1]    # Most recent
        growth = calculate_growth_rates(df, start_year, end_year)

        # Export growth data
        create_growth_map_data(growth)

    # Save full dataset
    output_file = 'state_income_data.csv'
    df.to_csv(output_file, index=False)
    print(f"\n=== Full dataset saved to '{output_file}' ===")

if __name__ == "__main__":
    main()
