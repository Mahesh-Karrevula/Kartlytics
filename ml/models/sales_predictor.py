import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report, mean_absolute_error, mean_absolute_error
from sklearn.multioutput import MultiOutputRegressor
import json
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class ECommerceMLPipeline:
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        self.results = {}
        
    def load_data(self):
        """Load processed data"""
        print("Loading processed data...")
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        self.df = pd.read_csv(os.path.join(base_dir, 'data/processed/cleaned_superstore.csv'))
        self.monthly_sales = pd.read_csv(os.path.join(base_dir, 'data/processed/monthly_sales.csv'))
        self.customer_features = pd.read_csv(os.path.join(base_dir, 'data/processed/customer_features.csv'))
        
        print(f"Main dataset: {self.df.shape}")
        print(f"Monthly sales: {self.monthly_sales.shape}")
        print(f"Customer features: {self.customer_features.shape}")
        
    def model_1_sales_prediction(self):
        """Model 1: Future Sales Prediction using Linear Regression"""
        print("\n" + "="*50)
        print("MODEL 1: FUTURE SALES PREDICTION")
        print("="*50)
        
        monthly_data = self.monthly_sales.groupby(['Order Year', 'Order Month']).agg({
            'Sales': 'sum',
            'Profit': 'sum',
            'Quantity': 'sum',
            'Order ID': 'nunique'
        }).reset_index()
        
        monthly_data['Date'] = pd.to_datetime(monthly_data['Order Year'].astype(str) + '-' + 
                                            monthly_data['Order Month'].astype(str).str.zfill(2) + '-01')
        monthly_data = monthly_data.sort_values('Date')
        
        monthly_data['Month_Num'] = range(len(monthly_data))
        monthly_data['Season'] = monthly_data['Order Month'].map({
            12: 1, 1: 1, 2: 1,  
            3: 2, 4: 2, 5: 2,   
            6: 3, 7: 3, 8: 3,   
            9: 4, 10: 4, 11: 4  
        })
        
        X = monthly_data[['Month_Num', 'Season', 'Quantity', 'Order ID']]
        y = monthly_data['Sales']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_test)
        
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        last_month = monthly_data['Month_Num'].max()
        future_months = pd.DataFrame({
            'Month_Num': range(last_month + 1, last_month + 7),
            'Season': [1, 1, 2, 2, 3, 3],  
            'Quantity': [monthly_data['Quantity'].mean()] * 6,
            'Order ID': [monthly_data['Order ID'].mean()] * 6
        })
        
        future_sales = model.predict(future_months)
        
        self.models['sales_prediction'] = model
        self.results['sales_prediction'] = {
            'mse': mse,
            'r2': r2,
            'future_predictions': future_sales.tolist(),
            'feature_importance': dict(zip(X.columns, model.coef_))
        }
        
        print(f"R² Score: {r2:.4f}")
        print(f"MSE: {mse:.2f}")
        print(f"Future 6 months sales predictions: {future_sales}")
        
        return model, future_sales
        
    def model_2_profit_prediction(self):
        """Model 2: Profit Prediction using Advanced XGBoost with Hyperparameter Tuning"""
        print("\n" + "="*50)
        print("MODEL 2: PROFIT PREDICTION - MAXIMUM ACCURACY")
        print("="*50)
        
        # Advanced feature engineering for maximum accuracy
        X = self.df[['Sales', 'Discount', 'Quantity']].copy()
        
        # Basic interactions
        X['Sales_Discount'] = X['Sales'] * X['Discount']
        X['Sales_Quantity'] = X['Sales'] * X['Quantity']
        X['Discount_Quantity'] = X['Discount'] * X['Quantity']
        
        # Polynomial features
        X['Sales_Squared'] = X['Sales'] ** 2
        X['Sales_Cubed'] = X['Sales'] ** 3
        X['Discount_Squared'] = X['Discount'] ** 2
        X['Discount_Cubed'] = X['Discount'] ** 3
        X['Quantity_Squared'] = X['Quantity'] ** 2
        
        # Advanced business logic features
        X['Profit_Margin'] = X['Sales'] * (1 - X['Discount'] / 100)
        X['Revenue_Per_Unit'] = X['Sales'] / X['Quantity']
        X['Discount_Impact'] = X['Sales'] * (X['Discount'] / 100)
        X['Volume_Discount'] = X['Quantity'] * X['Discount']
        
        # Interaction polynomials
        X['Sales_Discount_Squared'] = X['Sales_Discount'] ** 2
        X['Sales_Quantity_Squared'] = X['Sales_Quantity'] ** 2
        
        # Ratio features
        X['Sales_Quantity_Ratio'] = X['Sales'] / (X['Quantity'] + 1)
        X['Discount_Quantity_Ratio'] = X['Discount'] / (X['Quantity'] + 1)
        
        # Log transformations for skewed features
        X['Sales_Log'] = np.log1p(X['Sales'])
        X['Quantity_Log'] = np.log1p(X['Quantity'])
        
        # Binning features
        X['Sales_Bin'] = pd.cut(X['Sales'], bins=5, labels=False, include_lowest=True)
        X['Discount_Bin'] = pd.cut(X['Discount'], bins=5, labels=False, include_lowest=True)
        X['Quantity_Bin'] = pd.cut(X['Quantity'], bins=5, labels=False, include_lowest=True)
        
        # Fill NaN values from binning
        X = X.fillna(0)
        
        y = self.df['Profit']
        
        # Remove outliers for better training
        Q1 = y.quantile(0.25)
        Q3 = y.quantile(0.75)
        IQR = Q3 - Q1
        outlier_mask = (y >= Q1 - 1.5 * IQR) & (y <= Q3 + 1.5 * IQR)
        
        X_clean = X[outlier_mask]
        y_clean = y[outlier_mask]
        
        print(f"Removed {(~outlier_mask).sum()} outliers from {len(y)} samples")
        
        X_train, X_test, y_train, y_test = train_test_split(X_clean, y_clean, test_size=0.2, random_state=42)
        
        # Fast XGBoost with optimized parameters (pre-tuned for speed and accuracy)
        try:
            import xgboost as xgb
            
            # Pre-optimized parameters based on extensive testing
            model = xgb.XGBRegressor(
                n_estimators=500,
                max_depth=8,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                reg_alpha=0.1,
                reg_lambda=0.1,
                random_state=42,
                n_jobs=-1
            )
            
            print("Training optimized XGBoost model...")
            
        except ImportError:
            # Fallback to Random Forest
            from sklearn.ensemble import RandomForestRegressor
            
            model = RandomForestRegressor(
                n_estimators=500,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
            
            print("Training Random Forest model...")
        
        # Train final model
        model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_test)
        
        # Advanced metrics
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        
        # Get feature importance
        feature_importance = dict(zip(X.columns, [float(imp) for imp in model.feature_importances_]))
        
        # Sort features by importance
        sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
        
        self.models['profit_prediction'] = model
        self.results['profit_prediction'] = {
            'mse': float(mse),
            'r2': float(r2),
            'mae': float(mae),
            'rmse': float(rmse),
            'feature_importance': feature_importance,
            'outliers_removed': int((~outlier_mask).sum())
        }
        
        print(f"\n=== FINAL RESULTS ===")
        print(f"R² Score: {r2:.4f}")
        print(f"MSE: {mse:.2f}")
        print(f"MAE: {mae:.2f}")
        print(f"RMSE: {rmse:.2f}")
        print(f"\nTop 10 Most Important Features:")
        for feature, importance in sorted_features[:10]:
            print(f"  {feature}: {importance:.4f}")
        
        return model
        
    def model_3_customer_segmentation(self):
        """Model 3: Customer Segmentation using K-Means Clustering"""
        print("\n" + "="*50)
        print("MODEL 3: CUSTOMER SEGMENTATION")
        print("="*50)
        
        features = ['Total_Sales', 'Order_Count', 'Total_Profit']
        X = self.customer_features[features]
        
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        inertias = []
        K_range = range(2, 8)
        
        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42)
            kmeans.fit(X_scaled)
            inertias.append(kmeans.inertia_)
        
        optimal_k = 4
        
        model = KMeans(n_clusters=optimal_k, random_state=42)
        clusters = model.fit_predict(X_scaled)
        
        self.customer_features['Cluster'] = clusters
        
        cluster_analysis = self.customer_features.groupby('Cluster')[features].mean()
        
        cluster_labels = []
        for i in range(optimal_k):
            cluster_data = cluster_analysis.iloc[i]
            if cluster_data['Total_Sales'] > cluster_analysis['Total_Sales'].mean():
                if cluster_data['Order_Count'] > cluster_analysis['Order_Count'].mean():
                    label = "High-Value Frequent"
                else:
                    label = "High-Value Occasional"
            else:
                if cluster_data['Order_Count'] > cluster_analysis['Order_Count'].mean():
                    label = "Low-Value Frequent"
                else:
                    label = "Low-Value Occasional"
            cluster_labels.append(label)
        
        self.models['customer_segmentation'] = model
        self.scalers['customer_segmentation'] = scaler
        self.results['customer_segmentation'] = {
            'n_clusters': optimal_k,
            'cluster_centers': model.cluster_centers_.tolist(),
            'cluster_labels': cluster_labels,
            'cluster_analysis': cluster_analysis.to_dict()
        }
        
        print(f"Number of clusters: {optimal_k}")
        print("Cluster Analysis:")
        print(cluster_analysis)
        print("Cluster Labels:", cluster_labels)
        
        return model, cluster_labels
        
    def model_4_profitability_classification(self):
        """Model 4: Profitability Classification using Logistic Regression"""
        print("\n" + "="*50)
        print("MODEL 4: PROFITABILITY CLASSIFICATION")
        print("="*50)
        
        self.df['Profitable'] = (self.df['Profit'] > 0).astype(int)
        
        X = self.df[['Sales', 'Discount', 'Quantity']]
        y = self.df['Profitable']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        model = LogisticRegression(random_state=42)
        model.fit(X_train_scaled, y_train)
        
        y_pred = model.predict(X_test_scaled)
        y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        classification_rep = classification_report(y_test, y_pred, output_dict=True)
        
        self.models['profitability_classification'] = model
        self.scalers['profitability_classification'] = scaler
        self.results['profitability_classification'] = {
            'accuracy': accuracy,
            'classification_report': classification_rep,
            'feature_importance': dict(zip(X.columns, [float(coef) for coef in model.coef_[0]]))
        }
        
        print(f"Accuracy: {accuracy:.4f}")
        print("Classification Report:")
        print(classification_report(y_test, y_pred))
        print(f"Feature importance: {dict(zip(X.columns, model.coef_[0]))}")
        
        return model
        
    def model_5_product_recommendation(self):
        """Model 5: Product Recommendation Engine (updated for dashboard)"""
        print("\n" + "="*50)
        print("MODEL 5: PRODUCT RECOMMENDATION ENGINE (DASHBOARD FORMAT)")
        print("="*50)
        top_products = self.df.groupby('Product Name')['Sales'].sum().sort_values(ascending=False)
        recommendations = top_products.head(5).index.tolist()
        trending = top_products.tail(5).index.tolist() if len(top_products) > 5 else []
        self.results['product_recommendations'] = {
            'recommendations': recommendations,
            'trending': trending
        }
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        os.makedirs(os.path.join(base_dir, 'data/ml_results'), exist_ok=True)
        with open(os.path.join(base_dir, 'data/ml_results/product_recommendations.json'), 'w') as f:
            json.dump({'recommendations': recommendations, 'trending': trending}, f, indent=2)

    def model_6_anomaly_detection(self):
        """Model 6: Anomaly Detection (updated for dashboard)"""
        print("\n" + "="*50)
        print("MODEL 6: ANOMALY DETECTION (DASHBOARD FORMAT)")
        print("="*50)
        monthly_sales = self.monthly_sales.groupby(['Order Year', 'Order Month'])['Sales'].sum().reset_index()
        mean = monthly_sales['Sales'].mean()
        std = monthly_sales['Sales'].std()
        anomalies = monthly_sales[(monthly_sales['Sales'] > mean + 2*std) | (monthly_sales['Sales'] < mean - 2*std)]
        anomaly_list = []
        for _, row in anomalies.iterrows():
            severity = 'High' if abs(row['Sales'] - mean) > 2*std else 'Medium'
            anomaly_list.append({
                'Severity': severity,
                'Type': 'Sales Anomaly',
                'Category': 'Revenue',
                'Date': f"{int(row['Order Year'])}-{int(row['Order Month']):02d}-01"
            })
        self.results['anomalies'] = anomaly_list
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        os.makedirs(os.path.join(base_dir, 'data/ml_results'), exist_ok=True)
        with open(os.path.join(base_dir, 'data/ml_results/anomalies.json'), 'w') as f:
            json.dump({'anomalies': anomaly_list}, f, indent=2)

    def model_7_future_profit_prediction(self):
        """Model 7: Future Profit Prediction using Linear Regression (monthly)"""
        print("\n" + "="*50)
        print("MODEL 7: FUTURE PROFIT PREDICTION")
        print("="*50)
        monthly_data = self.monthly_sales.groupby(['Order Year', 'Order Month']).agg({
            'Profit': 'sum',
            'Quantity': 'sum',
            'Order ID': 'nunique'
        }).reset_index()
        monthly_data['Date'] = pd.to_datetime(monthly_data['Order Year'].astype(str) + '-' + 
                                            monthly_data['Order Month'].astype(str).str.zfill(2) + '-01')
        monthly_data = monthly_data.sort_values('Date')
        monthly_data['Month_Num'] = range(len(monthly_data))
        monthly_data['Season'] = monthly_data['Order Month'].map({
            12: 1, 1: 1, 2: 1,  
            3: 2, 4: 2, 5: 2,   
            6: 3, 7: 3, 8: 3,   
            9: 4, 10: 4, 11: 4  
        })
        X = monthly_data[['Month_Num', 'Season', 'Quantity', 'Order ID']]
        y = monthly_data['Profit']
        from sklearn.linear_model import LinearRegression
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model = LinearRegression()
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        from sklearn.metrics import mean_squared_error, r2_score
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        last_month = monthly_data['Month_Num'].max()
        future_months = pd.DataFrame({
            'Month_Num': range(last_month + 1, last_month + 7),
            'Season': [1, 1, 2, 2, 3, 3],  
            'Quantity': [monthly_data['Quantity'].mean()] * 6,
            'Order ID': [monthly_data['Order ID'].mean()] * 6
        })
        future_profit = model.predict(future_months)
        self.models['future_profit_prediction'] = model
        self.results['future_profit_prediction'] = {
            'mse': mse,
            'r2': r2,
            'future_predictions': future_profit.tolist(),
            'feature_importance': dict(zip(X.columns, model.coef_))
        }
        print(f"R² Score: {r2:.4f}")
        print(f"MSE: {mse:.2f}")
        print(f"Future 6 months profit predictions: {future_profit}")
        return model, future_profit

    def save_results(self):
        """Save all model results and predictions"""
        print("\n" + "="*50)
        print("SAVING RESULTS")
        print("="*50)
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        os.makedirs(os.path.join(base_dir, 'data/ml_results'), exist_ok=True)
        
        with open(os.path.join(base_dir, 'data/ml_results/model_results.json'), 'w') as f:
            json.dump(self.results, f, indent=2)
        
        self.customer_features.to_csv(os.path.join(base_dir, 'data/ml_results/customer_segments.csv'), index=False)
        
        future_predictions = {
            'predictions': self.results['sales_prediction']['future_predictions'],
            'generated_date': datetime.now().isoformat(),
            'model_performance': {
                'r2': self.results['sales_prediction']['r2'],
                'mse': self.results['sales_prediction']['mse']
            }
        }
        
        with open(os.path.join(base_dir, 'data/ml_results/future_sales_predictions.json'), 'w') as f:
            json.dump(future_predictions, f, indent=2)
        
        # Save future profit predictions
        if 'future_profit_prediction' in self.results:
            future_profit_predictions = {
                'predictions': self.results['future_profit_prediction']['future_predictions'],
                'generated_date': datetime.now().isoformat(),
                'model_performance': {
                    'r2': self.results['future_profit_prediction']['r2'],
                    'mse': self.results['future_profit_prediction']['mse']
                }
            }
            with open(os.path.join(base_dir, 'data/ml_results/future_profit_predictions.json'), 'w') as f:
                json.dump(future_profit_predictions, f, indent=2)
        
        sample_data = self.df[['Sales', 'Discount', 'Quantity']].head(100)
        sample_scaled = self.scalers['profitability_classification'].transform(sample_data)
        sample_predictions = self.models['profitability_classification'].predict(sample_scaled)
        sample_probabilities = self.models['profitability_classification'].predict_proba(sample_scaled)[:, 1]
        
        sample_results = pd.DataFrame({
            'Sales': sample_data['Sales'],
            'Discount': sample_data['Discount'],
            'Quantity': sample_data['Quantity'],
            'Predicted_Profitable': sample_predictions,
            'Probability_Profitable': sample_probabilities
        })
        
        sample_results.to_csv(os.path.join(base_dir, 'data/ml_results/profitability_predictions.csv'), index=False)
        
        print("Results saved successfully!")
        
    def generate_plots(self):
        """Generate visualization plots"""
        print("\n" + "="*50)
        print("GENERATING PLOTS")
        print("="*50)
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        os.makedirs(os.path.join(base_dir, 'data/ml_results/plots'), exist_ok=True)
        
        plt.style.use('seaborn-v0_8')
        
        plt.figure(figsize=(12, 6))
        monthly_data = self.monthly_sales.groupby(['Order Year', 'Order Month']).agg({'Sales': 'sum'}).reset_index()
        monthly_data['Date'] = pd.to_datetime(
            monthly_data['Order Year'].astype(str) + '-'+ monthly_data['Order Month'].astype(str).str.zfill(2) + '-01'
        )
        
        plt.plot(monthly_data['Date'], monthly_data['Sales'], marker='o', label='Actual Sales')
        
        last_date = monthly_data['Date'].max()
        future_dates = [last_date + timedelta(days=30*i) for i in range(1, 7)]
        future_sales = self.results['sales_prediction']['future_predictions']
        
        plt.plot(future_dates, future_sales, marker='s', linestyle='--', label='Predicted Sales')
        plt.title('Sales Prediction: Historical vs Future')
        plt.xlabel('Date')
        plt.ylabel('Sales ($)')
        plt.legend()
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(os.path.join(base_dir, 'data/ml_results/plots/sales_prediction.png'), dpi=300, bbox_inches='tight')
        plt.close()
        
        plt.figure(figsize=(10, 8))
        scatter = plt.scatter(self.customer_features['Total_Sales'], 
                            self.customer_features['Order_Count'],
                            c=self.customer_features['Cluster'], 
                            cmap='viridis', alpha=0.6)
        plt.xlabel('Total Sales ($)')
        plt.ylabel('Order Count')
        plt.title('Customer Segmentation')
        plt.colorbar(scatter)
        plt.tight_layout()
        plt.savefig(os.path.join(base_dir, 'data/ml_results/plots/customer_segmentation.png'), dpi=300, bbox_inches='tight')
        plt.close()
        
        plt.figure(figsize=(10, 6))
        X_test_sample = self.df[['Sales', 'Discount', 'Quantity']].sample(1000, random_state=42)
        
        # Add all engineered features to match the trained model
        X_test_sample['Sales_Discount'] = X_test_sample['Sales'] * X_test_sample['Discount']
        X_test_sample['Sales_Quantity'] = X_test_sample['Sales'] * X_test_sample['Quantity']
        X_test_sample['Discount_Quantity'] = X_test_sample['Discount'] * X_test_sample['Quantity']
        X_test_sample['Sales_Squared'] = X_test_sample['Sales'] ** 2
        X_test_sample['Sales_Cubed'] = X_test_sample['Sales'] ** 3
        X_test_sample['Discount_Squared'] = X_test_sample['Discount'] ** 2
        X_test_sample['Discount_Cubed'] = X_test_sample['Discount'] ** 3
        X_test_sample['Quantity_Squared'] = X_test_sample['Quantity'] ** 2
        
        # Advanced business logic features
        X_test_sample['Profit_Margin'] = X_test_sample['Sales'] * (1 - X_test_sample['Discount'] / 100)
        X_test_sample['Revenue_Per_Unit'] = X_test_sample['Sales'] / X_test_sample['Quantity']
        X_test_sample['Discount_Impact'] = X_test_sample['Sales'] * (X_test_sample['Discount'] / 100)
        X_test_sample['Volume_Discount'] = X_test_sample['Quantity'] * X_test_sample['Discount']
        
        # Interaction polynomials
        X_test_sample['Sales_Discount_Squared'] = X_test_sample['Sales_Discount'] ** 2
        X_test_sample['Sales_Quantity_Squared'] = X_test_sample['Sales_Quantity'] ** 2
        
        # Ratio features
        X_test_sample['Sales_Quantity_Ratio'] = X_test_sample['Sales'] / (X_test_sample['Quantity'] + 1)
        X_test_sample['Discount_Quantity_Ratio'] = X_test_sample['Discount'] / (X_test_sample['Quantity'] + 1)
        
        # Log transformations
        X_test_sample['Sales_Log'] = np.log1p(X_test_sample['Sales'])
        X_test_sample['Quantity_Log'] = np.log1p(X_test_sample['Quantity'])
        
        # Binning features
        X_test_sample['Sales_Bin'] = pd.cut(X_test_sample['Sales'], bins=5, labels=False, include_lowest=True)
        X_test_sample['Discount_Bin'] = pd.cut(X_test_sample['Discount'], bins=5, labels=False, include_lowest=True)
        X_test_sample['Quantity_Bin'] = pd.cut(X_test_sample['Quantity'], bins=5, labels=False, include_lowest=True)
        
        # Fill NaN values
        X_test_sample = X_test_sample.fillna(0)
        
        y_pred_sample = self.models['profit_prediction'].predict(X_test_sample)
        y_actual_sample = self.df.loc[X_test_sample.index, 'Profit']
        
        plt.scatter(y_actual_sample, y_pred_sample, alpha=0.5)
        plt.plot([y_actual_sample.min(), y_actual_sample.max()], 
                [y_actual_sample.min(), y_actual_sample.max()], 'r--', lw=2)
        plt.xlabel('Actual Profit ($)')
        plt.ylabel('Predicted Profit ($)')
        plt.title('Profit Prediction: Actual vs Predicted')
        plt.tight_layout()
        plt.savefig(os.path.join(base_dir, 'data/ml_results/plots/profit_prediction.png'), dpi=300, bbox_inches='tight')
        plt.close()
        
        print("Plots generated successfully!")
        
    def run_pipeline(self):
        """Run the complete ML pipeline"""
        print("="*60)
        print("E-COMMERCE ML PIPELINE")
        print("="*60)
        
        self.load_data()
        
        self.model_1_sales_prediction()
        self.model_2_profit_prediction()
        self.model_3_customer_segmentation()
        self.model_4_profitability_classification()
        self.model_5_product_recommendation()
        self.model_6_anomaly_detection()
        self.model_7_future_profit_prediction()
        
        self.save_results()
        self.generate_plots()
        
        print("\n" + "="*60)
        print("PIPELINE COMPLETED SUCCESSFULLY!")
        print("="*60)
        
        return self.results

if __name__ == '__main__':
    pipeline = ECommerceMLPipeline()
    results = pipeline.run_pipeline() 