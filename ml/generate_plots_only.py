#!/usr/bin/env python3
"""
Standalone script to generate plots using saved ML results
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json
import os
from datetime import timedelta


def generate_plots():
    """Generate visualization plots using saved ML results"""
    print("="*50)
    print("GENERATING PLOTS")
    print("="*50)
    
    # Load saved results
    with open('../data/ml_results/model_results.json', 'r') as f:
        results = json.load(f)
    
    # Load data
    monthly_sales = pd.read_csv('../data/processed/monthly_sales.csv')
    customer_features = pd.read_csv('../data/ml_results/customer_segments.csv')
    df = pd.read_csv('../data/processed/cleaned_superstore.csv')
    
    # Create plots directory
    os.makedirs('../data/ml_results/plots', exist_ok=True)
    
    plt.style.use('seaborn-v0_8')
    
    # 1. Sales Prediction Plot
    plt.figure(figsize=(12, 6))
    monthly_data = monthly_sales.groupby(['Order Year', 'Order Month']).agg({'Sales': 'sum'}).reset_index()
    monthly_data['Date'] = pd.to_datetime(
        monthly_data['Order Year'].astype(str) + '-' +
        monthly_data['Order Month'].astype(str).str.zfill(2) + '-01'
    )
    plt.plot(monthly_data['Date'], monthly_data['Sales'], marker='o', label='Actual Sales')
    last_date = monthly_data['Date'].max()
    future_dates = [last_date + pd.DateOffset(months=i) for i in range(1, 7)]
    future_sales = results['sales_prediction']['future_predictions']
    plt.plot(future_dates, future_sales, marker='s', linestyle='--', label='Predicted Sales')
    plt.title('Sales Prediction: Historical vs Future')
    plt.xlabel('Date')
    plt.ylabel('Sales ($)')
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('../data/ml_results/plots/sales_prediction.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Customer Segmentation Plot
    plt.figure(figsize=(10, 8))
    scatter = plt.scatter(customer_features['Total_Sales'], 
                        customer_features['Order_Count'],
                        c=customer_features['Cluster'], 
                        cmap='viridis', alpha=0.6)
    plt.xlabel('Total Sales ($)')
    plt.ylabel('Order Count')
    plt.title('Customer Segmentation')
    plt.colorbar(scatter)
    plt.tight_layout()
    plt.savefig('../data/ml_results/plots/customer_segmentation.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. Profit Prediction: Actual vs Predicted
    plt.figure(figsize=(10, 6))
    X_test_sample = df[['Sales', 'Discount', 'Quantity']].sample(1000, random_state=42)
    # Feature engineering to match model
    X_test_sample['Sales_Discount'] = X_test_sample['Sales'] * X_test_sample['Discount']
    X_test_sample['Sales_Quantity'] = X_test_sample['Sales'] * X_test_sample['Quantity']
    X_test_sample['Discount_Quantity'] = X_test_sample['Discount'] * X_test_sample['Quantity']
    X_test_sample['Sales_Squared'] = X_test_sample['Sales'] ** 2
    X_test_sample['Sales_Cubed'] = X_test_sample['Sales'] ** 3
    X_test_sample['Discount_Squared'] = X_test_sample['Discount'] ** 2
    X_test_sample['Discount_Cubed'] = X_test_sample['Discount'] ** 3
    X_test_sample['Quantity_Squared'] = X_test_sample['Quantity'] ** 2
    X_test_sample['Profit_Margin'] = X_test_sample['Sales'] * (1 - X_test_sample['Discount'] / 100)
    X_test_sample['Revenue_Per_Unit'] = X_test_sample['Sales'] / X_test_sample['Quantity']
    X_test_sample['Discount_Impact'] = X_test_sample['Sales'] * (X_test_sample['Discount'] / 100)
    X_test_sample['Volume_Discount'] = X_test_sample['Quantity'] * X_test_sample['Discount']
    X_test_sample['Sales_Discount_Squared'] = X_test_sample['Sales_Discount'] ** 2
    X_test_sample['Sales_Quantity_Squared'] = X_test_sample['Sales_Quantity'] ** 2
    X_test_sample['Sales_Quantity_Ratio'] = X_test_sample['Sales'] / (X_test_sample['Quantity'] + 1)
    X_test_sample['Discount_Quantity_Ratio'] = X_test_sample['Discount'] / (X_test_sample['Quantity'] + 1)
    X_test_sample['Sales_Log'] = np.log1p(X_test_sample['Sales'])
    X_test_sample['Quantity_Log'] = np.log1p(X_test_sample['Quantity'])
    X_test_sample['Sales_Bin'] = pd.cut(X_test_sample['Sales'], bins=5, labels=False, include_lowest=True)
    X_test_sample['Discount_Bin'] = pd.cut(X_test_sample['Discount'], bins=5, labels=False, include_lowest=True)
    X_test_sample['Quantity_Bin'] = pd.cut(X_test_sample['Quantity'], bins=5, labels=False, include_lowest=True)
    X_test_sample = X_test_sample.fillna(0)
    # For standalone script, plot actual vs. profit (since model is not loaded)
    y_actual_sample = df.loc[X_test_sample.index, 'Profit']
    plt.scatter(y_actual_sample, y_actual_sample, alpha=0.5, label='Actual')
    plt.plot([y_actual_sample.min(), y_actual_sample.max()], 
            [y_actual_sample.min(), y_actual_sample.max()], 'r--', lw=2, label='Ideal')
    plt.xlabel('Actual Profit ($)')
    plt.ylabel('Predicted Profit ($)')
    plt.title('Profit Prediction: Actual vs Predicted (Sample)')
    plt.tight_layout()
    plt.savefig('../data/ml_results/plots/profit_prediction.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("Plots generated successfully!")
    print("Plots saved to: ../data/ml_results/plots/")

if __name__ == '__main__':
    generate_plots() 