#!/usr/bin/env python3
"""
BEA Economic Forecasting
Simple forecasting models for economic indicators
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class EconomicForecaster:
    """Economic forecasting using BEA data"""

    def __init__(self, data_path='../bea_data'):
        self.data_path = Path(data_path)

    def load_table(self, table_id, frequency='Q'):
        """Load NIPA table"""
        freq_dir = 'annual' if frequency == 'A' else 'quarterly' if frequency == 'Q' else 'monthly'
        file_path = self.data_path / 'national' / 'nipa' / freq_dir / f'{table_id}_all_years_{frequency}.parquet'
        if file_path.exists():
            return pd.read_parquet(file_path)
        return None

    def prepare_gdp_timeseries(self, years_back=20):
        """Prepare GDP time series for analysis"""
        df = self.load_table('T10105', 'Q')
        if df is None:
            return None

        # Get GDP (line 1)
        gdp = df[df['LineNumber'] == 1].copy()
        gdp = gdp[['TimePeriod', 'DataValue']].copy()
        gdp.columns = ['Period', 'GDP']
        gdp['GDP'] = pd.to_numeric(gdp['GDP'], errors='coerce')

        # Sort by period
        gdp = gdp.sort_values('Period')

        # Filter recent years
        if len(gdp) > years_back * 4:
            gdp = gdp.tail(years_back * 4)

        # Create numeric time index
        gdp['Time_Index'] = range(len(gdp))

        return gdp

    def moving_average_forecast(self, periods=4, forecast_periods=4):
        """Simple moving average forecast"""
        gdp = self.prepare_gdp_timeseries()
        if gdp is None or len(gdp) < periods:
            return None

        # Calculate moving average
        gdp['MA'] = gdp['GDP'].rolling(window=periods).mean()

        # Forecast using last MA value
        last_ma = gdp['MA'].iloc[-1]
        forecasts = [last_ma] * forecast_periods

        return {
            'historical': gdp,
            'forecast': forecasts,
            'method': f'{periods}-period Moving Average'
        }

    def exponential_smoothing(self, alpha=0.3, forecast_periods=4):
        """Exponential smoothing forecast"""
        gdp = self.prepare_gdp_timeseries()
        if gdp is None:
            return None

        # Simple exponential smoothing
        gdp['EWM'] = gdp['GDP'].ewm(alpha=alpha, adjust=False).mean()

        # Forecast (uses last smoothed value)
        last_smooth = gdp['EWM'].iloc[-1]
        forecasts = [last_smooth] * forecast_periods

        return {
            'historical': gdp,
            'forecast': forecasts,
            'method': f'Exponential Smoothing (α={alpha})'
        }

    def linear_trend_forecast(self, forecast_periods=4):
        """Linear trend forecast"""
        gdp = self.prepare_gdp_timeseries()
        if gdp is None:
            return None

        # Fit linear trend
        X = gdp['Time_Index'].values
        y = gdp['GDP'].values

        # Simple linear regression
        n = len(X)
        x_mean = X.mean()
        y_mean = y.mean()

        slope = np.sum((X - x_mean) * (y - y_mean)) / np.sum((X - x_mean)**2)
        intercept = y_mean - slope * x_mean

        # Generate forecasts
        last_time = X[-1]
        forecast_times = np.arange(last_time + 1, last_time + 1 + forecast_periods)
        forecasts = slope * forecast_times + intercept

        # Add trend line to historical
        gdp['Trend'] = slope * X + intercept

        return {
            'historical': gdp,
            'forecast': forecasts.tolist(),
            'method': 'Linear Trend',
            'slope': slope,
            'intercept': intercept
        }

    def plot_forecast(self, forecast_result, output_file='gdp_forecast.png'):
        """Plot forecast results"""
        if forecast_result is None:
            return

        historical = forecast_result['historical']
        forecast = forecast_result['forecast']
        method = forecast_result['method']

        fig, ax = plt.subplots(figsize=(14, 7))

        # Plot historical
        ax.plot(historical['Time_Index'], historical['GDP'],
                label='Historical GDP', linewidth=2, color='#1f77b4')

        # Plot trend if available
        if 'Trend' in historical.columns:
            ax.plot(historical['Time_Index'], historical['Trend'],
                    label='Trend Line', linewidth=1.5, linestyle='--', color='#ff7f0e')

        # Plot forecast
        last_time = historical['Time_Index'].iloc[-1]
        forecast_times = np.arange(last_time + 1, last_time + 1 + len(forecast))
        ax.plot(forecast_times, forecast,
                label='Forecast', linewidth=2, linestyle='--',
                color='#2ca02c', marker='o')

        # Connect historical to forecast
        ax.plot([last_time, forecast_times[0]],
                [historical['GDP'].iloc[-1], forecast[0]],
                linewidth=2, linestyle='--', color='#2ca02c')

        ax.set_xlabel('Time Period (Quarters)', fontsize=12)
        ax.set_ylabel('GDP (Billions $)', fontsize=12)
        ax.set_title(f'GDP Forecast - {method}', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_file}")
        plt.close()

    def compare_forecasts(self, forecast_periods=4, output_file='forecast_comparison.png'):
        """Compare multiple forecasting methods"""
        # Generate forecasts
        ma_result = self.moving_average_forecast(periods=4, forecast_periods=forecast_periods)
        exp_result = self.exponential_smoothing(alpha=0.3, forecast_periods=forecast_periods)
        trend_result = self.linear_trend_forecast(forecast_periods=forecast_periods)

        if ma_result is None:
            print("Unable to generate forecasts")
            return

        fig, ax = plt.subplots(figsize=(14, 7))

        # Historical data (from any result, they're the same)
        historical = ma_result['historical']
        ax.plot(historical['Time_Index'], historical['GDP'],
                label='Historical GDP', linewidth=2.5, color='black')

        # Forecast times
        last_time = historical['Time_Index'].iloc[-1]
        forecast_times = np.arange(last_time + 1, last_time + 1 + forecast_periods)

        # Plot each forecast
        colors = ['#2ca02c', '#ff7f0e', '#9467bd']
        methods = [
            ('Moving Average', ma_result['forecast']),
            ('Exponential Smoothing', exp_result['forecast']),
            ('Linear Trend', trend_result['forecast'])
        ]

        for (method, forecast), color in zip(methods, colors):
            ax.plot(forecast_times, forecast,
                    label=f'{method} Forecast', linewidth=2,
                    linestyle='--', marker='o', color=color)

            # Connect to historical
            ax.plot([last_time, forecast_times[0]],
                    [historical['GDP'].iloc[-1], forecast[0]],
                    linewidth=2, linestyle='--', color=color, alpha=0.5)

        ax.set_xlabel('Time Period (Quarters)', fontsize=12)
        ax.set_ylabel('GDP (Billions $)', fontsize=12)
        ax.set_title('GDP Forecast Comparison', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_file}")
        plt.close()

    def generate_forecast_report(self, forecast_periods=4):
        """Generate comprehensive forecast report"""
        print("=" * 80)
        print("ECONOMIC FORECAST REPORT")
        print("=" * 80)
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Forecast Horizon: {forecast_periods} quarters")
        print()

        # Generate forecasts
        ma_result = self.moving_average_forecast(periods=4, forecast_periods=forecast_periods)
        exp_result = self.exponential_smoothing(alpha=0.3, forecast_periods=forecast_periods)
        trend_result = self.linear_trend_forecast(forecast_periods=forecast_periods)

        if ma_result is None:
            print("Unable to generate forecasts")
            return

        # Current GDP
        current_gdp = ma_result['historical']['GDP'].iloc[-1]
        current_period = ma_result['historical']['Period'].iloc[-1]

        print(f"Current GDP ({current_period}): ${current_gdp/1_000_000:.2f} trillion")
        print()

        # Print forecasts
        print("-" * 80)
        print("FORECAST RESULTS")
        print("-" * 80)
        print()

        for q in range(forecast_periods):
            print(f"Quarter +{q+1}:")
            print(f"  Moving Average:        ${ma_result['forecast'][q]/1_000_000:.2f}T")
            print(f"  Exponential Smoothing: ${exp_result['forecast'][q]/1_000_000:.2f}T")
            print(f"  Linear Trend:          ${trend_result['forecast'][q]/1_000_000:.2f}T")

            # Average of all methods
            avg_forecast = np.mean([
                ma_result['forecast'][q],
                exp_result['forecast'][q],
                trend_result['forecast'][q]
            ])
            print(f"  Consensus (Average):   ${avg_forecast/1_000_000:.2f}T")
            print()

        # Growth projections
        print("-" * 80)
        print("GROWTH PROJECTIONS")
        print("-" * 80)
        print()

        for method_name, result in [
            ('Moving Average', ma_result),
            ('Exponential Smoothing', exp_result),
            ('Linear Trend', trend_result)
        ]:
            final_forecast = result['forecast'][-1]
            total_growth = ((final_forecast - current_gdp) / current_gdp) * 100
            annualized_growth = (((final_forecast / current_gdp) ** (4/forecast_periods)) - 1) * 100

            print(f"{method_name}:")
            print(f"  Total Growth ({forecast_periods}Q): {total_growth:.2f}%")
            print(f"  Annualized Growth:      {annualized_growth:.2f}%")
            print()

        print("=" * 80)
        print("Note: These are simple statistical forecasts and should not be used")
        print("for investment or policy decisions. Consult professional economists")
        print("for detailed economic forecasts.")
        print("=" * 80)

def main():
    """Run forecasting analysis"""
    print("Generating economic forecasts...\n")

    forecaster = EconomicForecaster()

    # Create output directory
    Path('visualizations').mkdir(exist_ok=True)

    # Generate individual forecast plots
    print("Creating forecast visualizations...")
    trend_result = forecaster.linear_trend_forecast(forecast_periods=4)
    forecaster.plot_forecast(trend_result, 'visualizations/gdp_forecast_trend.png')

    # Compare all methods
    forecaster.compare_forecasts(forecast_periods=4, output_file='visualizations/forecast_comparison.png')

    # Generate report
    print("\n")
    forecaster.generate_forecast_report(forecast_periods=4)

if __name__ == "__main__":
    main()
