#!/usr/bin/env python3
"""
Standalone script to generate plots using saved ML results
"""

import pandas as pd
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
    customer_features = pd.read_csv('../data/ml_results/customer_segments.csv')  # Use the file with cluster assignments
    df = pd.read_csv('../data/processed/cleaned_superstore.csv')
    
    # Create plots directory
    os.makedirs('../data/ml_results/plots', exist_ok=True)
    
    # Set style
    plt.style.use('seaborn-v0_8')
    
    # 1. Sales Prediction Plot
    plt.figure(figsize=(12, 6))
    monthly_data = monthly_sales.groupby(['Order Year', 'Order Month']).agg({'Sales': 'sum'}).reset_index()
    monthly_data['Date'] = pd.to_datetime(
        monthly_data['Order Year'].astype(str) + '-' +
        monthly_data['Order Month'].astype(str).str.zfill(2) + '-01'
    )
    
    plt.plot(monthly_data['Date'], monthly_data['Sales'], marker='o', label='Actual Sales')
    
    # Add future predictions
    last_date = monthly_data['Date'].max()
    future_dates = [last_date + timedelta(days=30*i) for i in range(1, 7)]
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
    
    # 3. Profit Prediction vs Actual (simplified)
    plt.figure(figsize=(10, 6))
    # Sample data for visualization
    sample_data = df[['Sales', 'Discount', 'Quantity', 'Profit']].sample(1000, random_state=42)
    
    plt.scatter(sample_data['Profit'], sample_data['Sales'], alpha=0.5)
    plt.xlabel('Actual Profit ($)')
    plt.ylabel('Sales ($)')
    plt.title('Profit vs Sales Relationship')
    plt.tight_layout()
    plt.savefig('../data/ml_results/plots/profit_prediction.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("Plots generated successfully!")
    print("Plots saved to: ../data/ml_results/plots/")

if __name__ == '__main__':
    generate_plots() 