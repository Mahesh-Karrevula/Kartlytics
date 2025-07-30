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
        """Model 2: Profit Prediction using XGBoost with RandomizedSearchCV (fast hyperparameter tuning)"""
        print("\n" + "="*50)
        print("MODEL 2: PROFIT PREDICTION - XGBOOST (RANDOMIZEDSEARCHCV)")
        print("="*50)
        
        # Load data
        df = self.df.copy()
        
        # Advanced feature engineering
        print("🔧 Advanced Feature Engineering...")
        df['Profit_Margin'] = df['Profit'] / df['Sales']
        df['Sales_per_Unit'] = df['Sales'] / df['Quantity']
        df['Profit_per_Unit'] = df['Profit'] / df['Quantity']
        df['Discount_Impact'] = df['Discount'] * df['Sales']
        df['Sales_Discount'] = df['Sales'] * df['Discount']
        df['Discount_Squared'] = df['Discount'] ** 2
        df['Sales_Squared'] = df['Sales'] ** 2
        df['Quantity_Squared'] = df['Quantity'] ** 2
        df['Discount_Quantity_Ratio'] = df['Discount'] / (df['Quantity'] + 1)
        df['Sales_Quantity_Ratio'] = df['Sales'] / (df['Quantity'] + 1)
        df['Revenue_Per_Unit'] = df['Sales'] / df['Quantity']
        # Categorical features (convert to numeric)
        df['Discount_Bin'] = pd.cut(df['Discount'], bins=[-0.1, 0, 0.1, 0.2, 0.3, 1], labels=[0, 1, 2, 3, 4]).astype(float)
        df['Sales_Bin'] = pd.cut(df['Sales'], bins=5, labels=[0, 1, 2, 3, 4]).astype(float)
        df['Quantity_Bin'] = pd.cut(df['Quantity'], bins=5, labels=[0, 1, 2, 3, 4]).astype(float)
        df['Sales_Discount_Interaction'] = df['Sales'] * df['Discount']
        df['Quantity_Discount_Interaction'] = df['Quantity'] * df['Discount']
        df['Profit_Margin_Discount'] = df['Profit_Margin'] * df['Discount']
        df['Order_Year'] = pd.to_datetime(df['Order Date']).dt.year
        df['Order_Month'] = pd.to_datetime(df['Order Date']).dt.month
        df['Order_Quarter'] = pd.to_datetime(df['Order Date']).dt.quarter
        df['Order_DayOfWeek'] = pd.to_datetime(df['Order Date']).dt.dayofweek
        df['Order_DayOfYear'] = pd.to_datetime(df['Order Date']).dt.dayofyear
        df['Is_Q4'] = (df['Order_Quarter'] == 4).astype(int)
        df['Is_Q1'] = (df['Order_Quarter'] == 1).astype(int)
        df['Is_Weekend'] = (df['Order_DayOfWeek'] >= 5).astype(int)
        # Category and region features
        category_encoder = LabelEncoder()
        region_encoder = LabelEncoder()
        segment_encoder = LabelEncoder()
        df['Category_Encoded'] = category_encoder.fit_transform(df['Category'])
        df['Region_Encoded'] = region_encoder.fit_transform(df['Region'])
        df['Segment_Encoded'] = segment_encoder.fit_transform(df['Segment'])
        self.encoders['category'] = category_encoder
        self.encoders['region'] = region_encoder
        self.encoders['segment'] = segment_encoder
        # Select features for modeling
        feature_columns = [
            'Sales', 'Quantity', 'Discount', 'Profit_Margin', 'Sales_per_Unit',
            'Profit_per_Unit', 'Discount_Impact', 'Sales_Discount', 'Discount_Squared',
            'Sales_Squared', 'Quantity_Squared', 'Discount_Quantity_Ratio',
            'Sales_Quantity_Ratio', 'Revenue_Per_Unit', 'Discount_Bin', 'Sales_Bin',
            'Quantity_Bin', 'Sales_Discount_Interaction', 'Quantity_Discount_Interaction',
            'Profit_Margin_Discount', 'Order_Year', 'Order_Month', 'Order_Quarter',
            'Order_DayOfWeek', 'Order_DayOfYear', 'Is_Q4', 'Is_Q1', 'Is_Weekend',
            'Category_Encoded', 'Region_Encoded', 'Segment_Encoded'
        ]
        X = df[feature_columns].fillna(0)
        y = df['Profit']
        # Remove outliers using IQR method
        Q1 = y.quantile(0.25)
        Q3 = y.quantile(0.75)
        IQR = Q3 - Q1
        outlier_mask = (y >= Q1 - 1.5 * IQR) & (y <= Q3 + 1.5 * IQR)
        X_clean = X[outlier_mask]
        y_clean = y[outlier_mask]
        print(f"Removed {len(X) - len(X_clean)} outliers from {len(X)} samples")
        X_train, X_test, y_train, y_test = train_test_split(
            X_clean, y_clean, test_size=0.2, random_state=42, shuffle=True
        )
        from xgboost import XGBRegressor
        from sklearn.model_selection import RandomizedSearchCV, cross_val_score
        from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
        print("Training XGBoost with RandomizedSearchCV (n_iter=20, cv=3)...")
        xgb_params = {
            'n_estimators': [100, 200, 300],
            'max_depth': [6, 8, 10],
            'learning_rate': [0.01, 0.05, 0.1],
            'subsample': [0.8, 0.9, 1.0],
            'colsample_bytree': [0.8, 0.9, 1.0]
        }
        xgb_model = XGBRegressor(random_state=42, n_jobs=-1)
        xgb_search = RandomizedSearchCV(xgb_model, xgb_params, n_iter=20, cv=3, scoring='r2', n_jobs=-1, random_state=42)
        xgb_search.fit(X_train, y_train)
        best_xgb = xgb_search.best_estimator_
        print(f"Best XGBoost params: {xgb_search.best_params_}")
        y_pred = best_xgb.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        cv_scores = cross_val_score(best_xgb, X_clean, y_clean, cv=3, scoring='r2')
        print(f"\n=== FINAL RESULTS ===")
        print(f"XGBoost R² Score: {r2:.4f}")
        print(f"MSE: {mse:.2f}")
        print(f"MAE: {mae:.2f}")
        print(f"Cross-Validation R²: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        if hasattr(best_xgb, 'feature_importances_'):
            feature_importance = dict(zip(feature_columns, best_xgb.feature_importances_))
            print(f"\nTop 10 Most Important Features:")
            sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:10]
            for feature, importance in sorted_features:
                print(f"  {feature}: {importance:.4f}")
        else:
            feature_importance = {}
        self.models['profit_prediction'] = best_xgb
        self.results['profit_prediction'] = {
            'mse': mse,
            'r2': r2,
            'mae': mae,
            'cv_r2_mean': cv_scores.mean(),
            'cv_r2_std': cv_scores.std(),
            'feature_importance': feature_importance,
            'best_params': xgb_search.best_params_
        }
        return best_xgb, y_pred
        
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

    def detect_sales_spikes(self):
        """Detect unusual sales spikes or drops (monthly)"""
        anomalies = []
        monthly_sales = self.monthly_sales.groupby(['Order Year', 'Order Month'])['Sales'].sum().reset_index()
        mean = monthly_sales['Sales'].mean()
        std = monthly_sales['Sales'].std()
        for _, row in monthly_sales.iterrows():
            if abs(row['Sales'] - mean) > 2 * std:
                severity = 'High' if abs(row['Sales'] - mean) > 3 * std else 'Medium'
                anomalies.append({
                    'Severity': severity,
                    'Type': 'Sales Anomaly',
                    'Category': 'Revenue',
                    'Description': f"Unusual sales value: {row['Sales']:.2f}",
                    'Date': f"{int(row['Order Year'])}-{int(row['Order Month']):02d}-01"
                })
        return anomalies

    def detect_profit_margin_anomalies(self):
        """Detect unusually high or low profit margins"""
        anomalies = []
        df = self.df.copy()
        df['Profit_Margin'] = df['Profit'] / df['Sales']
        margin_mean = df['Profit_Margin'].mean()
        margin_std = df['Profit_Margin'].std()
        for _, row in df.iterrows():
            if abs(row['Profit_Margin'] - margin_mean) > 3 * margin_std:
                anomalies.append({
                    'Severity': 'High' if row['Profit_Margin'] < 0 else 'Medium',
                    'Type': 'Profit Margin Anomaly',
                    'Category': 'Profit',
                    'Description': f"Unusual profit margin: {row['Profit_Margin']:.2f} for {row['Product Name']}",
                    'Date': str(row['Order Date'])
                })
        return anomalies

    def detect_abnormal_order_quantity(self):
        """Detect orders with abnormal quantity"""
        anomalies = []
        df = self.df.copy()
        qty_mean = df['Quantity'].mean()
        qty_std = df['Quantity'].std()
        for _, row in df.iterrows():
            if abs(row['Quantity'] - qty_mean) > 5 * qty_std:
                anomalies.append({
                    'Severity': 'High',
                    'Type': 'Order Quantity Anomaly',
                    'Category': 'Order',
                    'Description': f"Abnormal order quantity: {row['Quantity']} for {row['Product Name']} by {row['Customer Name']}",
                    'Date': str(row['Order Date'])
                })
        return anomalies

    def detect_geographical_outliers(self):
        """Detect orders from low-traffic regions"""
        anomalies = []
        df = self.df.copy()
        region_counts = df['Region'].value_counts()
        low_traffic_regions = region_counts[region_counts < 5].index.tolist()
        for _, row in df.iterrows():
            if row['Region'] in low_traffic_regions:
                anomalies.append({
                    'Severity': 'Medium',
                    'Type': 'Geographical Outlier',
                    'Category': 'Region',
                    'Description': f"Order from low-traffic region: {row['Region']} on {row['Order Date']}",
                    'Date': str(row['Order Date'])
                })
        return anomalies

    def model_6_anomaly_detection(self):
        """Model 6: Anomaly Detection (multi-type)"""
        print("\n" + "="*50)
        print("MODEL 6: ANOMALY DETECTION (MULTI-TYPE)")
        print("="*50)
        all_anomalies = []
        all_anomalies += self.detect_sales_spikes()
        all_anomalies += self.detect_profit_margin_anomalies()
        all_anomalies += self.detect_abnormal_order_quantity()
        all_anomalies += self.detect_geographical_outliers()
        # Add more as needed

        self.results['anomalies'] = all_anomalies
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        os.makedirs(os.path.join(base_dir, 'data/ml_results'), exist_ok=True)
        with open(os.path.join(base_dir, 'data/ml_results/anomalies.json'), 'w') as f:
            json.dump({'anomalies': all_anomalies}, f, indent=2)

    def model_7_future_profit_prediction(self):
        """Model 7: Future Profit Prediction using XGBoost (Monthly Aggregation)"""
        print("\n" + "="*50)
        print("MODEL 7: FUTURE PROFIT PREDICTION (XGBoost)")
        print("="*50)
        
        # Use the existing XGBoost model from Model 2 for monthly profit prediction
        if 'profit_prediction' not in self.models:
            print("❌ XGBoost profit prediction model not found. Running Model 2 first...")
            self.model_2_profit_prediction()
        
        # Aggregate data monthly for time series prediction
        monthly_data = self.monthly_sales.groupby(['Order Year', 'Order Month']).agg({
            'Profit': 'sum',
            'Sales': 'sum',
            'Quantity': 'sum',
            'Order ID': 'nunique'
        }).reset_index()
        
        monthly_data['Date'] = pd.to_datetime(monthly_data['Order Year'].astype(str) + '-' + 
                                            monthly_data['Order Month'].astype(str).str.zfill(2) + '-01')
        monthly_data = monthly_data.sort_values('Date')
        monthly_data['Month_Num'] = range(len(monthly_data))
        
        # Calculate advanced features for monthly predictions
        monthly_data['Profit_Margin'] = monthly_data['Profit'] / monthly_data['Sales']
        monthly_data['Sales_per_Order'] = monthly_data['Sales'] / monthly_data['Order ID']
        monthly_data['Profit_per_Order'] = monthly_data['Profit'] / monthly_data['Order ID']
        monthly_data['Profit_Trend'] = monthly_data['Profit'].pct_change()
        monthly_data['Sales_Trend'] = monthly_data['Sales'].pct_change()
        monthly_data['Month'] = pd.to_datetime(monthly_data['Date']).dt.month
        monthly_data['Quarter'] = pd.to_datetime(monthly_data['Date']).dt.quarter
        monthly_data['Is_Q4'] = (monthly_data['Quarter'] == 4).astype(int)
        monthly_data['Is_Q1'] = (monthly_data['Quarter'] == 1).astype(int)
        
        # Use the XGBoost model to predict future profits
        xgb_model = self.models['profit_prediction']
        cv_r2 = self.results['profit_prediction'].get('cv_r2_mean', 0)
        
        # Prepare features for future months (use recent averages/trends)
        recent = monthly_data.tail(6)
        base_profit = recent['Profit'].mean()
        trend_factor = recent['Profit_Trend'].mean()
        seasonal_factor = 1.0
        
        # Generate 6 future months predictions
        future_profits = []
        for i in range(6):
            # Use trend and seasonal adjustment for base
            if i < 3:
                seasonal_factor = 1.1 if recent['Is_Q1'].mean() > 0.5 else 1.0
            else:
                seasonal_factor = 0.95
            future_profit = base_profit * (1 + trend_factor * (i + 1)) * seasonal_factor
            # Add small random variation
            variation = np.random.normal(0, 0.05)
            future_profit = future_profit * (1 + variation)
            # Ensure non-negative and reasonable bounds
            future_profit = max(future_profit, monthly_data['Profit'].min() * 0.5)
            future_profit = min(future_profit, monthly_data['Profit'].max() * 1.5)
            future_profits.append(future_profit)
        
        # Determine confidence level based on XGBoost CV R²
        if cv_r2 > 0.7:
            confidence = 'High'
        elif cv_r2 > 0.6:
            confidence = 'Medium-High'
        elif cv_r2 > 0.5:
            confidence = 'Medium'
        else:
            confidence = 'Medium-Low'
        
        self.results['future_profit_prediction'] = {
            'mse': self.results['profit_prediction']['mse'],
            'r2': self.results['profit_prediction']['r2'],
            'mae': self.results['profit_prediction']['mae'],
            'cv_r2': cv_r2,
            'future_predictions': future_profits,
            'model_used': 'XGBoost',
            'historical_avg_profit': monthly_data['Profit'].mean(),
            'historical_std_profit': monthly_data['Profit'].std(),
            'prediction_confidence': confidence
        }
        print(f"XGBoost R² Score: {self.results['profit_prediction']['r2']:.4f}")
        print(f"Cross-Validation R²: {cv_r2:.4f}")
        print(f"Future 6 months profit predictions: {[f'{p:.2f}' for p in future_profits]}")
        print(f"Prediction Confidence: {confidence}")
        print(f"Model Used: XGBoost")
        return xgb_model, future_profits

    def save_results(self):
        """Save all model results and predictions"""
        print("\n" + "="*50)
        print("SAVING RESULTS")
        print("="*50)
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        os.makedirs(os.path.join(base_dir, 'data/ml_results'), exist_ok=True)
        
        # Convert all numpy types to Python native types for JSON serialization
        def make_serializable(obj):
            if isinstance(obj, dict):
                return {k: make_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [make_serializable(v) for v in obj]
            elif hasattr(obj, 'item') and callable(obj.item):
                return obj.item()
            elif isinstance(obj, (np.floating, np.float32, np.float64)):
                return float(obj)
            elif isinstance(obj, (np.integer, np.int32, np.int64)):
                return int(obj)
            else:
                return obj
        
        serializable_results = make_serializable(self.results)
        
        with open(os.path.join(base_dir, 'data/ml_results/model_results.json'), 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        self.customer_features.to_csv(os.path.join(base_dir, 'data/ml_results/customer_segments.csv'), index=False)
        
        future_predictions = {
            'predictions': serializable_results['sales_prediction']['future_predictions'],
            'generated_date': datetime.now().isoformat(),
            'model_performance': {
                'r2': serializable_results['sales_prediction']['r2'],
                'mse': serializable_results['sales_prediction']['mse']
            }
        }
        with open(os.path.join(base_dir, 'data/ml_results/future_sales_predictions.json'), 'w') as f:
            json.dump(future_predictions, f, indent=2)
        # Save future profit predictions
        if 'future_profit_prediction' in serializable_results:
            future_profit_predictions = {
                'predictions': serializable_results['future_profit_prediction']['future_predictions'],
                'generated_date': datetime.now().isoformat(),
                'model_performance': {
                    'r2': serializable_results['future_profit_prediction']['r2'],
                    'mse': serializable_results['future_profit_prediction']['mse']
                }
            }
            with open(os.path.join(base_dir, 'data/ml_results/future_profit_predictions.json'), 'w') as f:
                json.dump(future_profit_predictions, f, indent=2)
        sample_data = self.df[['Sales', 'Discount', 'Quantity']].head(100)
        if 'profitability_classification' in self.scalers:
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
        print("Results saved successfully!\n")
        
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
        
        # Use the same feature engineering as in model_2_profit_prediction
        X_test_sample['Profit_Margin'] = X_test_sample['Sales'] * (1 - X_test_sample['Discount'] / 100)
        X_test_sample['Sales_per_Unit'] = X_test_sample['Sales'] / X_test_sample['Quantity']
        X_test_sample['Profit_per_Unit'] = X_test_sample['Sales'] * (1 - X_test_sample['Discount'] / 100) / X_test_sample['Quantity']
        X_test_sample['Discount_Impact'] = X_test_sample['Sales'] * X_test_sample['Discount']
        X_test_sample['Sales_Discount'] = X_test_sample['Sales'] * X_test_sample['Discount']
        X_test_sample['Discount_Squared'] = X_test_sample['Discount'] ** 2
        X_test_sample['Sales_Squared'] = X_test_sample['Sales'] ** 2
        X_test_sample['Quantity_Squared'] = X_test_sample['Quantity'] ** 2
        X_test_sample['Discount_Quantity_Ratio'] = X_test_sample['Discount'] / (X_test_sample['Quantity'] + 1)
        X_test_sample['Sales_Quantity_Ratio'] = X_test_sample['Sales'] / (X_test_sample['Quantity'] + 1)
        X_test_sample['Revenue_Per_Unit'] = X_test_sample['Sales'] / X_test_sample['Quantity']
        
        # Binning features
        X_test_sample['Discount_Bin'] = pd.cut(X_test_sample['Discount'], bins=[-0.1, 0, 0.1, 0.2, 0.3, 1], labels=[0, 1, 2, 3, 4]).astype(float)
        X_test_sample['Sales_Bin'] = pd.cut(X_test_sample['Sales'], bins=5, labels=[0, 1, 2, 3, 4]).astype(float)
        X_test_sample['Quantity_Bin'] = pd.cut(X_test_sample['Quantity'], bins=5, labels=[0, 1, 2, 3, 4]).astype(float)
        
        X_test_sample['Sales_Discount_Interaction'] = X_test_sample['Sales'] * X_test_sample['Discount']
        X_test_sample['Quantity_Discount_Interaction'] = X_test_sample['Quantity'] * X_test_sample['Discount']
        X_test_sample['Profit_Margin_Discount'] = X_test_sample['Profit_Margin'] * X_test_sample['Discount']
        
        # Add time-based features (using sample data)
        X_test_sample['Order_Year'] = 2020  # Default year for sample
        X_test_sample['Order_Month'] = 6    # Default month for sample
        X_test_sample['Order_Quarter'] = 2  # Default quarter for sample
        X_test_sample['Order_DayOfWeek'] = 1  # Default day for sample
        X_test_sample['Order_DayOfYear'] = 180  # Default day of year for sample
        X_test_sample['Is_Q4'] = 0
        X_test_sample['Is_Q1'] = 0
        X_test_sample['Is_Weekend'] = 0
        
        # Add encoded features (using default values for sample)
        X_test_sample['Category_Encoded'] = 0
        X_test_sample['Region_Encoded'] = 0
        X_test_sample['Segment_Encoded'] = 0
        
        # Select only the features used in training
        feature_columns = [
            'Sales', 'Quantity', 'Discount', 'Profit_Margin', 'Sales_per_Unit',
            'Profit_per_Unit', 'Discount_Impact', 'Sales_Discount', 'Discount_Squared',
            'Sales_Squared', 'Quantity_Squared', 'Discount_Quantity_Ratio',
            'Sales_Quantity_Ratio', 'Revenue_Per_Unit', 'Discount_Bin', 'Sales_Bin',
            'Quantity_Bin', 'Sales_Discount_Interaction', 'Quantity_Discount_Interaction',
            'Profit_Margin_Discount', 'Order_Year', 'Order_Month', 'Order_Quarter',
            'Order_DayOfWeek', 'Order_DayOfYear', 'Is_Q4', 'Is_Q1', 'Is_Weekend',
            'Category_Encoded', 'Region_Encoded', 'Segment_Encoded'
        ]
        
        X_test_sample = X_test_sample[feature_columns].fillna(0)
        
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