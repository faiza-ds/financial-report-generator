"""
Automated Financial Report Generator
=====================================
This script automates the process of:
1. Loading financial data from CSV
2. Cleaning and validating data
3. Generating summary statistics
4. Creating a professional PDF report

Author: Faiza Azam
Date: March 2026
"""

import pandas as pd
import numpy as np
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
import sys


class FinancialDataProcessor:
    """Handles loading, cleaning, and validating financial data."""
    
    def __init__(self, csv_file):
        """Initialize with CSV file path."""
        self.csv_file = csv_file
        self.df = None
        self.errors = []
    
    def load_data(self):
        """Load data from CSV file."""
        try:
            self.df = pd.read_csv(self.csv_file)
            print(f"✓ Successfully loaded {len(self.df)} records from {self.csv_file}")
            return True
        except FileNotFoundError:
            self.errors.append(f"File not found: {self.csv_file}")
            return False
        except Exception as e:
            self.errors.append(f"Error loading file: {str(e)}")
            return False
    
    def validate_data(self):
        """Validate data structure and required columns."""
        required_columns = ['Date', 'Category', 'Amount', 'Type', 'Description']
        missing_columns = [col for col in required_columns if col not in self.df.columns]
        
        if missing_columns:
            self.errors.append(f"Missing required columns: {', '.join(missing_columns)}")
            return False
        
        print(f"✓ Data validation passed - All required columns present")
        return True
    
    def clean_data(self):
        """Clean and transform data."""
        try:
            # Convert Date to datetime
            self.df['Date'] = pd.to_datetime(self.df['Date'])
            
            # Remove rows with missing critical values
            initial_rows = len(self.df)
            self.df = self.df.dropna(subset=['Date', 'Amount'])
            removed_rows = initial_rows - len(self.df)
            
            if removed_rows > 0:
                print(f"⚠ Removed {removed_rows} rows with missing data")
            
            # Ensure Amount is numeric
            self.df['Amount'] = pd.to_numeric(self.df['Amount'], errors='coerce')
            
            # Remove any rows where Amount conversion failed
            self.df = self.df.dropna(subset=['Amount'])
            
            # Sort by date
            self.df = self.df.sort_values('Date').reset_index(drop=True)
            
            print(f"✓ Data cleaning completed - {len(self.df)} valid records")
            return True
        except Exception as e:
            self.errors.append(f"Error during data cleaning: {str(e)}")
            return False
    
    def get_data(self):
        """Return cleaned dataframe."""
        return self.df


class FinancialAnalyzer:
    """Performs financial analysis and generates summary statistics."""
    
    def __init__(self, df):
        """Initialize with dataframe."""
        self.df = df
        self.analysis = {}
    
    def analyze(self):
        """Run all analysis calculations."""
        self.analysis['date_range'] = self._get_date_range()
        self.analysis['revenue'] = self._calculate_revenue()
        self.analysis['expenses'] = self._calculate_expenses()
        self.analysis['net_income'] = self._calculate_net_income()
        self.analysis['profit_margin'] = self._calculate_profit_margin()
        self.analysis['monthly_breakdown'] = self._get_monthly_breakdown()
        self.analysis['category_breakdown'] = self._get_category_breakdown()
        self.analysis['top_transactions'] = self._get_top_transactions()
        
        return self.analysis
    
    def _get_date_range(self):
        """Get date range of data."""
        return {
            'start': self.df['Date'].min(),
            'end': self.df['Date'].max(),
            'days': (self.df['Date'].max() - self.df['Date'].min()).days
        }
    
    def _calculate_revenue(self):
        """Calculate total revenue."""
        revenue_df = self.df[self.df['Type'] == 'Income']
        return {
            'total': revenue_df['Amount'].sum(),
            'count': len(revenue_df),
            'average': revenue_df['Amount'].mean()
        }
    
    def _calculate_expenses(self):
        """Calculate total expenses."""
        expenses_df = self.df[self.df['Type'] == 'Cost']
        return {
            'total': abs(expenses_df['Amount'].sum()),
            'count': len(expenses_df),
            'average': abs(expenses_df['Amount'].mean())
        }
    
    def _calculate_net_income(self):
        """Calculate net income."""
        return self.analysis['revenue']['total'] - self.analysis['expenses']['total']
    
    def _calculate_profit_margin(self):
        """Calculate profit margin percentage."""
        revenue = self.analysis['revenue']['total']
        if revenue == 0:
            return 0
        return (self._calculate_net_income() / revenue) * 100
    
    def _get_monthly_breakdown(self):
        """Get monthly revenue and expenses breakdown."""
        self.df['YearMonth'] = self.df['Date'].dt.to_period('M')
        
        monthly = self.df.groupby('YearMonth').apply(
            lambda x: {
                'revenue': x[x['Type'] == 'Income']['Amount'].sum(),
                'expenses': abs(x[x['Type'] == 'Cost']['Amount'].sum()),
            }
        ).to_dict()
        
        # Convert to list of dicts for easier reporting
        monthly_list = []
        for period, values in monthly.items():
            monthly_list.append({
                'period': str(period),
                'revenue': values['revenue'],
                'expenses': values['expenses'],
                'net': values['revenue'] - values['expenses']
            })
        
        return monthly_list
    
    def _get_category_breakdown(self):
        """Get breakdown by category."""
        category_breakdown = self.df.groupby('Category').agg({
            'Amount': ['sum', 'count', 'mean']
        }).round(2)
        
        result = []
        for category in category_breakdown.index:
            total = category_breakdown.loc[category, ('Amount', 'sum')]
            count = int(category_breakdown.loc[category, ('Amount', 'count')])
            avg = category_breakdown.loc[category, ('Amount', 'mean')]
            result.append({
                'category': category,
                'total': total,
                'count': count,
                'average': avg
            })
        
        return result
    
    def _get_top_transactions(self):
        """Get top 5 revenue and expense transactions."""
        revenue_df = self.df[self.df['Type'] == 'Income'].nlargest(5, 'Amount')
        expenses_df = self.df[self.df['Type'] == 'Cost'].nsmallest(5, 'Amount')
        
        return {
            'top_revenue': revenue_df[['Date', 'Category', 'Amount', 'Description']].values.tolist(),
            'top_expenses': expenses_df[['Date', 'Category', 'Amount', 'Description']].values.tolist()
        }


class PDFReportGenerator:
    """Generates professional PDF reports from analysis data."""
    
    def __init__(self, output_file='financial_report.pdf'):
        """Initialize with output filename."""
        self.output_file = output_file
        self.doc = SimpleDocTemplate(output_file, pagesize=letter)
        self.story = []
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1F4788'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2E5C8A'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
    
    def add_header(self, title, date_range):
        """Add report header with title and date range."""
        # Title
        title_para = Paragraph(title, self.styles['CustomTitle'])
        self.story.append(title_para)
        
        # Date range info
        date_text = f"Report Period: {date_range['start'].strftime('%B %d, %Y')} to {date_range['end'].strftime('%B %d, %Y')}"
        date_para = Paragraph(date_text, self.styles['Normal'])
        self.story.append(date_para)
        
        generated_text = f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        generated_para = Paragraph(generated_text, self.styles['Normal'])
        self.story.append(generated_para)
        
        self.story.append(Spacer(1, 0.3 * inch))
    
    def add_executive_summary(self, analysis):
        """Add executive summary with key metrics."""
        self.story.append(Paragraph("Executive Summary", self.styles['CustomHeading']))
        
        # Summary table
        summary_data = [
            ['Metric', 'Value'],
            ['Total Revenue', f"${analysis['revenue']['total']:,.2f}"],
            ['Total Expenses', f"${analysis['expenses']['total']:,.2f}"],
            ['Net Income', f"${analysis['net_income']:,.2f}"],
            ['Profit Margin', f"{analysis['profit_margin']:.1f}%"],
            ['Revenue Transactions', str(analysis['revenue']['count'])],
            ['Expense Transactions', str(analysis['expenses']['count'])],
        ]
        
        table = Table(summary_data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E5C8A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.2 * inch))
    
    def add_monthly_breakdown(self, monthly_data):
        """Add monthly financial breakdown."""
        self.story.append(Paragraph("Monthly Breakdown", self.styles['CustomHeading']))
        
        monthly_table_data = [
            ['Month', 'Revenue', 'Expenses', 'Net Income']
        ]
        
        for month in monthly_data:
            monthly_table_data.append([
                month['period'],
                f"${month['revenue']:,.2f}",
                f"${month['expenses']:,.2f}",
                f"${month['net']:,.2f}"
            ])
        
        table = Table(monthly_table_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E5C8A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.2 * inch))
    
    def add_category_breakdown(self, category_data):
        """Add category breakdown."""
        self.story.append(Paragraph("Category Analysis", self.styles['CustomHeading']))
        
        category_table_data = [
            ['Category', 'Total', 'Count', 'Average']
        ]
        
        for cat in category_data:
            category_table_data.append([
                cat['category'],
                f"${cat['total']:,.2f}",
                str(cat['count']),
                f"${cat['average']:,.2f}"
            ])
        
        table = Table(category_table_data, colWidths=[2*inch, 1.5*inch, 1*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E5C8A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.2 * inch))
    
    def add_top_transactions(self, top_trans):
        """Add top revenue and expense transactions."""
        self.story.append(PageBreak())
        self.story.append(Paragraph("Top Transactions", self.styles['CustomHeading']))
        
        # Top Revenue
        self.story.append(Paragraph("Top Revenue Transactions", self.styles['Heading3']))
        
        revenue_data = [
            ['Date', 'Category', 'Amount', 'Description']
        ]
        
        for trans in top_trans['top_revenue']:
            revenue_data.append([
                trans[0].strftime('%m/%d/%Y'),
                trans[1],
                f"${trans[2]:,.2f}",
                trans[3][:30]  # Truncate description
            ])
        
        table = Table(revenue_data, colWidths=[1*inch, 1.2*inch, 1*inch, 1.8*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E5C8A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.15 * inch))
        
        # Top Expenses
        self.story.append(Paragraph("Top Expense Transactions", self.styles['Heading3']))
        
        expense_data = [
            ['Date', 'Category', 'Amount', 'Description']
        ]
        
        for trans in top_trans['top_expenses']:
            expense_data.append([
                trans[0].strftime('%m/%d/%Y'),
                trans[1],
                f"${abs(trans[2]):,.2f}",
                trans[3][:30]  # Truncate description
            ])
        
        table = Table(expense_data, colWidths=[1*inch, 1.2*inch, 1*inch, 1.8*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E5C8A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightcoral),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.2 * inch))
    
    def add_footer(self):
        """Add report footer."""
        self.story.append(Spacer(1, 0.3 * inch))
        footer_text = "This report was automatically generated by the Financial Report Generator."
        footer_para = Paragraph(footer_text, self.styles['Normal'])
        self.story.append(footer_para)
    
    def generate(self, analysis):
        """Generate the complete PDF report."""
        try:
            self.add_header(
                "Financial Report",
                analysis['date_range']
            )
            self.add_executive_summary(analysis)
            self.add_monthly_breakdown(analysis['monthly_breakdown'])
            self.add_category_breakdown(analysis['category_breakdown'])
            self.add_top_transactions(analysis['top_transactions'])
            self.add_footer()
            
            self.doc.build(self.story)
            print(f"✓ PDF report generated successfully: {self.output_file}")
            return True
        except Exception as e:
            print(f"✗ Error generating PDF: {str(e)}")
            return False


def main():
    """Main execution function."""
    print("=" * 60)
    print("AUTOMATED FINANCIAL REPORT GENERATOR")
    print("=" * 60)
    print()
    
    # Configuration
    input_file = 'financial_data.csv'
    output_file = 'financial_report.pdf'
    
    # Step 1: Load and validate data
    print("STEP 1: Loading and validating data...")
    processor = FinancialDataProcessor(input_file)
    
    if not processor.load_data():
        print("✗ Failed to load data")
        return False
    
    if not processor.validate_data():
        print("✗ Data validation failed")
        return False
    
    if not processor.clean_data():
        print("✗ Data cleaning failed")
        return False
    
    df = processor.get_data()
    print()
    
    # Step 2: Analyze data
    print("STEP 2: Analyzing financial data...")
    analyzer = FinancialAnalyzer(df)
    analysis = analyzer.analyze()
    
    print(f"  • Total Revenue: ${analysis['revenue']['total']:,.2f}")
    print(f"  • Total Expenses: ${analysis['expenses']['total']:,.2f}")
    print(f"  • Net Income: ${analysis['net_income']:,.2f}")
    print(f"  • Profit Margin: {analysis['profit_margin']:.1f}%")
    print()
    
    # Step 3: Generate PDF report
    print("STEP 3: Generating PDF report...")
    report_generator = PDFReportGenerator(output_file)
    
    if report_generator.generate(analysis):
        print()
        print("=" * 60)
        print("✓ REPORT GENERATION COMPLETED SUCCESSFULLY")
        print("=" * 60)
        return True
    else:
        print("✗ Failed to generate report")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
