import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.svm import SVR
from sklearn.cluster import DBSCAN, AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score, davies_bouldin_score
import joblib
import json
import warnings
warnings.filterwarnings('ignore')

class AdvancedMLModels:
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.results = {}
        
    def deep_learning_sales_prediction(self, X_train, X_test, y_train, y_test):
        """
        Deep Neural Network for Sales Prediction
        """
        print("\n🧠 DEEP LEARNING: Sales Prediction with Neural Networks")
        print("="*60)
        
        # Build deep neural network
        model = keras.Sequential([
            layers.Dense(128, activation='relu', input_shape=(X_train.shape[1],)),
            layers.Dropout(0.3),
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.2),
            layers.Dense(32, activation='relu'),
            layers.Dense(1, activation='linear')
        ])
        
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        
        # Early stopping to prevent overfitting
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='val_loss', patience=10, restore_best_weights=True
        )
        
        # Train the model
        history = model.fit(
            X_train, y_train,
            epochs=100,
            batch_size=32,
            validation_split=0.2,
            callbacks=[early_stopping],
            verbose=0
        )
        
        # Predictions
        y_pred = model.predict(X_test)
        
        # Metrics
        mse = np.mean((y_test - y_pred.flatten()) ** 2)
        mae = np.mean(np.abs(y_test - y_pred.flatten()))
        r2 = 1 - (mse / np.var(y_test))
        
        print(f"Deep Learning Model Performance:")
        print(f"  MSE: {mse:.4f}")
        print(f"  MAE: {mae:.4f}")
        print(f"  R²: {r2:.4f}")
        
        self.models['deep_learning_sales'] = model
        self.results['deep_learning_sales'] = {
            'mse': mse, 'mae': mae, 'r2': r2,
            'predictions': y_pred.flatten().tolist()
        }
        
        return model, y_pred
    
    def recommendation_system(self, df):
        """
        Product Recommendation System using Collaborative Filtering
        """
        print("\n🎯 RECOMMENDATION SYSTEM: Product Recommendations")
        print("="*60)
        
        # Create customer-product matrix
        customer_product_matrix = df.pivot_table(
            index='Customer ID', 
            columns='Product ID', 
            values='Quantity',
            aggfunc='sum',
            fill_value=0
        )
        
        # Calculate similarity matrix
        from sklearn.metrics.pairwise import cosine_similarity
        similarity_matrix = cosine_similarity(customer_product_matrix)
        
        # Create product similarity matrix
        product_similarity = cosine_similarity(customer_product_matrix.T)
        
        # Get top recommendations for each customer
        recommendations = {}
        for i, customer_id in enumerate(customer_product_matrix.index):
            # Find similar customers
            similar_customers = similarity_matrix[i].argsort()[-6:-1][::-1]
            
            # Get products bought by similar customers
            recommended_products = []
            for similar_customer_idx in similar_customers:
                similar_customer_id = customer_product_matrix.index[similar_customer_idx]
                customer_products = df[df['Customer ID'] == similar_customer_id]['Product ID'].unique()
                recommended_products.extend(customer_products)
            
            # Remove products already bought by the customer
            customer_products = df[df['Customer ID'] == customer_id]['Product ID'].unique()
            recommended_products = [p for p in recommended_products if p not in customer_products]
            
            # Get top 5 recommendations
            from collections import Counter
            top_recommendations = Counter(recommended_products).most_common(5)
            recommendations[customer_id] = [product for product, count in top_recommendations]
        
        self.results['recommendations'] = recommendations
        self.models['product_similarity'] = product_similarity
        
        print(f"Generated recommendations for {len(recommendations)} customers")
        return recommendations
    
    def anomaly_detection(self, df):
        """
        Anomaly Detection for Fraud Detection and Outlier Analysis
        """
        print("\n🚨 ANOMALY DETECTION: Fraud and Outlier Detection")
        print("="*60)
        
        # Prepare features for anomaly detection
        features = ['Sales', 'Profit', 'Quantity', 'Discount']
        X = df[features].values
        
        # Standardize features
        from sklearn.preprocessing import StandardScaler
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # DBSCAN for anomaly detection
        dbscan = DBSCAN(eps=0.5, min_samples=5)
        dbscan_labels = dbscan.fit_predict(X_scaled)
        
        # Isolation Forest for anomaly detection
        from sklearn.ensemble import IsolationForest
        iso_forest = IsolationForest(contamination=0.1, random_state=42)
        iso_labels = iso_forest.fit_predict(X_scaled)
        
        # Combine results
        anomalies = (dbscan_labels == -1) | (iso_labels == -1)
        
        # Calculate anomaly scores
        anomaly_scores = iso_forest.decision_function(X_scaled)
        
        # Get anomalous transactions
        anomalous_transactions = df[anomalies].copy()
        anomalous_transactions['anomaly_score'] = anomaly_scores[anomalies]
        
        self.results['anomaly_detection'] = {
            'anomalies_found': len(anomalous_transactions),
            'anomaly_percentage': (len(anomalous_transactions) / len(df)) * 100,
            'anomalous_transactions': anomalous_transactions.to_dict('records'),
            'anomaly_scores': anomaly_scores.tolist()
        }
        
        self.models['anomaly_detector'] = iso_forest
        self.scalers['anomaly_scaler'] = scaler
        
        print(f"Detected {len(anomalous_transactions)} anomalous transactions")
        print(f"Anomaly percentage: {(len(anomalous_transactions) / len(df)) * 100:.2f}%")
        
        return anomalous_transactions
    
    def sentiment_analysis(self, df):
        """
        Sentiment Analysis for Customer Reviews (if available)
        """
        print("\n😊 SENTIMENT ANALYSIS: Customer Sentiment Analysis")
        print("="*60)
        
        # Check if review data exists
        if 'Review' in df.columns or 'Comment' in df.columns:
            review_column = 'Review' if 'Review' in df.columns else 'Comment'
            
            # Simple sentiment analysis using TextBlob
            try:
                from textblob import TextBlob
                
                sentiments = []
                for text in df[review_column].dropna():
                    blob = TextBlob(str(text))
                    sentiments.append(blob.sentiment.polarity)
                
                df['sentiment_score'] = sentiments
                
                # Categorize sentiments
                df['sentiment_category'] = pd.cut(
                    df['sentiment_score'],
                    bins=[-1, -0.1, 0.1, 1],
                    labels=['Negative', 'Neutral', 'Positive']
                )
                
                sentiment_summary = df['sentiment_category'].value_counts()
                
                self.results['sentiment_analysis'] = {
                    'sentiment_distribution': sentiment_summary.to_dict(),
                    'average_sentiment': df['sentiment_score'].mean(),
                    'sentiment_data': df[['Customer ID', 'sentiment_score', 'sentiment_category']].to_dict('records')
                }
                
                print(f"Average sentiment score: {df['sentiment_score'].mean():.3f}")
                print("Sentiment distribution:")
                for category, count in sentiment_summary.items():
                    print(f"  {category}: {count}")
                    
            except ImportError:
                print("TextBlob not available. Install with: pip install textblob")
        else:
            print("No review/comment data available for sentiment analysis")
    
    def customer_lifetime_value_prediction(self, df):
        """
        Customer Lifetime Value (CLV) Prediction
        """
        print("\n💰 CUSTOMER LIFETIME VALUE: CLV Prediction")
        print("="*60)
        
        # Calculate customer features
        customer_features = df.groupby('Customer ID').agg({
            'Sales': ['sum', 'mean', 'count'],
            'Profit': ['sum', 'mean'],
            'Quantity': ['sum', 'mean'],
            'Order ID': 'nunique',
            'Discount': 'mean'
        }).reset_index()
        
        customer_features.columns = ['Customer ID', 'total_sales', 'avg_sales', 'purchase_count',
                                   'total_profit', 'avg_profit', 'total_quantity', 'avg_quantity',
                                   'order_count', 'avg_discount']
        
        # Calculate recency and frequency
        df['Order Date'] = pd.to_datetime(df['Order Date'])
        customer_recency = df.groupby('Customer ID')['Order Date'].max().reset_index()
        customer_recency.columns = ['Customer ID', 'last_order_date']
        
        # Merge features
        customer_features = customer_features.merge(customer_recency, on='Customer ID')
        
        # Calculate days since last order
        max_date = df['Order Date'].max()
        customer_features['days_since_last_order'] = (max_date - customer_features['last_order_date']).dt.days
        
        # Calculate CLV (simplified version)
        customer_features['clv'] = (
            customer_features['total_sales'] * 
            customer_features['order_count'] * 
            (1 - customer_features['avg_discount'])
        )
        
        # Prepare features for CLV prediction
        feature_cols = ['total_sales', 'avg_sales', 'purchase_count', 'total_profit', 
                       'avg_profit', 'total_quantity', 'avg_quantity', 'order_count', 
                       'avg_discount', 'days_since_last_order']
        
        X = customer_features[feature_cols].values
        y = customer_features['clv'].values
        
        # Split data
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train multiple models
        models = {
            'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
            'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
            'Neural Network': MLPRegressor(hidden_layer_sizes=(100, 50), max_iter=500, random_state=42)
        }
        
        best_model = None
        best_score = 0
        
        for name, model in models.items():
            model.fit(X_train, y_train)
            score = model.score(X_test, y_test)
            print(f"{name} R² Score: {score:.4f}")
            
            if score > best_score:
                best_score = score
                best_model = model
        
        # Predict CLV for all customers
        predicted_clv = best_model.predict(X)
        customer_features['predicted_clv'] = predicted_clv
        
        # Categorize customers by CLV
        customer_features['clv_category'] = pd.qcut(
            customer_features['predicted_clv'], 
            q=4, 
            labels=['Bronze', 'Silver', 'Gold', 'Platinum']
        )
        
        self.results['clv_prediction'] = {
            'best_model_score': best_score,
            'customer_clv_data': customer_features.to_dict('records'),
            'clv_distribution': customer_features['clv_category'].value_counts().to_dict()
        }
        
        self.models['clv_predictor'] = best_model
        
        print(f"Best CLV model R² score: {best_score:.4f}")
        print("CLV distribution:")
        for category, count in customer_features['clv_category'].value_counts().items():
            print(f"  {category}: {count}")
        
        return customer_features
    
    def market_basket_analysis(self, df):
        """
        Market Basket Analysis for Product Association Rules
        """
        print("\n🛒 MARKET BASKET ANALYSIS: Product Association Rules")
        print("="*60)
        
        # Create transaction data
        transactions = df.groupby('Order ID')['Product ID'].apply(list).reset_index()
        
        # Use Apriori algorithm for association rules
        try:
            from mlxtend.frequent_patterns import apriori
            from mlxtend.frequent_patterns import association_rules
            
            # Create one-hot encoded transaction matrix (binary: 1 if product in order, 0 otherwise)
            transaction_matrix = df.groupby(['Order ID', 'Product ID']).size().unstack(fill_value=0)
            # Convert to binary (1 if product present in order, 0 otherwise)
            transaction_matrix = (transaction_matrix > 0).astype(int)
            
            # Find frequent itemsets (lower min_support to find more patterns)
            frequent_itemsets = apriori(transaction_matrix, min_support=0.001, use_colnames=True)
            
            # Generate association rules (lower confidence threshold)
            rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.1)
            
            # Sort by lift
            rules = rules.sort_values('lift', ascending=False)
            
            # Get top rules
            top_rules = rules.head(10)
            
            self.results['market_basket_analysis'] = {
                'total_rules': len(rules),
                'top_rules': top_rules.to_dict('records'),
                'frequent_itemsets': frequent_itemsets.to_dict('records')
            }
            
            print(f"Generated {len(rules)} association rules")
            print("Top 5 association rules:")
            for i, rule in top_rules.head().iterrows():
                antecedents = list(rule['antecedents'])
                consequents = list(rule['consequents'])
                print(f"  {antecedents} → {consequents} (Lift: {rule['lift']:.3f})")
                
        except ImportError:
            print("mlxtend not available. Install with: pip install mlxtend")
    
    def save_models(self, filepath='ml/models/saved_models/'):
        """
        Save all trained models
        """
        import os
        os.makedirs(filepath, exist_ok=True)
        
        for name, model in self.models.items():
            model_path = os.path.join(filepath, f"{name}.joblib")
            joblib.dump(model, model_path)
            print(f"Saved {name} to {model_path}")
        
        # Save scalers
        for name, scaler in self.scalers.items():
            scaler_path = os.path.join(filepath, f"{name}.joblib")
            joblib.dump(scaler, scaler_path)
            print(f"Saved {name} to {scaler_path}")
        
        # Save results
        results_path = os.path.join(filepath, 'advanced_ml_results.json')
        with open(results_path, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        print(f"Saved results to {results_path}")
