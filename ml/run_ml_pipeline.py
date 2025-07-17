#!/usr/bin/env python3
"""
E-Commerce Data Analytics Platform - ML Pipeline Runner
This script runs the complete data processing and machine learning pipeline.
"""

import sys
import os
import subprocess

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def run_data_processing():
    print("="*60)
    print("STEP 1: DATA PROCESSING")
    print("="*60)
    try:
        from data_processing.process_data import main as process_data_main
        process_data_main()
        print("✅ Data processing completed successfully!")
        return True
    except Exception as e:
        print(f"❌ Data processing failed: {e}")
        return False

def run_ml_pipeline():
    print("\n" + "="*60)
    print("STEP 2: MACHINE LEARNING PIPELINE")
    print("="*60)
    try:
        from models.sales_predictor import ECommerceMLPipeline
        pipeline = ECommerceMLPipeline()
        results = pipeline.run_pipeline()
        print("✅ ML pipeline completed successfully!")
        return True, results
    except Exception as e:
        print(f"❌ ML pipeline failed: {e}")
        return False, None

def install_requirements():
    print("="*60)
    print("CHECKING AND INSTALLING REQUIREMENTS")
    print("="*60)
    try:
        requirements_file = "requirements.txt"
        if os.path.exists(requirements_file):
            print("Installing required packages...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
            print("✅ Requirements installed successfully!")
        else:
            print("⚠️  requirements.txt not found. Installing basic packages...")
            basic_packages = [
                "pandas", "numpy", "scikit-learn", "matplotlib", 
                "seaborn", "mysql-connector-python"
            ]
            for package in basic_packages:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print("✅ Basic packages installed successfully!")
        return True
    except Exception as e:
        print(f"❌ Package installation failed: {e}")
        return False

def main():
    print("🚀 E-COMMERCE DATA ANALYTICS PLATFORM - ML PIPELINE")
    print("="*60)
    if not os.path.exists("../data/superstore.csv"):
        print("❌ Error: superstore.csv not found in data/ directory")
        print("Please make sure you're running this script from the ml/ directory")
        return False
    if not install_requirements():
        return False
    if not run_data_processing():
        return False
    success, results = run_ml_pipeline()
    if not success:
        return False
    print("\n" + "="*60)
    print("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*60)
    if results:
        print("\n📊 MODEL PERFORMANCE SUMMARY:")
        print("-" * 40)
        sales_results = results.get('sales_prediction', {})
        if sales_results:
            print(f"Sales Prediction R²: {sales_results.get('r2', 0):.4f}")
            print(f"Future Sales Predictions: {len(sales_results.get('future_predictions', []))} months")
        profit_results = results.get('profit_prediction', {})
        if profit_results:
            print(f"Profit Prediction R²: {profit_results.get('r2', 0):.4f}")
        seg_results = results.get('customer_segmentation', {})
        if seg_results:
            print(f"Customer Segments: {seg_results.get('n_clusters', 0)} clusters")
        class_results = results.get('profitability_classification', {})
        if class_results:
            print(f"Profitability Classification Accuracy: {class_results.get('accuracy', 0):.4f}")
    print("\n📁 OUTPUT FILES:")
    print("-" * 40)
    print("✅ data/processed/cleaned_superstore.csv")
    print("✅ data/processed/monthly_sales.csv")
    print("✅ data/processed/customer_features.csv")
    print("✅ data/ml_results/model_results.json")
    print("✅ data/ml_results/future_sales_predictions.json")
    print("✅ data/ml_results/customer_segments.csv")
    print("✅ data/ml_results/profitability_predictions.csv")
    print("✅ data/ml_results/plots/ (visualization plots)")
    print("\n🎯 NEXT STEPS:")
    print("-" * 40)
    print("1. Check the generated plots in data/ml_results/plots/")
    print("2. Review model performance in data/ml_results/model_results.json")
    print("3. Use the predictions in your PHP API endpoints")
    print("4. Integrate results into your frontend dashboard")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 