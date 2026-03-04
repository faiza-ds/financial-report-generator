# Architecture

## System Overview

The Financial Report Generator follows a three-tier architecture:

### 1. Data Processing Layer (FinancialDataProcessor)
- Loads CSV files
- Validates required columns
- Cleans data (type conversion, null handling)
- Ensures data integrity

### 2. Analysis Layer (FinancialAnalyzer)
- Calculates revenue metrics
- Computes expense analysis
- Generates profitability metrics
- Performs time-series analysis
- Identifies top transactions

### 3. Presentation Layer (PDFReportGenerator)
- Creates professional PDF reports
- Formats data into tables
- Applies styling and branding
- Generates multi-page output

## Data Flow

CSV Input
   ↓
FinancialDataProcessor (Load & Clean)
   ↓
FinancialAnalyzer (Analyze)
   ↓
PDFReportGenerator (Format & Output)
   ↓
PDF Report

## Class Responsibilities

### FinancialDataProcessor
- CSV loading with error handling
- Schema validation
- Data type conversion
- Null value handling

### FinancialAnalyzer
- Revenue calculation
- Expense calculation
- Profit margin computation
- Monthly aggregation
- Category breakdown

### PDFReportGenerator
- Table formatting
- Color styling
- Multi-page layout
- Header/footer management