#!/usr/bin/env python3
"""
BEA Economic Analysis Models
Comprehensive analysis tools for BEA data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

class BEAAnalyzer:
    """Comprehensive BEA data analyzer"""

    def __init__(self, data_path='../bea_data'):
        self.data_path = Path(data_path)
        self.cache = {}

    def load_nipa_table(self, table_id, frequency='A'):
        """Load a NIPA table"""
        cache_key = f"NIPA_{table_id}_{frequency}"

        if cache_key in self.cache:
            return self.cache[cache_key]

        freq_dir = 'annual' if frequency == 'A' else 'quarterly' if frequency == 'Q' else 'monthly'
        file_path = self.data_path / 'national' / 'nipa' / freq_dir / f'{table_id}_all_years_{frequency}.parquet'

        if file_path.exists():
            df = pd.read_parquet(file_path)
            self.cache[cache_key] = df
            return df
        else:
            print(f"Table {table_id} not found at {file_path}")
            return None

    def get_gdp_components(self, frequency='A'):
        """Get GDP and major components"""
        # T10105 - GDP in current dollars
        df = self.load_nipa_table('T10105', frequency)

        if df is None:
            return None

        # Extract key components
        components = {
            1: 'GDP',
            2: 'Personal Consumption',
            8: 'Gross Private Investment',
            14: 'Net Exports',
            15: 'Government Spending'
        }

        result = pd.DataFrame()

        for line_num, name in components.items():
            data = df[df['LineNumber'] == line_num].copy()
            if len(data) > 0:
                data = data[['TimePeriod', 'DataValue']].copy()
                data.columns = ['Period', name]
                data['Period'] = data['Period'].astype(str)

                if result.empty:
                    result = data
                else:
                    result = result.merge(data, on='Period', how='outer')

        result = result.sort_values('Period')
        return result

    def calculate_gdp_growth(self, frequency='A'):
        """Calculate GDP growth rates"""
        # Use T10101 which has percent change
        df = self.load_nipa_table('T10101', frequency)

        if df is None:
            return None

        # Line 1 is GDP growth
        gdp_growth = df[df['LineNumber'] == 1].copy()
        gdp_growth = gdp_growth[['TimePeriod', 'DataValue']].copy()
        gdp_growth.columns = ['Period', 'GDP_Growth_Rate']

        return gdp_growth.sort_values('Period')

    def calculate_recession_indicators(self):
        """Identify recession periods using GDP data"""
        growth = self.calculate_gdp_growth('Q')

        if growth is None:
            return None

        growth = growth.copy()
        growth['GDP_Growth_Rate'] = pd.to_numeric(growth['GDP_Growth_Rate'], errors='coerce')

        # Two consecutive quarters of negative growth = recession
        growth['Negative'] = growth['GDP_Growth_Rate'] < 0
        growth['Recession'] = (growth['Negative']) & (growth['Negative'].shift(1))

        return growth

    def analyze_consumption_trends(self):
        """Analyze personal consumption trends"""
        # T20305 - Personal income and outlays
        df = self.load_nipa_table('T20305', 'Q')

        if df is None:
            return None

        # Extract key lines
        components = {
            1: 'Personal Income',
            8: 'Disposable Income',
            9: 'Personal Consumption',
            22: 'Personal Saving'
        }

        result = pd.DataFrame()

        for line_num, name in components.items():
            data = df[df['LineNumber'] == line_num].copy()
            if len(data) > 0:
                data = data[['TimePeriod', 'DataValue']].copy()
                data.columns = ['Period', name]

                if result.empty:
                    result = data
                else:
                    result = result.merge(data, on='Period', how='outer')

        # Calculate savings rate
        if 'Personal Saving' in result.columns and 'Disposable Income' in result.columns:
            result['Savings_Rate'] = (result['Personal Saving'] / result['Disposable Income']) * 100

        return result.sort_values('Period')

    def plot_gdp_historical(self, start_year=1929, output_file='gdp_historical.png'):
        """Plot historical GDP"""
        gdp = self.get_gdp_components('A')

        if gdp is None:
            print("GDP data not available")
            return

        gdp = gdp[gdp['Period'] >= str(start_year)].copy()

        # Convert to numeric
        for col in gdp.columns:
            if col != 'Period':
                gdp[col] = pd.to_numeric(gdp[col], errors='coerce')

        # Convert to trillions
        for col in gdp.columns:
            if col != 'Period':
                gdp[col] = gdp[col] / 1_000_000

        fig, ax = plt.subplots(figsize=(14, 7))

        ax.plot(gdp['Period'], gdp['GDP'], linewidth=2.5, label='GDP', color='#1f77b4')
        ax.fill_between(gdp['Period'], 0, gdp['GDP'], alpha=0.3, color='#1f77b4')

        ax.set_xlabel('Year', fontsize=12)
        ax.set_ylabel('Trillions of Dollars', fontsize=12)
        ax.set_title(f'U.S. Gross Domestic Product ({start_year}-2024)', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        # Rotate x-axis labels
        plt.xticks(rotation=45, ha='right')

        # Only show every 5th year on x-axis
        ticks = ax.get_xticks()
        ax.set_xticks(ticks[::5])

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_file}")
        plt.close()

    def plot_gdp_components(self, start_year=2000, output_file='gdp_components.png'):
        """Plot GDP components over time"""
        gdp = self.get_gdp_components('A')

        if gdp is None:
            return

        gdp = gdp[gdp['Period'] >= str(start_year)].copy()

        # Convert to numeric and trillions
        for col in gdp.columns:
            if col != 'Period':
                gdp[col] = pd.to_numeric(gdp[col], errors='coerce') / 1_000_000

        fig, ax = plt.subplots(figsize=(14, 7))

        # Plot each component
        if 'Personal Consumption' in gdp.columns:
            ax.plot(gdp['Period'], gdp['Personal Consumption'], label='Personal Consumption', linewidth=2)
        if 'Gross Private Investment' in gdp.columns:
            ax.plot(gdp['Period'], gdp['Gross Private Investment'], label='Investment', linewidth=2)
        if 'Government Spending' in gdp.columns:
            ax.plot(gdp['Period'], gdp['Government Spending'], label='Government', linewidth=2)
        if 'Net Exports' in gdp.columns:
            ax.plot(gdp['Period'], gdp['Net Exports'], label='Net Exports', linewidth=2)

        ax.set_xlabel('Year', fontsize=12)
        ax.set_ylabel('Trillions of Dollars', fontsize=12)
        ax.set_title(f'GDP Components ({start_year}-2024)', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_file}")
        plt.close()

    def plot_growth_rates(self, start_year=2000, output_file='gdp_growth_rates.png'):
        """Plot GDP growth rates with recession shading"""
        growth = self.calculate_gdp_growth('Q')

        if growth is None:
            return

        growth = growth.copy()
        growth['GDP_Growth_Rate'] = pd.to_numeric(growth['GDP_Growth_Rate'], errors='coerce')

        # Filter by year
        growth = growth[growth['Period'] >= str(start_year)].copy()

        fig, ax = plt.subplots(figsize=(14, 7))

        # Plot growth rate
        ax.plot(growth['Period'], growth['GDP_Growth_Rate'], linewidth=2, color='#2ca02c')
        ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)

        # Shade negative growth periods
        ax.fill_between(growth['Period'], 0, growth['GDP_Growth_Rate'],
                        where=growth['GDP_Growth_Rate'] < 0,
                        color='red', alpha=0.3, label='Negative Growth')

        ax.fill_between(growth['Period'], 0, growth['GDP_Growth_Rate'],
                        where=growth['GDP_Growth_Rate'] >= 0,
                        color='green', alpha=0.2, label='Positive Growth')

        ax.set_xlabel('Quarter', fontsize=12)
        ax.set_ylabel('Growth Rate (%)', fontsize=12)
        ax.set_title(f'U.S. GDP Growth Rate ({start_year}-2024)', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.xticks(rotation=45, ha='right')

        # Only show every 8th quarter
        ticks = ax.get_xticks()
        ax.set_xticks(ticks[::8])

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_file}")
        plt.close()

    def plot_savings_rate(self, output_file='savings_rate.png'):
        """Plot personal savings rate"""
        consumption = self.analyze_consumption_trends()

        if consumption is None or 'Savings_Rate' not in consumption.columns:
            print("Savings data not available")
            return

        consumption = consumption.copy()
        consumption['Savings_Rate'] = pd.to_numeric(consumption['Savings_Rate'], errors='coerce')

        fig, ax = plt.subplots(figsize=(14, 7))

        ax.plot(consumption['Period'], consumption['Savings_Rate'], linewidth=2, color='#ff7f0e')
        ax.fill_between(consumption['Period'], 0, consumption['Savings_Rate'], alpha=0.3, color='#ff7f0e')

        ax.set_xlabel('Quarter', fontsize=12)
        ax.set_ylabel('Savings Rate (%)', fontsize=12)
        ax.set_title('U.S. Personal Savings Rate', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)

        plt.xticks(rotation=45, ha='right')

        # Only show every 8th quarter
        ticks = ax.get_xticks()
        ax.set_xticks(ticks[::8])

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_file}")
        plt.close()

    def generate_economic_report(self, output_file='economic_report.txt'):
        """Generate comprehensive economic report"""
        report = []
        report.append("=" * 80)
        report.append("U.S. ECONOMIC ANALYSIS REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # GDP Analysis
        report.append("-" * 80)
        report.append("GDP ANALYSIS")
        report.append("-" * 80)

        gdp = self.get_gdp_components('A')
        if gdp is not None and len(gdp) > 0:
            gdp = gdp.copy()
            for col in gdp.columns:
                if col != 'Period':
                    gdp[col] = pd.to_numeric(gdp[col], errors='coerce')

            latest = gdp.iloc[-1]
            previous = gdp.iloc[-2] if len(gdp) > 1 else None

            report.append(f"\nLatest Annual Data ({latest['Period']}):")
            if 'GDP' in latest:
                gdp_val = latest['GDP'] / 1_000_000
                report.append(f"  GDP: ${gdp_val:.2f} trillion")

                if previous is not None and 'GDP' in previous:
                    prev_gdp = previous['GDP'] / 1_000_000
                    growth = ((gdp_val - prev_gdp) / prev_gdp) * 100
                    report.append(f"  YoY Growth: {growth:.2f}%")

            if 'Personal Consumption' in latest:
                pce_val = latest['Personal Consumption'] / 1_000_000
                pce_pct = (latest['Personal Consumption'] / latest['GDP']) * 100 if 'GDP' in latest else 0
                report.append(f"  Personal Consumption: ${pce_val:.2f}T ({pce_pct:.1f}% of GDP)")

        # Growth Rate Analysis
        report.append("")
        report.append("-" * 80)
        report.append("GROWTH RATE ANALYSIS")
        report.append("-" * 80)

        growth = self.calculate_gdp_growth('Q')
        if growth is not None and len(growth) > 0:
            growth = growth.copy()
            growth['GDP_Growth_Rate'] = pd.to_numeric(growth['GDP_Growth_Rate'], errors='coerce')

            recent = growth.tail(4)
            report.append(f"\nRecent Quarterly Growth Rates:")
            for _, row in recent.iterrows():
                report.append(f"  {row['Period']}: {row['GDP_Growth_Rate']:.2f}%")

            avg_growth = growth.tail(12)['GDP_Growth_Rate'].mean()
            report.append(f"\n3-Year Average Growth Rate: {avg_growth:.2f}%")

        # Consumption Analysis
        report.append("")
        report.append("-" * 80)
        report.append("CONSUMPTION & SAVINGS ANALYSIS")
        report.append("-" * 80)

        consumption = self.analyze_consumption_trends()
        if consumption is not None and len(consumption) > 0:
            consumption = consumption.copy()
            for col in consumption.columns:
                if col != 'Period':
                    consumption[col] = pd.to_numeric(consumption[col], errors='coerce')

            latest = consumption.iloc[-1]
            report.append(f"\nLatest Quarterly Data ({latest['Period']}):")

            if 'Savings_Rate' in latest:
                report.append(f"  Personal Savings Rate: {latest['Savings_Rate']:.2f}%")

            if 'Disposable Income' in latest:
                di_val = latest['Disposable Income'] / 1_000_000
                report.append(f"  Disposable Income: ${di_val:.2f}T")

        report.append("")
        report.append("=" * 80)

        # Save report
        report_text = "\n".join(report)
        with open(output_file, 'w') as f:
            f.write(report_text)

        print(report_text)
        print(f"\n✓ Report saved: {output_file}")

        return report_text

def main():
    """Run comprehensive economic analysis"""
    print("=" * 80)
    print("BEA ECONOMIC ANALYSIS")
    print("=" * 80)
    print()

    analyzer = BEAAnalyzer()

    # Generate visualizations
    print("Generating visualizations...")
    analyzer.plot_gdp_historical(start_year=1960, output_file='visualizations/gdp_historical.png')
    analyzer.plot_gdp_components(start_year=2000, output_file='visualizations/gdp_components.png')
    analyzer.plot_growth_rates(start_year=2000, output_file='visualizations/growth_rates.png')
    analyzer.plot_savings_rate(output_file='visualizations/savings_rate.png')

    # Generate report
    print("\nGenerating economic report...")
    analyzer.generate_economic_report(output_file='reports/economic_report.txt')

    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    print("\nFiles created:")
    print("  - visualizations/gdp_historical.png")
    print("  - visualizations/gdp_components.png")
    print("  - visualizations/growth_rates.png")
    print("  - visualizations/savings_rate.png")
    print("  - reports/economic_report.txt")

if __name__ == "__main__":
    # Create output directories
    Path('visualizations').mkdir(exist_ok=True)
    Path('reports').mkdir(exist_ok=True)

    main()
