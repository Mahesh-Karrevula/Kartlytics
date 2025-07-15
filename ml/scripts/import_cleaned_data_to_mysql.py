import pandas as pd
import mysql.connector
from mysql.connector import Error

# === CONFIGURATION ===
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Mahesh_123$',  # Set your MySQL password
    'database': 'ecommerce_analytics'  # Set your DB name
}
CSV_PATH = '../../data/processed/cleaned_superstore.csv'

# === MAIN IMPORT SCRIPT ===
def main():
    print('🚚 Importing cleaned superstore data into MySQL...')
    df = pd.read_csv(CSV_PATH)
    print(f'Loaded {len(df)} rows from {CSV_PATH}')

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Insert customers
        print('Inserting customers...')
        customer_sql = '''INSERT IGNORE INTO customers (customer_id, customer_name, segment, region)
                          VALUES (%s, %s, %s, %s)'''
        customer_data = df[['Customer ID', 'Customer Name', 'Segment', 'Region']].drop_duplicates().values.tolist()
        cursor.executemany(customer_sql, customer_data)
        print(f'Inserted {cursor.rowcount} customers.')

        # Insert products
        print('Inserting products...')
        product_sql = '''INSERT IGNORE INTO products (product_id, product_name, category, sub_category)
                         VALUES (%s, %s, %s, %s)'''
        product_data = df[['Product ID', 'Product Name', 'Category', 'Sub-Category']].drop_duplicates().values.tolist()
        cursor.executemany(product_sql, product_data)
        print(f'Inserted {cursor.rowcount} products.')

        # Insert orders
        print('Inserting orders...')
        order_sql = '''INSERT IGNORE INTO orders (order_id, order_date, ship_date, ship_mode, customer_id)
                       VALUES (%s, %s, %s, %s, %s)'''
        order_data = df[['Order ID', 'Order Date', 'Ship Date', 'Ship Mode', 'Customer ID']].drop_duplicates().values.tolist()
        cursor.executemany(order_sql, order_data)
        print(f'Inserted {cursor.rowcount} orders.')

        # Insert order items
        print('Inserting order items...')
        order_item_sql = '''INSERT INTO order_items (order_id, product_id, sales, quantity, discount, profit)
                            VALUES (%s, %s, %s, %s, %s, %s)'''
        order_item_data = df[['Order ID', 'Product ID', 'Sales', 'Quantity', 'Discount', 'Profit']].values.tolist()
        cursor.executemany(order_item_sql, order_item_data)
        print(f'Inserted {cursor.rowcount} order items.')

        conn.commit()
        print('✅ Import completed successfully!')

    except Error as e:
        print(f'❌ MySQL error: {e}')
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
            print('MySQL connection closed.')

if __name__ == '__main__':
    main() 