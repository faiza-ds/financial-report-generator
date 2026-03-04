# Usage Examples

## Basic Usage

from src.financial_report_generator import (
    FinancialDataProcessor,
    FinancialAnalyzer,
    PDFReportGenerator
)

# Load data
processor = FinancialDataProcessor('financial_data.csv')
processor.load_data()
processor.validate_data()
processor.clean_data()
df = processor.get_data()

# Analyze
analyzer = FinancialAnalyzer(df)
analysis = analyzer.analyze()

# Generate report
generator = PDFReportGenerator('report.pdf')
generator.generate(analysis)

## Using Custom Data

# With your own CSV
processor = FinancialDataProcessor('my_accounting_data.csv')
processor.load_data()
processor.validate_data()
processor.clean_data()
df = processor.get_data()

analyzer = FinancialAnalyzer(df)
analysis = analyzer.analyze()

# Custom output filename
generator = PDFReportGenerator('my_custom_report.pdf')
generator.generate(analysis)

## Accessing Analysis Results

analyzer = FinancialAnalyzer(df)
analysis = analyzer.analyze()

# Get individual metrics
print(f"Revenue: ${analysis['revenue']['total']}")
print(f"Expenses: ${analysis['expenses']['total']}")
print(f"Net Income: ${analysis['net_income']}")
print(f"Profit Margin: {analysis['profit_margin']}%")

# Monthly breakdown
for month in analysis['monthly_breakdown']:
    print(f"{month['period']}: {month['net']}")