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
CSV_PATH = 'data/processed/cleaned_superstore.csv'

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
        # Prepare lookups for segment and city
        segment_cache = {}
        city_cache = {}
        # Preload segments
        cursor.execute('SELECT segment_id, segment_name FROM customer_segments')
        for seg_id, seg_name in cursor.fetchall():
            segment_cache[seg_name] = seg_id
        # Preload cities (city_name + state_name)
        cursor.execute('''SELECT c.city_id, c.city_name, s.state_name FROM cities c JOIN states s ON c.state_id = s.state_id''')
        for city_id, city_name, state_name in cursor.fetchall():
            city_cache[(city_name, state_name)] = city_id
        # Prepare unique customers
        unique_customers = df[['Customer ID', 'Customer Name', 'Segment', 'City', 'State']].drop_duplicates()
        customer_rows = []
        for _, row in unique_customers.iterrows():
            customer_id = row['Customer ID']
            customer_name = row['Customer Name']
            segment = row['Segment']
            city = row['City']
            state = row['State']
            # Get segment_id
            segment_id = segment_cache.get(segment)
            if segment_id is None:
                cursor.execute('INSERT INTO customer_segments (segment_name) VALUES (%s)', (segment,))
                conn.commit()
                segment_id = cursor.lastrowid
                segment_cache[segment] = segment_id
            # Get city_id
            city_id = city_cache.get((city, state))
            if city_id is None:
                # Need state_id
                cursor.execute('SELECT state_id FROM states WHERE state_name=%s', (state,))
                state_row = cursor.fetchone()
                if state_row:
                    state_id = state_row[0]
                else:
                    cursor.execute('INSERT INTO states (state_name, region_id, country_id) VALUES (%s, 1, 1)', (state,))
                    conn.commit()
                    state_id = cursor.lastrowid
                cursor.execute('INSERT INTO cities (city_name, state_id) VALUES (%s, %s)', (city, state_id))
                conn.commit()
                city_id = cursor.lastrowid
                city_cache[(city, state)] = city_id
            customer_rows.append((customer_id, customer_name, segment_id, city_id))
        customer_sql = '''INSERT IGNORE INTO customers (customer_id, customer_name, segment_id, city_id) VALUES (%s, %s, %s, %s)'''
        cursor.executemany(customer_sql, customer_rows)
        print(f'Inserted {cursor.rowcount} customers.')

        # Insert products
        print('Inserting products...')
        # Prepare lookups for category and subcategory
        category_cache = {}
        subcategory_cache = {}
        # Preload categories
        cursor.execute('SELECT category_id, category_name FROM product_categories')
        for cat_id, cat_name in cursor.fetchall():
            category_cache[cat_name] = cat_id
        # Preload subcategories
        cursor.execute('SELECT subcategory_id, subcategory_name, category_id FROM product_subcategories')
        for subcat_id, subcat_name, cat_id in cursor.fetchall():
            subcategory_cache[(subcat_name, cat_id)] = subcat_id
        # Prepare unique products
        unique_products = df[['Product ID', 'Product Name', 'Category', 'Sub-Category']].drop_duplicates()
        product_rows = []
        for _, row in unique_products.iterrows():
            product_id = row['Product ID']
            product_name = row['Product Name']
            category = row['Category']
            subcategory = row['Sub-Category']
            # Get category_id
            category_id = category_cache.get(category)
            if category_id is None:
                cursor.execute('INSERT INTO product_categories (category_name) VALUES (%s)', (category,))
                conn.commit()
                category_id = cursor.lastrowid
                category_cache[category] = category_id
            # Get subcategory_id
            subcategory_id = subcategory_cache.get((subcategory, category_id))
            if subcategory_id is None:
                cursor.execute('INSERT INTO product_subcategories (subcategory_name, category_id) VALUES (%s, %s)', (subcategory, category_id))
                conn.commit()
                subcategory_id = cursor.lastrowid
                subcategory_cache[(subcategory, category_id)] = subcategory_id
            product_rows.append((product_id, product_name, subcategory_id))
        product_sql = '''INSERT IGNORE INTO products (product_id, product_name, subcategory_id) VALUES (%s, %s, %s)'''
        cursor.executemany(product_sql, product_rows)
        print(f'Inserted {cursor.rowcount} products.')

        # Insert orders
        print('Inserting orders...')
        # Prepare lookup for ship modes
        ship_mode_cache = {}
        cursor.execute('SELECT ship_mode_id, ship_mode_name FROM ship_modes')
        for sm_id, sm_name in cursor.fetchall():
            ship_mode_cache[sm_name] = sm_id
        unique_orders = df[['Order ID', 'Order Date', 'Ship Date', 'Ship Mode', 'Customer ID']].drop_duplicates()
        order_rows = []
        for _, row in unique_orders.iterrows():
            order_id = row['Order ID']
            order_date = pd.to_datetime(row['Order Date']).date()
            ship_date = pd.to_datetime(row['Ship Date']).date()
            ship_mode = row['Ship Mode']
            customer_id = row['Customer ID']
            # Get ship_mode_id
            ship_mode_id = ship_mode_cache.get(ship_mode)
            if ship_mode_id is None:
                cursor.execute('INSERT INTO ship_modes (ship_mode_name) VALUES (%s)', (ship_mode,))
                conn.commit()
                ship_mode_id = cursor.lastrowid
                ship_mode_cache[ship_mode] = ship_mode_id
            order_rows.append((order_id, order_date, ship_date, ship_mode_id, customer_id))
        order_sql = '''INSERT IGNORE INTO orders (order_id, order_date, ship_date, ship_mode_id, customer_id) VALUES (%s, %s, %s, %s, %s)'''
        cursor.executemany(order_sql, order_rows)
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