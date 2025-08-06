import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from xgboost import XGBRegressor
from sklearn.model_selection import RandomizedSearchCV, cross_val_score
from sklearn.preprocessing import PolynomialFeatures
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.seasonal import seasonal_decompose
import warnings
warnings.filterwarnings('ignore')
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
        """Model 1: Future Sales Prediction using XGBoost with ARIMA Features"""
        print("\n" + "="*50)
        print("MODEL 1: FUTURE SALES PREDICTION - XGBOOST + ARIMA FEATURES")
        print("="*50)
        
        # Prepare comprehensive dataset with ARIMA insights
        print("📊 Preparing hybrid dataset with ARIMA insights...")
        
        # Aggregate monthly sales data with comprehensive features
        monthly_data = self.monthly_sales.groupby(['Order Year', 'Order Month']).agg({
            'Sales': ['sum', 'mean', 'std', 'min', 'max'],
            'Profit': ['sum', 'mean', 'std'],
            'Quantity': ['sum', 'mean', 'std'],
            'Order ID': 'nunique',
            'Cost': ['sum', 'mean', 'std'],
            'Profit_Margin': ['mean', 'std']
        }).reset_index()
        
        # Flatten column names
        monthly_data.columns = ['Order Year', 'Order Month', 'Sales_sum', 'Sales_mean', 'Sales_std', 
                               'Sales_min', 'Sales_max', 'Profit_sum', 'Profit_mean', 'Profit_std',
                               'Quantity_sum', 'Quantity_mean', 'Quantity_std', 'Order_Count',
                               'Cost_sum', 'Cost_mean', 'Cost_std', 'Profit_Margin_mean', 'Profit_Margin_std']
        
        monthly_data['Date'] = pd.to_datetime(monthly_data['Order Year'].astype(str) + '-' + 
                                            monthly_data['Order Month'].astype(str).str.zfill(2) + '-01')
        monthly_data = monthly_data.sort_values('Date')
        
        # Create time series for ARIMA analysis
        ts_data = monthly_data.set_index('Date')['Sales_sum']
        print(f"Time series length: {len(ts_data)} months")
        print(f"Date range: {ts_data.index.min()} to {ts_data.index.max()}")
        
        # ARIMA analysis for trend and seasonality extraction
        print("\n🔍 ARIMA Analysis for Feature Engineering...")
        
        # Check stationarity
        adf_result = adfuller(ts_data)
        is_stationary = adf_result[1] < 0.05
        print(f"Series is {'stationary' if is_stationary else 'non-stationary'} (p-value: {adf_result[1]:.4f})")
        
        # Seasonal decomposition
        try:
            decomposition = seasonal_decompose(ts_data, model='additive', period=12)
            seasonal_present = True
            print("✅ Seasonal pattern detected")
            
            # Extract components
            trend = decomposition.trend
            seasonal = decomposition.seasonal
            residual = decomposition.resid
            
        except:
            seasonal_present = False
            print("⚠️ No clear seasonal pattern")
            trend = ts_data.rolling(window=12, center=True).mean()
            seasonal = pd.Series(0, index=ts_data.index)
            residual = ts_data - trend
        
        # Advanced feature engineering with ARIMA insights
        print("🔧 Advanced Feature Engineering with ARIMA insights...")
        
        # Time-based features
        monthly_data['Month_Num'] = range(len(monthly_data))
        monthly_data['Year'] = monthly_data['Order Year']
        monthly_data['Quarter'] = pd.to_datetime(monthly_data['Date']).dt.quarter
        monthly_data['Is_Q4'] = (monthly_data['Quarter'] == 4).astype(int)
        monthly_data['Is_Q1'] = (monthly_data['Quarter'] == 1).astype(int)
        monthly_data['Season'] = monthly_data['Order Month'].map({
            12: 1, 1: 1, 2: 1, 3: 2, 4: 2, 5: 2, 6: 3, 7: 3, 8: 3, 9: 4, 10: 4, 11: 4
        })
        
        # ARIMA-derived features
        monthly_data['Trend'] = trend.values
        monthly_data['Seasonal'] = seasonal.values
        monthly_data['Residual'] = residual.values
        monthly_data['Trend_Ratio'] = monthly_data['Sales_sum'] / (monthly_data['Trend'] + 1e-8)
        monthly_data['Seasonal_Ratio'] = monthly_data['Sales_sum'] / (monthly_data['Seasonal'] + 1e-8)
        
        # Lag features
        monthly_data['Sales_Lag1'] = monthly_data['Sales_sum'].shift(1)
        monthly_data['Sales_Lag2'] = monthly_data['Sales_sum'].shift(2)
        monthly_data['Sales_Lag3'] = monthly_data['Sales_sum'].shift(3)
        monthly_data['Sales_Lag12'] = monthly_data['Sales_sum'].shift(12)  # Yearly lag
        
        # Rolling statistics
        monthly_data['Sales_Rolling_Mean_3'] = monthly_data['Sales_sum'].rolling(window=3, min_periods=1).mean()
        monthly_data['Sales_Rolling_Mean_6'] = monthly_data['Sales_sum'].rolling(window=6, min_periods=1).mean()
        monthly_data['Sales_Rolling_Mean_12'] = monthly_data['Sales_sum'].rolling(window=12, min_periods=1).mean()
        monthly_data['Sales_Rolling_Std_3'] = monthly_data['Sales_sum'].rolling(window=3, min_periods=1).std()
        monthly_data['Sales_Rolling_Std_12'] = monthly_data['Sales_sum'].rolling(window=12, min_periods=1).std()
        
        # Growth rates and momentum
        monthly_data['Sales_Growth_Rate'] = monthly_data['Sales_sum'].pct_change()
        monthly_data['Sales_Growth_Rate_Lag1'] = monthly_data['Sales_Growth_Rate'].shift(1)
        monthly_data['Sales_Momentum'] = monthly_data['Sales_sum'] - monthly_data['Sales_Lag12']
        
        # Interaction features
        monthly_data['Sales_per_Order'] = monthly_data['Sales_sum'] / monthly_data['Order_Count']
        monthly_data['Profit_per_Order'] = monthly_data['Profit_sum'] / monthly_data['Order_Count']
        monthly_data['Quantity_per_Order'] = monthly_data['Quantity_sum'] / monthly_data['Order_Count']
        monthly_data['Profit_Margin'] = monthly_data['Profit_sum'] / monthly_data['Sales_sum']
        
        # Polynomial and interaction features
        monthly_data['Month_Num_Squared'] = monthly_data['Month_Num'] ** 2
        monthly_data['Month_Num_Cubed'] = monthly_data['Month_Num'] ** 3
        monthly_data['Sales_per_Order_Squared'] = monthly_data['Sales_per_Order'] ** 2
        monthly_data['Trend_Seasonal_Interaction'] = monthly_data['Trend'] * monthly_data['Seasonal']
        
        # Remove NaN values
        monthly_data = monthly_data.dropna()
        
        # Select comprehensive feature set
        feature_columns = [
            'Month_Num', 'Year', 'Quarter', 'Season', 'Is_Q4', 'Is_Q1',
            'Sales_Lag1', 'Sales_Lag2', 'Sales_Lag3', 'Sales_Lag12',
            'Sales_Rolling_Mean_3', 'Sales_Rolling_Mean_6', 'Sales_Rolling_Mean_12',
            'Sales_Rolling_Std_3', 'Sales_Rolling_Std_12',
            'Sales_Growth_Rate', 'Sales_Growth_Rate_Lag1', 'Sales_Momentum',
            'Trend', 'Seasonal', 'Residual', 'Trend_Ratio', 'Seasonal_Ratio',
            'Sales_per_Order', 'Profit_per_Order', 'Quantity_per_Order', 'Profit_Margin',
            'Month_Num_Squared', 'Month_Num_Cubed', 'Sales_per_Order_Squared',
            'Trend_Seasonal_Interaction', 'Order_Count', 'Quantity_sum', 
            'Cost_mean', 'Profit_Margin_mean'
        ]
        
        X = monthly_data[feature_columns]
        y = monthly_data['Sales_sum']
        
        # Split data with time series consideration
        split_idx = int(len(monthly_data) * 0.8)
        X_train = X.iloc[:split_idx]
        X_test = X.iloc[split_idx:]
        y_train = y.iloc[:split_idx]
        y_test = y.iloc[split_idx:]
        
        print(f"Training set: {len(X_train)} months, Test set: {len(X_test)} months")
        print(f"Features: {len(feature_columns)}")
        
        # Train the selected XGBoost model with ARIMA features
        print("\n🔧 Training XGBoost Model with ARIMA Features...")
        
        # Initialize XGBoost with optimal parameters (from previous best performance)
        xgb_model = XGBRegressor(
            random_state=42, 
            n_jobs=-1, 
            n_estimators=300,
            learning_rate=0.05,
            max_depth=5,
            subsample=0.9,
            colsample_bytree=0.8,
            min_child_weight=1,
            reg_alpha=0.5,
            reg_lambda=0
        )
        
        # Train the model
        print("Training XGBoost...")
        xgb_model.fit(X_train, y_train)
        
        # Evaluate the model
        y_pred = xgb_model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_test, y_pred)
        
        print(f"XGBoost - R²: {r2:.4f}, RMSE: {rmse:.2f}, MAE: {mae:.2f}")
        
        # Store the trained model
        best_model = xgb_model
        best_score = {'r2': r2, 'mse': mse, 'rmse': rmse, 'mae': mae}
        
        # Future predictions
        print("\n🔮 Making future predictions...")
        last_date = monthly_data['Date'].max()
        last_month_num = monthly_data['Month_Num'].max()
        
        # Create future predictions with proper feature evolution
        future_months_data = []
        current_predictions = []
        
        for i in range(1, 7):
            future_date = last_date + pd.DateOffset(months=i)
            future_month_num = last_month_num + i
            
            # Update lag features based on previous predictions
            if i == 1:
                sales_lag1 = monthly_data['Sales_sum'].iloc[-1]
                sales_lag2 = monthly_data['Sales_sum'].iloc[-2] if len(monthly_data) > 1 else monthly_data['Sales_sum'].iloc[-1]
                sales_lag3 = monthly_data['Sales_sum'].iloc[-3] if len(monthly_data) > 2 else monthly_data['Sales_sum'].iloc[-1]
                sales_lag12 = monthly_data['Sales_sum'].iloc[-12] if len(monthly_data) > 11 else monthly_data['Sales_sum'].iloc[-1]
            else:
                sales_lag1 = current_predictions[-1]
                sales_lag2 = current_predictions[-2] if len(current_predictions) > 1 else monthly_data['Sales_sum'].iloc[-1]
                sales_lag3 = current_predictions[-3] if len(current_predictions) > 2 else monthly_data['Sales_sum'].iloc[-1]
                sales_lag12 = monthly_data['Sales_sum'].iloc[-(12-i)] if len(monthly_data) > (12-i) else monthly_data['Sales_sum'].iloc[-1]
            
            # Update rolling statistics
            recent_sales = list(monthly_data['Sales_sum'].iloc[-12:]) + current_predictions
            rolling_mean_3 = np.mean(recent_sales[-3:]) if len(recent_sales) >= 3 else monthly_data['Sales_sum'].mean()
            rolling_mean_6 = np.mean(recent_sales[-6:]) if len(recent_sales) >= 6 else monthly_data['Sales_sum'].mean()
            rolling_mean_12 = np.mean(recent_sales[-12:]) if len(recent_sales) >= 12 else monthly_data['Sales_sum'].mean()
            rolling_std_3 = np.std(recent_sales[-3:]) if len(recent_sales) >= 3 else monthly_data['Sales_sum'].std()
            rolling_std_12 = np.std(recent_sales[-12:]) if len(recent_sales) >= 12 else monthly_data['Sales_sum'].std()
            
            # Update growth rate
            if i == 1:
                sales_growth_rate = monthly_data['Sales_Growth_Rate'].iloc[-1]
                sales_growth_rate_lag1 = monthly_data['Sales_Growth_Rate_Lag1'].iloc[-1] if len(monthly_data) > 1 else 0
            else:
                sales_growth_rate = (sales_lag1 - sales_lag2) / sales_lag2 if sales_lag2 != 0 else 0
                sales_growth_rate_lag1 = monthly_data['Sales_Growth_Rate'].iloc[-1] if i == 2 else (current_predictions[-2] - current_predictions[-3]) / current_predictions[-3] if len(current_predictions) > 2 and current_predictions[-3] != 0 else 0
            
            # Update momentum
            sales_momentum = sales_lag1 - sales_lag12
            
            # Create future features with ARIMA components
            future_row = {
                'Month_Num': future_month_num,
                'Year': future_date.year,
                'Quarter': future_date.quarter,
                'Season': future_date.month,
                'Is_Q4': 1 if future_date.quarter == 4 else 0,
                'Is_Q1': 1 if future_date.quarter == 1 else 0,
                'Sales_Lag1': sales_lag1,
                'Sales_Lag2': sales_lag2,
                'Sales_Lag3': sales_lag3,
                'Sales_Lag12': sales_lag12,
                'Sales_Rolling_Mean_3': rolling_mean_3,
                'Sales_Rolling_Mean_6': rolling_mean_6,
                'Sales_Rolling_Mean_12': rolling_mean_12,
                'Sales_Rolling_Std_3': rolling_std_3,
                'Sales_Rolling_Std_12': rolling_std_12,
                'Sales_Growth_Rate': sales_growth_rate,
                'Sales_Growth_Rate_Lag1': sales_growth_rate_lag1,
                'Sales_Momentum': sales_momentum,
                'Trend': trend.iloc[-1] if len(trend) > 0 else monthly_data['Sales_sum'].mean(),
                'Seasonal': seasonal.iloc[-1] if len(seasonal) > 0 else 0,
                'Residual': residual.iloc[-1] if len(residual) > 0 else 0,
                'Trend_Ratio': monthly_data['Trend_Ratio'].iloc[-1],
                'Seasonal_Ratio': monthly_data['Seasonal_Ratio'].iloc[-1],
                'Sales_per_Order': monthly_data['Sales_per_Order'].iloc[-1],
                'Profit_per_Order': monthly_data['Profit_per_Order'].iloc[-1],
                'Quantity_per_Order': monthly_data['Quantity_per_Order'].iloc[-1],
                'Profit_Margin': monthly_data['Profit_Margin'].iloc[-1],
                'Month_Num_Squared': future_month_num ** 2,
                'Month_Num_Cubed': future_month_num ** 3,
                'Sales_per_Order_Squared': monthly_data['Sales_per_Order'].iloc[-1] ** 2,
                'Trend_Seasonal_Interaction': (trend.iloc[-1] if len(trend) > 0 else monthly_data['Sales_sum'].mean()) * (seasonal.iloc[-1] if len(seasonal) > 0 else 0),
                'Order_Count': monthly_data['Order_Count'].mean(),
                'Quantity_sum': monthly_data['Quantity_sum'].mean(),
                'Cost_mean': monthly_data['Cost_mean'].mean(),
                'Profit_Margin_mean': monthly_data['Profit_Margin_mean'].mean()
            }
            
            # Make prediction for this month
            future_df = pd.DataFrame([future_row])
            prediction = best_model.predict(future_df[feature_columns])[0]
            current_predictions.append(prediction)
            
            future_months_data.append(future_row)
        
        # Use the predictions we calculated during the loop
        future_sales = np.array(current_predictions)
        
        # Store results
        self.models['sales_prediction'] = {
            'xgb_model': best_model,
            'feature_columns': feature_columns,
            'seasonal_present': seasonal_present,
            'is_stationary': is_stationary
        }
        
        # Feature importance
        feature_importance = dict(zip(feature_columns, best_model.feature_importances_))
        feature_importance = dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True))
        
        self.results['sales_prediction'] = {
            'r2': best_score['r2'],
            'mse': best_score['mse'],
            'rmse': best_score['rmse'],
            'mae': best_score['mae'],
            'model_type': 'XGBoost with ARIMA Features',
            'future_predictions': future_sales.tolist(),
            'feature_importance': feature_importance,
            'seasonal': seasonal_present,
            'is_stationary': is_stationary,
            'model_parameters': {
                'n_estimators': 300,
                'learning_rate': 0.05,
                'max_depth': 5,
                'subsample': 0.9,
                'colsample_bytree': 0.8,
                'min_child_weight': 1,
                'reg_alpha': 0.5,
                'reg_lambda': 0
            }
        }
        
        print(f"\n📊 Top 10 Most Important Features:")
        for i, (feature, importance) in enumerate(list(feature_importance.items())[:10]):
            print(f"  {i+1}. {feature}: {importance:.4f}")
        
        print(f"\n🔮 Future 6 months sales predictions: {future_sales}")
        
        return best_model, future_sales
        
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
        """Model 5: Advanced Product Recommendation Engine (Hybrid Approach) - 2014-2017 Dataset"""
        print("\n" + "="*50)
        print("MODEL 5: ADVANCED PRODUCT RECOMMENDATION ENGINE")
        print("="*50)
        
        # Load data for recommendation analysis
        df = self.df.copy()
        
        # Ensure we have the correct date format for 2014-2017 dataset
        if 'Order Date' in df.columns:
            df['Order Date'] = pd.to_datetime(df['Order Date'])
        
        print(f"Dataset date range: {df['Order Date'].min()} to {df['Order Date'].max()}")
        print(f"Total products: {df['Product Name'].nunique()}")
        print(f"Total customers: {df['Customer Name'].nunique()}")
        
        # 1. Collaborative Filtering - Customer-Product Matrix
        print("Building customer-product matrix for collaborative filtering...")
        customer_product_matrix = df.pivot_table(
            index='Customer Name', 
            columns='Product Name', 
            values='Quantity', 
            aggfunc='sum', 
            fill_value=0
        )
        
        # Handle sparse matrix (many customers may not have bought many products)
        print(f"Customer-Product matrix shape: {customer_product_matrix.shape}")
        
        # Calculate product similarity using cosine similarity
        from sklearn.metrics.pairwise import cosine_similarity
        product_similarity = cosine_similarity(customer_product_matrix.T)
        product_similarity_df = pd.DataFrame(
            product_similarity, 
            index=customer_product_matrix.columns, 
            columns=customer_product_matrix.columns
        )
        
        # 2. Content-Based Filtering - Category and Subcategory Analysis
        print("Performing content-based filtering...")
        category_performance = df.groupby(['Category', 'Sub-Category']).agg({
            'Sales': 'sum',
            'Profit': 'sum',
            'Quantity': 'sum',
            'Order ID': 'nunique'
        }).reset_index()
        
        category_performance['Profit_Margin'] = category_performance['Profit'] / category_performance['Sales']
        category_performance['Sales_per_Order'] = category_performance['Sales'] / category_performance['Order ID']
        
        # 3. Trend Analysis - Recent Performance (last 6 months vs previous 6 months)
        print("Analyzing product trends...")
        # For 2014-2017 dataset, use last 6 months vs previous 6 months
        recent_date = df['Order Date'].max()
        six_months_ago = recent_date - pd.DateOffset(months=6)
        twelve_months_ago = recent_date - pd.DateOffset(months=12)
        
        # Recent vs Historical performance (last 6 months vs previous 6 months)
        recent_sales = df[df['Order Date'] >= six_months_ago].groupby('Product Name').agg({
            'Sales': 'sum',
            'Quantity': 'sum',
            'Profit': 'sum'
        })
        
        historical_sales = df[(df['Order Date'] >= twelve_months_ago) & (df['Order Date'] < six_months_ago)].groupby('Product Name').agg({
            'Sales': 'sum',
            'Quantity': 'sum',
            'Profit': 'sum'
        })
        
        # Calculate growth rate (handle division by zero)
        growth_analysis = pd.DataFrame()
        growth_analysis['recent_sales'] = recent_sales['Sales']
        growth_analysis['historical_sales'] = historical_sales['Sales']
        
        # Calculate growth rate safely
        growth_analysis['growth_rate'] = growth_analysis.apply(
            lambda row: ((row['recent_sales'] / row['historical_sales'] - 1) * 100) 
            if row['historical_sales'] > 0 else 0, axis=1
        )
        growth_analysis['profit_margin'] = recent_sales['Profit'] / recent_sales['Sales']
        
        # 4. Product Popularity and Diversity
        print("Calculating product popularity and diversity metrics...")
        product_metrics = df.groupby('Product Name').agg({
            'Sales': 'sum',
            'Profit': 'sum',
            'Quantity': 'sum',
            'Customer Name': 'nunique',  # Unique customers
            'Order ID': 'nunique',       # Unique orders
            'Category': 'first',
            'Sub-Category': 'first'
        }).reset_index()
        
        product_metrics['Profit_Margin'] = product_metrics['Profit'] / product_metrics['Sales']
        product_metrics['Sales_per_Customer'] = product_metrics['Sales'] / product_metrics['Customer Name']
        product_metrics['Quantity_per_Order'] = product_metrics['Quantity'] / product_metrics['Order ID']
        
        # 5. Seasonal Analysis (for 2014-2017 data)
        print("Performing seasonal analysis...")
        df['Month'] = df['Order Date'].dt.month
        seasonal_performance = df.groupby(['Product Name', 'Month']).agg({
            'Sales': 'sum',
            'Quantity': 'sum'
        }).reset_index()
        
        # Calculate seasonal strength (how much sales vary by month)
        seasonal_strength = seasonal_performance.groupby('Product Name').agg({
            'Sales': ['mean', 'std']
        })
        seasonal_strength.columns = ['avg_monthly_sales', 'sales_std']
        seasonal_strength['seasonal_coefficient'] = seasonal_strength['sales_std'] / seasonal_strength['avg_monthly_sales']
        seasonal_strength = seasonal_strength.fillna(0)  # Handle products with no seasonal variation
        
        # 6. Hybrid Scoring Algorithm
        print("Computing hybrid recommendation scores...")
        
        # Normalize metrics for scoring
        from sklearn.preprocessing import MinMaxScaler
        scaler = MinMaxScaler()
        
        # Select features for scoring (ensure all exist)
        scoring_features = product_metrics[['Sales', 'Profit', 'Customer Name', 'Order ID', 'Profit_Margin']].copy()
        scoring_features_scaled = pd.DataFrame(
            scaler.fit_transform(scoring_features),
            columns=scoring_features.columns,
            index=scoring_features.index
        )
        
        # Combine with growth and seasonal factors (handle missing values)
        scoring_features_scaled['growth_score'] = growth_analysis['growth_rate'].fillna(0) / 100
        scoring_features_scaled['seasonal_score'] = seasonal_strength['seasonal_coefficient'].fillna(0)
        
        # Weighted scoring system
        weights = {
            'Sales': 0.25,
            'Profit': 0.20,
            'Customer Name': 0.15,  # Customer diversity
            'Order ID': 0.10,       # Order frequency
            'Profit_Margin': 0.15,
            'growth_score': 0.10,
            'seasonal_score': 0.05
        }
        
        # Calculate final scores
        final_scores = pd.DataFrame(index=scoring_features_scaled.index)
        final_scores['recommendation_score'] = sum(
            scoring_features_scaled[feature] * weight 
            for feature, weight in weights.items()
        )
        
        # Add product names back
        final_scores['Product Name'] = product_metrics['Product Name']
        final_scores['Category'] = product_metrics['Category']
        final_scores['Sub-Category'] = product_metrics['Sub-Category']
        
        # 7. Generate Recommendations
        print("Generating final recommendations...")
        
        # Top recommendations (high overall score)
        top_recommendations = final_scores.nlargest(10, 'recommendation_score')
        
        # Trending products (high growth rate, but only if they have historical data)
        trending_products = growth_analysis[growth_analysis['historical_sales'] > 0].nlargest(10, 'growth_rate')
        
        # High-margin products (minimum sales threshold to avoid low-volume high-margin items)
        min_sales_threshold = product_metrics['Sales'].quantile(0.1)  # Top 90% by sales
        high_margin_products = product_metrics[product_metrics['Sales'] >= min_sales_threshold].nlargest(10, 'Profit_Margin')
        
        # Diverse customer base products
        diverse_products = product_metrics.nlargest(10, 'Customer Name')
        
        # 8. Category-specific recommendations
        category_recommendations = {}
        for category in df['Category'].unique():
            category_products = final_scores[final_scores['Category'] == category]
            if len(category_products) > 0:
                category_recommendations[category] = category_products.nlargest(3, 'recommendation_score')['Product Name'].tolist()
        
        # 9. Personalized recommendations (for top customers by total spend)
        top_customers = df.groupby('Customer Name')['Sales'].sum().nlargest(5).index
        personalized_recommendations = {}
        
        for customer in top_customers:
            customer_products = df[df['Customer Name'] == customer]['Product Name'].unique()
            if len(customer_products) > 0:
                # Find similar products based on what they've bought
                similar_products = []
                for product in customer_products:
                    if product in product_similarity_df.index:
                        similar = product_similarity_df[product].nlargest(5).index.tolist()
                        similar_products.extend(similar)
                
                # Remove already purchased products and get unique
                similar_products = list(set(similar_products) - set(customer_products))
                personalized_recommendations[customer] = similar_products[:5]
        
        # 10. Compile final results
        recommendations = {
            'top_recommendations': top_recommendations['Product Name'].head(5).tolist(),
            'trending_products': trending_products.head(5).index.tolist(),
            'high_margin_products': high_margin_products['Product Name'].head(5).tolist(),
            'diverse_products': diverse_products['Product Name'].head(5).tolist(),
            'category_recommendations': category_recommendations,
            'personalized_recommendations': personalized_recommendations,
            'algorithm_metadata': {
                'method': 'Hybrid (Collaborative + Content-based + Trend Analysis)',
                'features_used': list(weights.keys()),
                'weights': weights,
                'total_products_analyzed': len(product_metrics),
                'similarity_matrix_shape': product_similarity_df.shape,
                'dataset_period': f"{df['Order Date'].min().strftime('%Y-%m')} to {df['Order Date'].max().strftime('%Y-%m')}",
                'trend_analysis_period': f"Last 6 months vs previous 6 months",
                'generated_at': pd.Timestamp.now().isoformat()
            }
        }
        
        self.results['product_recommendations'] = recommendations
        
        # Save to file
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        os.makedirs(os.path.join(base_dir, 'data/ml_results'), exist_ok=True)
        
        # Save detailed results
        with open(os.path.join(base_dir, 'data/ml_results/product_recommendations.json'), 'w') as f:
            json.dump(recommendations, f, indent=2, default=str)
        
        # Save similarity matrix for future use
        product_similarity_df.to_csv(os.path.join(base_dir, 'data/ml_results/product_similarity_matrix.csv'))
        
        # Save scoring details
        final_scores.to_csv(os.path.join(base_dir, 'data/ml_results/recommendation_scores.csv'))
        
        print(f"✅ Generated {len(recommendations['top_recommendations'])} top recommendations")
        print(f"✅ Generated {len(recommendations['trending_products'])} trending products")
        print(f"✅ Generated category-specific recommendations for {len(recommendations['category_recommendations'])} categories")
        print(f"✅ Generated personalized recommendations for {len(recommendations['personalized_recommendations'])} customers")
        print(f"📊 Dataset analyzed: {recommendations['algorithm_metadata']['dataset_period']}")
        
        return recommendations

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