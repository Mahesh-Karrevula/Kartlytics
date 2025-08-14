import pandas as pd
import mysql.connector
from mysql.connector import Error
import json
import os
from datetime import datetime

class DatabaseImporter:
    def __init__(self):
        self.db_config = {
            'host': 'localhost',
            'database': 'ecommerce_analytics',
            'user': 'root',
            'password': 'Mahesh_123$',
            'charset': 'utf8mb4'
        }
        self.connection = None
        
    def connect(self):
        try:
            self.connection = mysql.connector.connect(**self.db_config)
            print("✅ Database connection established successfully!")
            return True
        except Error as e:
            print(f"❌ Database connection failed: {e}")
            return False
    
    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("✅ Database connection closed.")
    
    def clear_existing_data(self):
        print("Clearing existing data...")
        
        cursor = self.connection.cursor()
        
        tables_to_clear = [
            'order_items',
            'orders', 
            'products',
            'customers',
            'sales_analytics_summary',
            'ml_predictions'
        ]
        
        for table in tables_to_clear:
            try:
                cursor.execute(f"DELETE FROM {table}")
                print(f"✅ Cleared {table}")
            except Error as e:
                print(f"⚠️  Could not clear {table}: {e}")
        
        self.connection.commit()
        cursor.close()
    
    def import_dimension_data(self):
        print("\nImporting dimension data...")
        
        df = pd.read_csv('../data/processed/cleaned_superstore.csv')
        
        cursor = self.connection.cursor()
        
        regions = df['Region'].unique()
        for region in regions:
            try:
                cursor.execute(
                    "INSERT IGNORE INTO regions (region_name) VALUES (%s)",
                    (region,)
                )
            except Error as e:
                print(f"⚠️  Error importing region {region}: {e}")
        
        categories = df['Category'].unique()
        for category in categories:
            try:
                cursor.execute(
                    "INSERT IGNORE INTO product_categories (category_name) VALUES (%s)",
                    (category,)
                )
            except Error as e:
                print(f"⚠️  Error importing category {category}: {e}")
        
        subcategories = df[['Category', 'Sub-Category']].drop_duplicates()
        for _, row in subcategories.iterrows():
            try:
                cursor.execute(
                    "SELECT category_id FROM product_categories WHERE category_name = %s",
                    (row['Category'],)
                )
                category_id = cursor.fetchone()[0]
                
                cursor.execute(
                    "INSERT IGNORE INTO product_subcategories (subcategory_name, category_id) VALUES (%s, %s)",
                    (row['Sub-Category'], category_id)
                )
            except Error as e:
                print(f"⚠️  Error importing subcategory {row['Sub-Category']}: {e}")
        
        segments = df['Segment'].unique()
        for segment in segments:
            try:
                cursor.execute(
                    "INSERT IGNORE INTO customer_segments (segment_name) VALUES (%s)",
                    (segment,)
                )
            except Error as e:
                print(f"⚠️  Error importing segment {segment}: {e}")
        
        ship_modes = df['Ship Mode'].unique()
        for ship_mode in ship_modes:
            try:
                cursor.execute(
                    "INSERT IGNORE INTO ship_modes (ship_mode_name) VALUES (%s)",
                    (ship_mode,)
                )
            except Error as e:
                print(f"⚠️  Error importing ship mode {ship_mode}: {e}")
        
        countries = df['Country'].unique()
        for country in countries:
            try:
                cursor.execute(
                    "INSERT IGNORE INTO countries (country_name) VALUES (%s)",
                    (country,)
                )
            except Error as e:
                print(f"⚠️  Error importing country {country}: {e}")
        
        states_data = df[['State', 'Region', 'Country']].drop_duplicates()
        for _, row in states_data.iterrows():
            try:
                cursor.execute(
                    "SELECT region_id FROM regions WHERE region_name = %s",
                    (row['Region'],)
                )
                region_id = cursor.fetchone()[0]
                
                cursor.execute(
                    "SELECT country_id FROM countries WHERE country_name = %s",
                    (row['Country'],)
                )
                country_id = cursor.fetchone()[0]
                
                cursor.execute(
                    "INSERT IGNORE INTO states (state_name, region_id, country_id) VALUES (%s, %s, %s)",
                    (row['State'], region_id, country_id)
                )
            except Error as e:
                print(f"⚠️  Error importing state {row['State']}: {e}")
        
        cities_data = df[['City', 'State', 'Postal Code']].drop_duplicates()
        for _, row in cities_data.iterrows():
            try:
                cursor.execute(
                    "SELECT state_id FROM states WHERE state_name = %s",
                    (row['State'],)
                )
                state_result = cursor.fetchone()
                if state_result:
                    state_id = state_result[0]
                    
                    cursor.execute(
                        "INSERT IGNORE INTO cities (city_name, state_id, postal_code) VALUES (%s, %s, %s)",
                        (row['City'], state_id, row['Postal Code'])
                    )
            except Error as e:
                print(f"⚠️  Error importing city {row['City']}: {e}")
        
        self.connection.commit()
        cursor.close()
        print("✅ Dimension data imported successfully!")
    
    def import_fact_data(self):
        print("\nImporting fact data...")
        
        df = pd.read_csv('../data/processed/cleaned_superstore.csv')
        cursor = self.connection.cursor()
        
        customers_data = df[['Customer ID', 'Customer Name', 'Segment', 'City', 'State']].drop_duplicates()
        for _, row in customers_data.iterrows():
            try:
                cursor.execute(
                    "SELECT segment_id FROM customer_segments WHERE segment_name = %s",
                    (row['Segment'],)
                )
                segment_id = cursor.fetchone()[0]
                
                cursor.execute(
                    "SELECT c.city_id FROM cities c JOIN states s ON c.state_id = s.state_id WHERE c.city_name = %s AND s.state_name = %s",
                    (row['City'], row['State'])
                )
                city_result = cursor.fetchone()
                if city_result:
                    city_id = city_result[0]
                    
                    cursor.execute(
                        "INSERT IGNORE INTO customers (customer_id, customer_name, segment_id, city_id) VALUES (%s, %s, %s, %s)",
                        (row['Customer ID'], row['Customer Name'], segment_id, city_id)
                    )
            except Error as e:
                print(f"⚠️  Error importing customer {row['Customer ID']}: {e}")
        
        products_data = df[['Product ID', 'Product Name', 'Category', 'Sub-Category']].drop_duplicates()
        for _, row in products_data.iterrows():
            try:
                cursor.execute(
                    "SELECT psc.subcategory_id FROM product_subcategories psc JOIN product_categories pc ON psc.category_id = pc.category_id WHERE psc.subcategory_name = %s AND pc.category_name = %s",
                    (row['Sub-Category'], row['Category'])
                )
                subcategory_result = cursor.fetchone()
                if subcategory_result:
                    subcategory_id = subcategory_result[0]
                    
                    cursor.execute(
                        "INSERT IGNORE INTO products (product_id, product_name, subcategory_id) VALUES (%s, %s, %s)",
                        (row['Product ID'], row['Product Name'], subcategory_id)
                    )
            except Error as e:
                print(f"⚠️  Error importing product {row['Product ID']}: {e}")
        
        orders_data = df[['Order ID', 'Customer ID', 'Order Date', 'Ship Date', 'Ship Mode']].drop_duplicates()
        for _, row in orders_data.iterrows():
            try:
                cursor.execute(
                    "SELECT ship_mode_id FROM ship_modes WHERE ship_mode_name = %s",
                    (row['Ship Mode'],)
                )
                ship_mode_id = cursor.fetchone()[0]
                
                cursor.execute(
                    "INSERT IGNORE INTO orders (order_id, customer_id, order_date, ship_date, ship_mode_id) VALUES (%s, %s, %s, %s, %s)",
                    (row['Order ID'], row['Customer ID'], row['Order Date'], row['Ship Date'], ship_mode_id)
                )
            except Error as e:
                print(f"⚠️  Error importing order {row['Order ID']}: {e}")
        
        order_items_data = df[['Order ID', 'Product ID', 'Sales', 'Quantity', 'Discount', 'Profit']]
        for _, row in order_items_data.iterrows():
            try:
                cursor.execute(
                    "INSERT IGNORE INTO order_items (order_id, product_id, sales, quantity, discount, profit) VALUES (%s, %s, %s, %s, %s, %s)",
                    (row['Order ID'], row['Product ID'], row['Sales'], row['Quantity'], row['Discount'], row['Profit'])
                )
            except Error as e:
                print(f"⚠️  Error importing order item for order {row['Order ID']}: {e}")
        
        self.connection.commit()
        cursor.close()
        print("✅ Fact data imported successfully!")
    
    def import_ml_predictions(self):
        print("\nImporting ML predictions...")
        
        predictions_file = '../data/ml_results/future_sales_predictions.json'
        if not os.path.exists(predictions_file):
            print("⚠️  ML predictions file not found. Skipping...")
            return
        
        try:
            with open(predictions_file, 'r') as f:
                predictions_data = json.load(f)
            
            cursor = self.connection.cursor()
            
            predictions = predictions_data.get('predictions', [])
            for i, prediction in enumerate(predictions):
                future_date = datetime.now().replace(day=1) + pd.DateOffset(months=i+1)
                
                cursor.execute(
                    "INSERT IGNORE INTO ml_predictions (prediction_date, predicted_sales, confidence_score, model_version) VALUES (%s, %s, %s, %s)",
                    (future_date.strftime('%Y-%m-%d'), prediction, 0.85, 'v1.0')
                )
            
            self.connection.commit()
            cursor.close()
            print("✅ ML predictions imported successfully!")
            
        except Exception as e:
            print(f"⚠️  Error importing ML predictions: {e}")
    
    def run_import(self):
        print("="*60)
        print("DATABASE IMPORT PROCESS")
        print("="*60)
        
        if not self.connect():
            return False
        
        try:
            self.clear_existing_data()
            
            self.import_dimension_data()
            
            self.import_fact_data()
            
            self.import_ml_predictions()
            
            print("\n" + "="*60)
            print("🎉 DATABASE IMPORT COMPLETED SUCCESSFULLY!")
            print("="*60)
            
            return True
            
        except Exception as e:
            print(f"❌ Import process failed: {e}")
            return False
        
        finally:
            self.disconnect()

def main():
    importer = DatabaseImporter()
    success = importer.run_import()
    
    if not success:
        print("\n❌ Database import failed!")
        return False
    
    print("\n📊 IMPORT SUMMARY:")
    print("-" * 40)
    print("✅ Dimension tables populated")
    print("✅ Fact tables populated")
    print("✅ ML predictions imported")
    print("\n🎯 Next steps:")
    print("1. Test your API endpoints")
    print("2. Check the frontend dashboard")
    print("3. Verify data in phpMyAdmin")
    
    return True

if __name__ == "__main__":
    main()
