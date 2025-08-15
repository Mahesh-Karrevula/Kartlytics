import sys
import os
import subprocess
import json
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def install_advanced_requirements():
    """Install advanced AI/ML requirements"""
    print("="*60)
    print("INSTALLING ADVANCED AI/ML REQUIREMENTS")
    print("="*60)
    
    try:
        requirements_file = "requirements.txt"
        if os.path.exists(requirements_file):
            print("Installing advanced AI/ML packages...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
            print("✅ Advanced requirements installed successfully!")
        else:
            print("❌ requirements.txt not found!")
            return False
        return True
    except Exception as e:
        print(f"❌ Package installation failed: {e}")
        return False

def run_data_processing():
    """Run data processing pipeline"""
    print("\n" + "="*60)
    print("STEP 1: ADVANCED DATA PROCESSING")
    print("="*60)
    
    try:
        from data_processing.process_data import main as process_data_main
        process_data_main()
        print("✅ Advanced data processing completed!")
        return True
    except Exception as e:
        print(f"❌ Data processing failed: {e}")
        return False

def run_advanced_ml_pipeline():
    """Run advanced AI/ML pipeline"""
    print("\n" + "="*60)
    print("STEP 2: ADVANCED AI/ML PIPELINE")
    print("="*60)
    
    try:
        # Import advanced models
        from models.sales_predictor import ECommerceMLPipeline
        from models.advanced_ml_models import AdvancedMLModels
        
        # Run original pipeline
        print("🔄 Running original ML pipeline...")
        original_pipeline = ECommerceMLPipeline()
        original_results = original_pipeline.run_pipeline()
        
        # Run advanced AI/ML models
        print("\n🚀 Running Advanced AI/ML Models...")
        advanced_models = AdvancedMLModels()
        
        # Load processed data
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../'))
        df = pd.read_csv(os.path.join(base_dir, 'data/processed/cleaned_superstore.csv'))
        
        # 1. Deep Learning Sales Prediction
        print("\n🧠 Training Deep Learning Models...")
        # Prepare data for deep learning
        from sklearn.model_selection import train_test_split
        from sklearn.preprocessing import StandardScaler
        
        # Use features from original pipeline
        feature_cols = ['Sales', 'Quantity', 'Discount', 'Profit']
        X = df[feature_cols].values
        y = df['Sales'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train deep learning model
        deep_model, deep_predictions = advanced_models.deep_learning_sales_prediction(
            X_train_scaled, X_test_scaled, y_train, y_test
        )
        
        # 2. Recommendation System
        print("\n🎯 Building Recommendation System...")
        recommendations = advanced_models.recommendation_system(df)
        
        # 3. Anomaly Detection
        print("\n🚨 Running Anomaly Detection...")
        anomalies = advanced_models.anomaly_detection(df)
        
        # 4. Customer Lifetime Value Prediction
        print("\n💰 Predicting Customer Lifetime Value...")
        clv_data = advanced_models.customer_lifetime_value_prediction(df)
        
        # 5. Market Basket Analysis
        print("\n🛒 Performing Market Basket Analysis...")
        advanced_models.market_basket_analysis(df)
        
        # 6. Sentiment Analysis (if review data exists)
        print("\n😊 Running Sentiment Analysis...")
        advanced_models.sentiment_analysis(df)
        
        # Save all models and results
        print("\n💾 Saving Advanced Models...")
        advanced_models.save_models()
        
        # Combine results
        all_results = {
            'original_pipeline': original_results,
            'advanced_models': advanced_models.results,
            'pipeline_timestamp': datetime.now().isoformat(),
            'models_trained': list(advanced_models.models.keys()),
            'total_anomalies_detected': len(anomalies) if anomalies is not None else 0,
            'recommendations_generated': len(recommendations) if recommendations else 0,
            'clv_categories': clv_data['clv_category'].value_counts().to_dict() if clv_data is not None else {}
        }
        
        # Save combined results
        results_path = os.path.join(base_dir, 'data/ml_results/advanced_ml_results.json')
        os.makedirs(os.path.dirname(results_path), exist_ok=True)
        
        with open(results_path, 'w') as f:
            json.dump(all_results, f, indent=2, default=str)
        
        print("✅ Advanced AI/ML pipeline completed successfully!")
        return True, all_results
        
    except Exception as e:
        print(f"❌ Advanced ML pipeline failed: {e}")
        import traceback
        traceback.print_exc()
        return False, None

def generate_ai_insights_report():
    """Generate comprehensive AI insights report"""
    print("\n" + "="*60)
    print("STEP 3: GENERATING AI INSIGHTS REPORT")
    print("="*60)
    
    try:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../'))
        results_path = os.path.join(base_dir, 'data/ml_results/advanced_ml_results.json')
        
        if os.path.exists(results_path):
            with open(results_path, 'r') as f:
                results = json.load(f)
            
            # Generate insights report
            report = {
                'ai_insights_summary': {
                    'total_models_trained': len(results.get('models_trained', [])),
                    'anomalies_detected': results.get('total_anomalies_detected', 0),
                    'recommendations_generated': results.get('recommendations_generated', 0),
                    'deep_learning_performance': results.get('advanced_models', {}).get('deep_learning_sales', {}),
                    'clv_distribution': results.get('clv_categories', {}),
                    'anomaly_percentage': results.get('advanced_models', {}).get('anomaly_detection', {}).get('anomaly_percentage', 0)
                },
                'business_recommendations': [
                    "Focus on high-CLV customers identified by AI",
                    "Investigate anomalous transactions for fraud prevention",
                    "Use product recommendations to increase cross-selling",
                    "Optimize inventory based on market basket analysis",
                    "Monitor sentiment trends for customer satisfaction"
                ],
                'ai_capabilities_demonstrated': [
                    "Deep Learning for Sales Prediction",
                    "Collaborative Filtering Recommendation System",
                    "Anomaly Detection for Fraud Prevention",
                    "Customer Lifetime Value Prediction",
                    "Market Basket Analysis",
                    "Sentiment Analysis (if review data available)",
                    "Time Series Forecasting",
                    "Customer Segmentation"
                ]
            }
            
            # Save insights report
            insights_path = os.path.join(base_dir, 'data/ml_results/ai_insights_report.json')
            with open(insights_path, 'w') as f:
                json.dump(report, f, indent=2)
            
            print("✅ AI Insights Report generated successfully!")
            return True
            
    except Exception as e:
        print(f"❌ Insights report generation failed: {e}")
        return False

def main():
    """Main function to run the complete advanced AI/ML pipeline"""
    print("🚀 E-COMMERCE DATA ANALYTICS PLATFORM - ADVANCED AI/ML PIPELINE")
    print("="*80)
    print("This pipeline demonstrates advanced AI/ML capabilities including:")
    print("• Deep Learning with Neural Networks")
    print("• Recommendation Systems")
    print("• Anomaly Detection")
    print("• Customer Lifetime Value Prediction")
    print("• Market Basket Analysis")
    print("• Sentiment Analysis")
    print("="*80)
    
    # Check if data exists
    if not os.path.exists("../data/superstore.csv"):
        print("❌ Error: superstore.csv not found in data/ directory")
        print("Please make sure you're running this script from the ml/ directory")
        return False
    
    # Install requirements
    if not install_advanced_requirements():
        return False
    
    # Run data processing
    if not run_data_processing():
        return False
    
    # Run advanced ML pipeline
    success, results = run_advanced_ml_pipeline()
    if not success:
        return False
    
    # Generate insights report
    if not generate_ai_insights_report():
        return False
    
    print("\n" + "="*80)
    print("🎉 ADVANCED AI/ML PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*80)
    
    if results:
        print("\n📊 AI/ML CAPABILITIES SUMMARY:")
        print("-" * 50)
        print(f"🧠 Deep Learning Models: {len(results.get('models_trained', []))}")
        print(f"🚨 Anomalies Detected: {results.get('total_anomalies_detected', 0)}")
        print(f"🎯 Recommendations Generated: {results.get('recommendations_generated', 0)}")
        print(f"💰 CLV Categories: {len(results.get('clv_categories', {}))}")
        
        # Show model performance
        deep_learning_results = results.get('advanced_models', {}).get('deep_learning_sales', {})
        if deep_learning_results:
            print(f"🧠 Deep Learning R²: {deep_learning_results.get('r2', 0):.4f}")
        
        anomaly_results = results.get('advanced_models', {}).get('anomaly_detection', {})
        if anomaly_results:
            print(f"🚨 Anomaly Percentage: {anomaly_results.get('anomaly_percentage', 0):.2f}%")
    
    print("\n📁 OUTPUT FILES:")
    print("-" * 50)
    print("✅ data/ml_results/advanced_ml_results.json")
    print("✅ data/ml_results/ai_insights_report.json")
    print("✅ ml/models/saved_models/ (trained models)")
    print("✅ data/ml_results/plots/ (visualizations)")
    
    print("\n🎯 NEXT STEPS:")
    print("-" * 50)
    print("1. Review AI insights in data/ml_results/ai_insights_report.json")
    print("2. Use trained models for real-time predictions")
    print("3. Integrate recommendation system into your e-commerce platform")
    print("4. Set up anomaly detection alerts")
    print("5. Implement CLV-based customer targeting")
    print("6. Use market basket analysis for product placement")
    
    print("\n🔬 AI/ML FEATURES DEMONSTRATED:")
    print("-" * 50)
    print("✅ Deep Learning with Neural Networks")
    print("✅ Collaborative Filtering Recommendation System")
    print("✅ Anomaly Detection for Fraud Prevention")
    print("✅ Customer Lifetime Value Prediction")
    print("✅ Market Basket Analysis")
    print("✅ Time Series Forecasting")
    print("✅ Customer Segmentation")
    print("✅ Model Persistence and Deployment")
    
    return True

if __name__ == "__main__":
    import pandas as pd
    success = main()
    if not success:
        sys.exit(1)
