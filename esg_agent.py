import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings('ignore')

class ESGAgent:
    def __init__(self, data_file):
        self.data_file = data_file
        self.data = None
        self.analysis_results = {}
        self.reduction_suggestions = []
        self.gri_report_path = "gri_emissions_report.md"

    def load_data(self):
        """Load company emissions data from CSV or Excel file."""
        if self.data_file.endswith('.csv'):
            self.data = pd.read_csv(self.data_file)
        elif self.data_file.endswith('.xlsx'):
            self.data = pd.read_excel(self.data_file)
        else:
            raise ValueError("Unsupported file format. Use CSV or Excel.")

        # Standardize column names (assuming common variations)
        column_mapping = {
            'company': 'Company',
            'emission_type': 'Emission_Type',
            'emission_value': 'Emission_Value',
            'year': 'Year',
            'scope': 'Scope'
        }
        self.data.rename(columns=column_mapping, inplace=True)

        # Ensure required columns exist
        required_cols = ['Company', 'Emission_Type', 'Emission_Value', 'Year']
        if not all(col in self.data.columns for col in required_cols):
            raise ValueError(f"Data must contain columns: {required_cols}")

    def analyze_emissions(self):
        """Analyze carbon emissions data."""
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")

        # Calculate total emissions by year
        yearly_totals = self.data.groupby('Year')['Emission_Value'].sum()

        # Calculate emissions by type
        type_totals = self.data.groupby('Emission_Type')['Emission_Value'].sum()

        # Calculate emissions by scope (if available)
        scope_totals = {}
        if 'Scope' in self.data.columns:
            scope_totals = self.data.groupby('Scope')['Emission_Value'].sum()

        # Calculate year-over-year change
        if len(yearly_totals) > 1:
            yoy_change = yearly_totals.pct_change().dropna() * 100
        else:
            yoy_change = pd.Series()

        self.analysis_results = {
            'yearly_totals': yearly_totals.to_dict(),
            'type_totals': type_totals.to_dict(),
            'scope_totals': scope_totals,
            'yoy_change': yoy_change.to_dict()
        }

        return self.analysis_results

    def suggest_reductions(self):
        """Generate reduction suggestions based on analysis."""
        if not self.analysis_results:
            raise ValueError("Analysis not performed. Call analyze_emissions() first.")

        suggestions = []

        # Suggestion based on emission types
        type_totals = self.analysis_results['type_totals']
        if type_totals:
            max_type = max(type_totals, key=type_totals.get)
            if 'fugitive' in max_type.lower():
                suggestions.append("Reduce fugitive emissions through equipment maintenance and leak detection programs.")
            elif 'combustion' in max_type.lower():
                suggestions.append("Implement energy efficiency measures and transition to renewable energy sources.")

        # Suggestion based on year-over-year change
        yoy_change = self.analysis_results['yoy_change']
        if yoy_change:
            avg_change = np.mean(list(yoy_change.values()))
            if avg_change > 5:
                suggestions.append("Implement carbon reduction targets and monitor progress quarterly.")
            elif avg_change < -5:
                suggestions.append("Maintain current reduction strategies and explore additional opportunities.")

        # General suggestions
        suggestions.extend([
            "Conduct a comprehensive carbon footprint assessment.",
            "Set science-based targets aligned with 1.5°C pathway.",
            "Invest in renewable energy and energy efficiency projects.",
            "Implement employee training on sustainability practices.",
            "Engage suppliers in emissions reduction initiatives."
        ])

        self.reduction_suggestions = suggestions
        return self.reduction_suggestions

    def create_visualizations(self, save_path="emissions_charts.png"):
        """Create visualizations for emissions data."""
        if not self.analysis_results:
            raise ValueError("Analysis not performed. Call analyze_emissions() first.")

        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))

        # Chart 1: Yearly emissions trend
        years = list(self.analysis_results['yearly_totals'].keys())
        emissions = list(self.analysis_results['yearly_totals'].values())
        ax1.plot(years, emissions, marker='o', linewidth=2, markersize=8)
        ax1.set_title('Yearly Total Emissions Trend', fontweight='bold')
        ax1.set_xlabel('Year')
        ax1.set_ylabel('Emissions (metric tons CO2e)')
        ax1.grid(True, alpha=0.3)

        # Chart 2: Emissions by type
        types = list(self.analysis_results['type_totals'].keys())
        type_values = list(self.analysis_results['type_totals'].values())
        ax2.bar(types, type_values, color=['skyblue', 'lightgreen', 'coral', 'gold'])
        ax2.set_title('Emissions by Type', fontweight='bold')
        ax2.set_xlabel('Emission Type')
        ax2.set_ylabel('Emissions (metric tons CO2e)')
        ax2.tick_params(axis='x', rotation=45)

        # Chart 3: Scope breakdown (pie chart)
        if self.analysis_results['scope_totals']:
            scopes = list(self.analysis_results['scope_totals'].keys())
            scope_values = list(self.analysis_results['scope_totals'].values())
            ax3.pie(scope_values, labels=scopes, autopct='%1.1f%%', startangle=90)
            ax3.set_title('Emissions by GHG Scope', fontweight='bold')
        else:
            ax3.text(0.5, 0.5, 'No scope data available', ha='center', va='center', transform=ax3.transAxes)
            ax3.set_title('Emissions by GHG Scope', fontweight='bold')

        # Chart 4: Year-over-year change
        if self.analysis_results['yoy_change']:
            yoy_years = list(self.analysis_results['yoy_change'].keys())
            yoy_values = list(self.analysis_results['yoy_change'].values())
            colors = ['red' if x > 0 else 'green' for x in yoy_values]
            ax4.bar(yoy_years, yoy_values, color=colors)
            ax4.set_title('Year-over-Year Change (%)', fontweight='bold')
            ax4.set_xlabel('Year')
            ax4.set_ylabel('Change (%)')
            ax4.axhline(y=0, color='black', linewidth=0.8)
        else:
            ax4.text(0.5, 0.5, 'Insufficient data for YOY analysis', ha='center', va='center', transform=ax4.transAxes)
            ax4.set_title('Year-over-Year Change (%)', fontweight='bold')

        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        return save_path

    def benchmark_against_industry(self, industry="technology"):
        """Benchmark company emissions against industry averages."""
        if not self.analysis_results:
            raise ValueError("Analysis not performed. Call analyze_emissions() first.")

        # Industry average emissions per employee (example data - in reality would use real benchmarks)
        industry_averages = {
            "technology": 15.2,  # tons CO2e per employee
            "manufacturing": 25.8,
            "energy": 45.3,
            "finance": 8.7,
            "retail": 12.1
        }

        # Assume company size (in reality would be from data or user input)
        assumed_employees = 1000  # This should be configurable

        company_total = sum(self.analysis_results['yearly_totals'].values())
        company_avg = company_total / len(self.analysis_results['yearly_totals']) / assumed_employees

        industry_avg = industry_averages.get(industry.lower(), 20.0)

        benchmark_result = {
            'company_avg_per_employee': company_avg,
            'industry_avg_per_employee': industry_avg,
            'comparison': 'below' if company_avg < industry_avg else 'above',
            'difference_percent': ((company_avg - industry_avg) / industry_avg) * 100,
            'industry': industry
        }

        return benchmark_result

    def forecast_emissions(self, years_ahead=3):
        """Forecast future emissions using linear regression."""
        if not self.analysis_results:
            raise ValueError("Analysis not performed. Call analyze_emissions() first.")

        yearly_data = self.analysis_results['yearly_totals']
        if len(yearly_data) < 2:
            return {"error": "Insufficient data for forecasting (need at least 2 years)"}

        # Prepare data for regression
        years = np.array(list(yearly_data.keys())).reshape(-1, 1)
        emissions = np.array(list(yearly_data.values()))

        # Fit linear regression
        model = LinearRegression()
        model.fit(years, emissions)

        # Forecast future years
        last_year = max(yearly_data.keys())
        future_years = np.array(range(last_year + 1, last_year + 1 + years_ahead)).reshape(-1, 1)
        forecast_values = model.predict(future_years)

        # Calculate trend
        slope = model.coef_[0]
        trend = "increasing" if slope > 0 else "decreasing"

        forecast_result = {
            'forecast_years': [int(y[0]) for y in future_years],
            'forecast_emissions': [float(v) for v in forecast_values],
            'trend': trend,
            'annual_change_rate': slope,
            'r_squared': model.score(years, emissions)
        }

        return forecast_result

    def generate_gri_report(self):
        """Generate GRI-compliant emissions report in Markdown format."""
        if not self.analysis_results or not self.reduction_suggestions:
            raise ValueError("Analysis and suggestions not generated.")

        company = self.data['Company'].iloc[0] if 'Company' in self.data.columns else "Company"

        # Calculate scope totals
        scope1_data = self.data[self.data.get('Scope', '') == 'Scope 1'] if 'Scope' in self.data.columns else self.data
        scope1_total = scope1_data['Emission_Value'].sum() if not scope1_data.empty else 0

        scope2_data = self.data[self.data.get('Scope', '') == 'Scope 2'] if 'Scope' in self.data.columns else pd.DataFrame()
        scope2_total = scope2_data['Emission_Value'].sum() if not scope2_data.empty else 0

        scope3_data = self.data[self.data.get('Scope', '') == 'Scope 3'] if 'Scope' in self.data.columns else pd.DataFrame()
        scope3_total = scope3_data['Emission_Value'].sum() if not scope3_data.empty else 0

        # Generate markdown content
        report_content = f"""# GRI 305: Emissions 2023

## Organization
{company}

## 305-1: Direct (Scope 1) GHG emissions
Total Scope 1 emissions: {scope1_total:.2f} metric tons CO2e

## 305-2: Energy indirect (Scope 2) GHG emissions
Total Scope 2 emissions: {scope2_total:.2f} metric tons CO2e

## 305-3: Other indirect (Scope 3) GHG emissions
Total Scope 3 emissions: {scope3_total:.2f} metric tons CO2e

## Reduction Initiatives and Suggestions
"""

        for suggestion in self.reduction_suggestions:
            report_content += f"- {suggestion}\n"

        # Write to file
        with open(self.gri_report_path, 'w') as f:
            f.write(report_content)

        return self.gri_report_path

    def run_full_analysis(self, include_visualizations=True, include_benchmark=True, include_forecast=True, industry="technology"):
        """Run complete ESG analysis pipeline with advanced features."""
        self.load_data()
        self.analyze_emissions()
        self.suggest_reductions()
        report_path = self.generate_gri_report()

        results = {
            'analysis': self.analysis_results,
            'suggestions': self.reduction_suggestions,
            'report_path': report_path
        }

        if include_visualizations:
            try:
                chart_path = self.create_visualizations()
                results['chart_path'] = chart_path
            except Exception as e:
                results['chart_error'] = str(e)

        if include_benchmark:
            try:
                benchmark = self.benchmark_against_industry(industry)
                results['benchmark'] = benchmark
            except Exception as e:
                results['benchmark_error'] = str(e)

        if include_forecast:
            try:
                forecast = self.forecast_emissions()
                results['forecast'] = forecast
            except Exception as e:
                results['forecast_error'] = str(e)

        return results

if __name__ == "__main__":
    # Example usage with advanced features
    agent = ESGAgent("sample_emissions_data.csv")  # Replace with actual file
    try:
        results = agent.run_full_analysis(include_visualizations=True, include_benchmark=True, include_forecast=True, industry="technology")

        print("=== ESG Agent Analysis Complete ===")
        print(f"📊 Report generated: {results['report_path']}")

        if 'chart_path' in results:
            print(f"📈 Charts generated: {results['chart_path']}")

        print(f"🏭 Total yearly emissions: {results['analysis']['yearly_totals']}")
        print(f"💡 Reduction suggestions: {results['suggestions'][:3]}...")

        if 'benchmark' in results:
            bench = results['benchmark']
            print(f"📊 Industry Benchmark ({bench['industry']}):")
            print(f"   Company: {bench['company_avg_per_employee']:.2f} tons/employee")
            print(f"   Industry: {bench['industry_avg_per_employee']:.2f} tons/employee")
            print(f"   Status: {bench['comparison']} industry average ({bench['difference_percent']:+.1f}%)")
        if 'forecast' in results:
            fc = results['forecast']
            if 'error' not in fc:
                print(f"🔮 Emissions Forecast:")
                print(f"   Trend: {fc['trend']} ({fc['annual_change_rate']:.1f} tons/year)")
                print(f"   2024: {fc['forecast_emissions'][0]:.0f} tons")
                print(f"   2025: {fc['forecast_emissions'][1]:.0f} tons")
                print(f"   2026: {fc['forecast_emissions'][2]:.0f} tons")
            else:
                print(f"🔮 Forecast: {fc['error']}")

    except FileNotFoundError:
        print("Sample data file not found. Please provide a valid emissions data file.")
    except Exception as e:
        print(f"Error: {e}")
