#!/usr/bin/env python3
"""
BEA Quick Economic Dashboard
Fast overview of key economic indicators
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

class QuickDashboard:
    """Quick economic indicators dashboard"""

    def __init__(self, data_path='../bea_data'):
        self.data_path = Path(data_path)

    def load_table(self, table_id, frequency='A'):
        """Load NIPA table"""
        freq_dir = 'annual' if frequency == 'A' else 'quarterly' if frequency == 'Q' else 'monthly'
        file_path = self.data_path / 'national' / 'nipa' / freq_dir / f'{table_id}_all_years_{frequency}.parquet'
        if file_path.exists():
            return pd.read_parquet(file_path)
        return None

    def get_latest_gdp(self):
        """Get latest GDP data"""
        df = self.load_table('T10105', 'Q')
        if df is None:
            return None

        # GDP is line 1
        gdp = df[df['LineNumber'] == 1].copy()
        gdp = gdp.sort_values('TimePeriod', ascending=False)

        if len(gdp) > 0:
            latest = gdp.iloc[0]
            return {
                'period': latest['TimePeriod'],
                'value': float(latest['DataValue']) / 1_000_000,  # Convert to trillions
                'unit': 'Trillions'
            }
        return None

    def get_latest_growth(self):
        """Get latest GDP growth rate"""
        df = self.load_table('T10101', 'Q')
        if df is None:
            return None

        growth = df[df['LineNumber'] == 1].copy()
        growth = growth.sort_values('TimePeriod', ascending=False)

        if len(growth) > 0:
            latest = growth.iloc[0]
            return {
                'period': latest['TimePeriod'],
                'value': float(latest['DataValue']),
                'unit': 'Percent'
            }
        return None

    def get_consumption_share(self):
        """Get personal consumption as % of GDP"""
        df = self.load_table('T10105', 'Q')
        if df is None:
            return None

        df = df.sort_values('TimePeriod', ascending=False)
        latest_period = df.iloc[0]['TimePeriod']

        period_data = df[df['TimePeriod'] == latest_period]

        gdp_val = period_data[period_data['LineNumber'] == 1]['DataValue'].values
        pce_val = period_data[period_data['LineNumber'] == 2]['DataValue'].values

        if len(gdp_val) > 0 and len(pce_val) > 0:
            pce_share = (float(pce_val[0]) / float(gdp_val[0])) * 100
            return {
                'period': latest_period,
                'value': pce_share,
                'unit': 'Percent of GDP'
            }
        return None

    def get_historical_comparison(self, years_back=5):
        """Compare current GDP to historical average"""
        df = self.load_table('T10101', 'Q')  # Growth rates
        if df is None:
            return None

        growth = df[df['LineNumber'] == 1].copy()
        growth['DataValue'] = pd.to_numeric(growth['DataValue'], errors='coerce')
        growth = growth.sort_values('TimePeriod', ascending=False)

        if len(growth) > years_back * 4:
            recent = growth.head(years_back * 4)
            avg_growth = recent['DataValue'].mean()

            return {
                'period': f'Last {years_back} years',
                'value': avg_growth,
                'unit': 'Average % Growth'
            }
        return None

    def print_dashboard(self):
        """Print formatted dashboard"""
        print("=" * 80)
        print("U.S. ECONOMIC DASHBOARD")
        print("=" * 80)
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        print()

        # GDP
        gdp = self.get_latest_gdp()
        if gdp:
            print(f"📊 GROSS DOMESTIC PRODUCT")
            print(f"   Latest ({gdp['period']}): ${gdp['value']:.2f} {gdp['unit']}")
            print()

        # Growth
        growth = self.get_latest_growth()
        if growth:
            emoji = "📈" if growth['value'] >= 0 else "📉"
            print(f"{emoji} GDP GROWTH RATE")
            print(f"   Latest ({growth['period']}): {growth['value']:.2f}%")
            print()

        # Historical average
        hist = self.get_historical_comparison(5)
        if hist:
            print(f"📅 HISTORICAL AVERAGE")
            print(f"   {hist['period']}: {hist['value']:.2f}%")
            print()

        # Consumption
        consumption = self.get_consumption_share()
        if consumption:
            print(f"🛒 PERSONAL CONSUMPTION")
            print(f"   Share of GDP ({consumption['period']}): {consumption['value']:.1f}%")
            print()

        # Data source info
        print("=" * 80)
        print("Data Source: Bureau of Economic Analysis (BEA)")
        print("Dataset: National Income and Product Accounts (NIPA)")
        print("=" * 80)

    def export_summary(self, output_file='dashboard_summary.json'):
        """Export dashboard data to JSON"""
        import json

        summary = {
            'generated': datetime.now().isoformat(),
            'gdp': self.get_latest_gdp(),
            'growth': self.get_latest_growth(),
            'consumption_share': self.get_consumption_share(),
            'historical_avg': self.get_historical_comparison(5)
        }

        with open(output_file, 'w') as f:
            json.dump(summary, f, indent=2)

        print(f"✓ Summary exported to: {output_file}")

def main():
    dashboard = QuickDashboard()
    dashboard.print_dashboard()
    dashboard.export_summary()

if __name__ == "__main__":
    main()
