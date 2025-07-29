import pandas as pd
import numpy as np
from datetime import datetime
import json
import os

# Add classify_margin function at module level for reuse
def classify_margin(margin):
    if margin >= 0.2:
        return 'High'
    elif margin >= 0.1:
        return 'Medium'
    else:
        return 'Low'

def load_and_clean_data():
    """
    Load and clean the superstore dataset
    """
    print("Loading superstore dataset...")
    
    # Load the dataset
    df = pd.read_csv('../data/superstore.csv', encoding='latin-1')

    
    print(f"Original dataset shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    
    # Convert date columns
    df['Order Date'] = pd.to_datetime(df['Order Date'], format='%m/%d/%Y')
    df['Ship Date'] = pd.to_datetime(df['Ship Date'], format='%m/%d/%Y')
    
    # Extract date features
    df['Order Year'] = df['Order Date'].dt.year
    df['Order Month'] = df['Order Date'].dt.month
    df['Order Quarter'] = df['Order Date'].dt.quarter
    df['Order Day'] = df['Order Date'].dt.day
    df['Order Day of Week'] = df['Order Date'].dt.dayofweek
    
    # Handle missing values
    print("Handling missing values...")
    print(f"Missing values before cleaning: {df.isnull().sum().sum()}")
    
    # Fill missing values
    df['Postal Code'] = df['Postal Code'].fillna('Unknown')
    df['Discount'] = df['Discount'].fillna(0)
    df['Profit'] = df['Profit'].fillna(0)
    
    # Remove rows with negative sales or quantity
    df = df[df['Sales'] > 0]
    df = df[df['Quantity'] > 0]
    
    print(f"Missing values after cleaning: {df.isnull().sum().sum()}")
    print(f"Cleaned dataset shape: {df.shape}")
    
    return df

def create_monthly_sales_data(df):
    """
    Create monthly sales aggregation for time series prediction
    """
    print("Creating monthly sales data...")
    
    monthly_sales = df.groupby(['Order Year', 'Order Month', 'Region', 'Category']).agg({
        'Sales': 'sum',
        'Profit': 'sum',
        'Quantity': 'sum',
        'Order ID': 'nunique',
        'Customer ID': 'nunique'
    }).reset_index()
    
    # Add Cost column
    monthly_sales['Cost'] = monthly_sales['Sales'] - monthly_sales['Profit']
    # Add Profit Margin (%)
    monthly_sales['Profit_Margin'] = monthly_sales.apply(lambda row: row['Profit'] / row['Sales'] if row['Sales'] != 0 else 0, axis=1)
    # Add Margin Classification
    monthly_sales['Margin_Class'] = monthly_sales['Profit_Margin'].apply(classify_margin)
    
    # Fix: Rename columns for pd.to_datetime
    monthly_sales['Date'] = pd.to_datetime(
        monthly_sales.rename(columns={'Order Year': 'year', 'Order Month': 'month'})[['year', 'month']].assign(day=1)
    )
    monthly_sales = monthly_sales.sort_values('Date')
    
    print(f"Monthly sales data shape: {monthly_sales.shape}")
    return monthly_sales

def create_customer_features(df):
    """
    Create customer-level features for segmentation
    """
    print("Creating customer features...")
    
    customer_features = df.groupby('Customer ID').agg({
        'Sales': ['sum', 'mean', 'count'],
        'Profit': ['sum', 'mean'],
        'Quantity': ['sum', 'mean'],
        'Order ID': 'nunique',
        'Region': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'Unknown',
        'Segment': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'Unknown',
        'Order Date': ['max']
    }).reset_index()
    
    # Flatten column names
    customer_features.columns = ['Customer ID', 'Total_Sales', 'Avg_Sales', 'Order_Count', 
                                'Total_Profit', 'Avg_Profit', 'Total_Quantity', 'Avg_Quantity',
                                'Unique_Orders', 'Region', 'Segment', 'Last_Order_Date']
    # Add Total Cost
    customer_features['Total_Cost'] = customer_features['Total_Sales'] - customer_features['Total_Profit']
    # Add Profit Margin (%)
    customer_features['Profit_Margin'] = customer_features.apply(lambda row: row['Total_Profit'] / row['Total_Sales'] if row['Total_Sales'] != 0 else 0, axis=1)
    # Add Margin Classification
    customer_features['Margin_Class'] = customer_features['Profit_Margin'].apply(classify_margin)
    # Add Recency (days since last purchase)
    max_date = df['Order Date'].max()
    customer_features['Recency'] = customer_features['Last_Order_Date'].apply(lambda x: (max_date - x).days)
    # Add Customer Lifetime Value (CLV)
    customer_features['CLV'] = customer_features['Avg_Sales'] * customer_features['Order_Count']
    print(f"Customer features shape: {customer_features.shape}")
    return customer_features

def save_processed_data(df, monthly_sales, customer_features):
    """
    Save processed data to files
    """
    print("Saving processed data...")
    
    # Create output directory
    os.makedirs('../data/processed', exist_ok=True)
    
    # Save main dataset
    df.to_csv('../data/processed/cleaned_superstore.csv', index=False)
    
    # Save monthly sales data
    monthly_sales.to_csv('../data/processed/monthly_sales.csv', index=False)
    
    # Save customer features
    customer_features.to_csv('../data/processed/customer_features.csv', index=False)
    
    # Save summary statistics
    summary_stats = {
        'total_records': len(df),
        'total_customers': df['Customer ID'].nunique(),
        'total_products': df['Product ID'].nunique(),
        'total_orders': df['Order ID'].nunique(),
        'date_range': {
            'start': df['Order Date'].min().strftime('%Y-%m-%d'),
            'end': df['Order Date'].max().strftime('%Y-%m-%d')
        },
        'total_sales': float(df['Sales'].sum()),
        'total_profit': float(df['Profit'].sum()),
        'categories': df['Category'].unique().tolist(),
        'regions': df['Region'].unique().tolist(),
        'segments': df['Segment'].unique().tolist()
    }
    
    with open('../data/processed/summary_stats.json', 'w') as f:
        json.dump(summary_stats, f, indent=2)
    
    print("Data processing completed successfully!")
    return summary_stats

def main():
    """
    Main data processing pipeline
    """
    print("=" * 50)
    print("SUPERSTORE DATA PROCESSING PIPELINE")
    print("=" * 50)
    
    # Load and clean data
    df = load_and_clean_data()
    
    # Create aggregated datasets
    monthly_sales = create_monthly_sales_data(df)
    customer_features = create_customer_features(df)
    
    # Save processed data
    summary_stats = save_processed_data(df, monthly_sales, customer_features)
    
    print("\nSummary Statistics:")
    print(f"Total Records: {summary_stats['total_records']:,}")
    print(f"Total Customers: {summary_stats['total_customers']:,}")
    print(f"Total Products: {summary_stats['total_products']:,}")
    print(f"Total Orders: {summary_stats['total_orders']:,}")
    print(f"Date Range: {summary_stats['date_range']['start']} to {summary_stats['date_range']['end']}")
    print(f"Total Sales: ${summary_stats['total_sales']:,.2f}")
    print(f"Total Profit: ${summary_stats['total_profit']:,.2f}")
    
    print("\nCategories:", summary_stats['categories'])
    print("Regions:", summary_stats['regions'])
    print("Segments:", summary_stats['segments'])

if __name__ == '__main__':
    main() 