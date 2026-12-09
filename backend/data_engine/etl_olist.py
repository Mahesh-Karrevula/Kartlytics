import os
import sys
import math
import pandas as pd
import numpy as np
import pymysql

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from backend.config import DB_HOST, DB_USER, DB_PASS, DB_NAME, DB_PORT

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OLIST_DIR = os.path.join(BASE_DIR, 'Olist')
SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'schemas', 'schema_v2.sql')


def get_conn(autocommit=False):
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        port=DB_PORT,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=autocommit
    )


def init_schema():
    print("[1/7] Initializing Olist-aligned MySQL schema (schema_v2.sql)...")
    root_conn = pymysql.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASS, port=DB_PORT,
        charset='utf8mb4', autocommit=True
    )
    with root_conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    root_conn.close()

    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        lines = [ln for ln in f if not ln.strip().startswith('--') and not ln.strip().startswith('/*')]
    clean_sql = "".join(lines)

    conn = get_conn(autocommit=True)
    with conn.cursor() as cur:
        for stmt in clean_sql.split(';'):
            stmt = stmt.strip()
            if stmt:
                cur.execute(stmt)
    conn.close()
    print("Schema initialized.")


def batch_insert(conn, sql, rows, batch_size=5000, label="rows"):
    total = len(rows)
    with conn.cursor() as cur:
        for i in range(0, total, batch_size):
            cur.executemany(sql, rows[i:i + batch_size])
        conn.commit()
    print(f"  Inserted {total:,} {label}.")


def to_dt(val):
    if pd.isna(val):
        return None
    return val.to_pydatetime()


def run_etl():
    print("=== STARTING OLIST BATCH ETL ===")
    if not os.path.isdir(OLIST_DIR):
        raise FileNotFoundError(f"Olist directory not found at {OLIST_DIR}")

    init_schema()

    print("[2/7] Loading Olist CSVs & geolocation lookup...")
    geo_df = pd.read_csv(
        os.path.join(OLIST_DIR, 'olist_geolocation_dataset.csv'),
        usecols=['geolocation_zip_code_prefix', 'geolocation_lat', 'geolocation_lng']
    )
    geo_lookup = (
        geo_df.groupby('geolocation_zip_code_prefix')[['geolocation_lat', 'geolocation_lng']]
        .mean()
        .to_dict('index')
    )
    del geo_df

    cat_trans = pd.read_csv(os.path.join(OLIST_DIR, 'product_category_name_translation.csv'))
    trans_map = dict(zip(cat_trans['product_category_name'], cat_trans['product_category_name_english']))

    customers_df = pd.read_csv(os.path.join(OLIST_DIR, 'olist_customers_dataset.csv'))
    sellers_df = pd.read_csv(os.path.join(OLIST_DIR, 'olist_sellers_dataset.csv'))
    products_df = pd.read_csv(os.path.join(OLIST_DIR, 'olist_products_dataset.csv'))
    orders_df = pd.read_csv(os.path.join(OLIST_DIR, 'olist_orders_dataset.csv'))
    items_df = pd.read_csv(os.path.join(OLIST_DIR, 'olist_order_items_dataset.csv'))
    payments_df = pd.read_csv(os.path.join(OLIST_DIR, 'olist_order_payments_dataset.csv'))
    reviews_df = pd.read_csv(os.path.join(OLIST_DIR, 'olist_order_reviews_dataset.csv'))

    print("[3/7] Computing time-alignment offset...")
    for col in [
        'order_purchase_timestamp', 'order_approved_at',
        'order_delivered_carrier_date', 'order_delivered_customer_date',
        'order_estimated_delivery_date'
    ]:
        orders_df[col] = pd.to_datetime(orders_df[col], errors='coerce')

    items_df['shipping_limit_date'] = pd.to_datetime(items_df['shipping_limit_date'], errors='coerce')
    reviews_df['review_creation_date'] = pd.to_datetime(reviews_df['review_creation_date'], errors='coerce')
    reviews_df['review_answer_timestamp'] = pd.to_datetime(reviews_df['review_answer_timestamp'], errors='coerce')

    max_order_dt = orders_df['order_purchase_timestamp'].max()
    # Trim sparse Sep-Oct 2018 collapse (only 20 orders) and anchor on end of dense period (Aug 2018)
    dense_cutoff = pd.Timestamp('2018-08-31 23:59:59')
    orders_df = orders_df[orders_df['order_purchase_timestamp'] <= dense_cutoff].copy()
    max_order_dt = orders_df['order_purchase_timestamp'].max()
    time_offset = pd.Timestamp.now().floor('s') - max_order_dt
    print(f"  Trimmed sparse tail after {dense_cutoff}. Dense max date: {max_order_dt} | Shifting forward by {time_offset}")

    for col in [
        'order_purchase_timestamp', 'order_approved_at',
        'order_delivered_carrier_date', 'order_delivered_customer_date',
        'order_estimated_delivery_date'
    ]:
        orders_df[col] = orders_df[col] + time_offset

    items_df['shipping_limit_date'] = items_df['shipping_limit_date'] + time_offset
    reviews_df['review_creation_date'] = reviews_df['review_creation_date'] + time_offset
    reviews_df['review_answer_timestamp'] = reviews_df['review_answer_timestamp'] + time_offset

    conn = get_conn(autocommit=False)

    # 1. Categories
    print("[4/7] Loading categories, customers, sellers & products...")
    products_df['product_category_name'] = products_df['product_category_name'].fillna('uncategorized')
    unique_pt_cats = sorted(products_df['product_category_name'].unique())

    cat_rows = []
    seen_slugs = set()
    pt_to_en = {}
    for pt in unique_pt_cats:
        en_raw = trans_map.get(pt, pt)
        en_name = en_raw.replace('_', ' ').title()
        slug = en_raw.lower().replace('_', '-').replace(' ', '-')
        if slug in seen_slugs:
            slug = f"{slug}-{len(seen_slugs)}"
        seen_slugs.add(slug)
        pt_to_en[pt] = en_name
        cat_rows.append((en_name, pt, slug, 'Package'))

    batch_insert(
        conn,
        "INSERT INTO categories (category_name, portuguese_name, slug, icon) VALUES (%s, %s, %s, %s)",
        cat_rows,
        label="categories"
    )
    with conn.cursor() as cur:
        cur.execute("SELECT category_id, category_name FROM categories")
        cat_id_map = {r['category_name']: r['category_id'] for r in cur.fetchall()}

    # 2. Customers (map per-order customer_id -> customer_unique_id, keeping only active dense-period customers)
    cust_id_to_unique = dict(zip(customers_df['customer_id'], customers_df['customer_unique_id']))
    orders_df['unique_customer_id'] = orders_df['customer_id'].map(cust_id_to_unique)
    active_unique_custs = set(orders_df['unique_customer_id'].dropna())
    first_order_by_cust = orders_df.groupby('unique_customer_id')['order_purchase_timestamp'].min().to_dict()

    unique_custs = customers_df[customers_df['customer_unique_id'].isin(active_unique_custs)].drop_duplicates(subset=['customer_unique_id']).copy()
    cust_rows = []
    for row in unique_custs.itertuples(index=False):
        geo = geo_lookup.get(row.customer_zip_code_prefix, {})
        reg_dt = first_order_by_cust.get(row.customer_unique_id, pd.Timestamp.now())
        cust_rows.append((
            row.customer_unique_id,
            str(row.customer_city).title()[:120],
            str(row.customer_state)[:32],
            str(row.customer_zip_code_prefix).zfill(5)[:16],
            round(float(geo.get('geolocation_lat', -23.5505)), 6),
            round(float(geo.get('geolocation_lng', -46.6333)), 6),
            to_dt(reg_dt),
            'olist'
        ))
    batch_insert(
        conn,
        """INSERT INTO customers (customer_id, city, state, zip_code_prefix, latitude, longitude, registered_at, source)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        cust_rows,
        label="unique customers"
    )

    # 3. Sellers
    seller_rows = []
    for row in sellers_df.itertuples(index=False):
        geo = geo_lookup.get(row.seller_zip_code_prefix, {})
        seller_rows.append((
            row.seller_id,
            str(row.seller_city).title()[:120],
            str(row.seller_state)[:32],
            str(row.seller_zip_code_prefix).zfill(5)[:16],
            round(float(geo.get('geolocation_lat', -23.5505)), 6),
            round(float(geo.get('geolocation_lng', -46.6333)), 6),
            'olist'
        ))
    batch_insert(
        conn,
        """INSERT INTO sellers (seller_id, city, state, zip_code_prefix, latitude, longitude, source)
           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        seller_rows,
        label="sellers"
    )

    # 4. Products (derive price & sales velocity from order_items, ratings from reviews)
    prod_price_stats = items_df.groupby('product_id').agg(
        avg_price=('price', 'mean'),
        units_sold=('order_item_id', 'count')
    ).to_dict('index')

    # Recent 60d sales for realistic inventory stock assignment
    cutoff_60d = pd.Timestamp.now() - pd.Timedelta(days=60)
    recent_orders = set(orders_df.loc[orders_df['order_purchase_timestamp'] >= cutoff_60d, 'order_id'])
    recent_units = items_df[items_df['order_id'].isin(recent_orders)].groupby('product_id').size().to_dict()

    # Product review averages via order_id -> product_id
    ord_rev = reviews_df.groupby('order_id')['review_score'].agg(['mean', 'count'])
    item_rev = items_df[['order_id', 'product_id']].drop_duplicates().merge(
        ord_rev, on='order_id', how='inner'
    )
    prod_rev_stats = item_rev.groupby('product_id').agg(
        avg_rating=('mean', 'mean'),
        rev_cnt=('count', 'sum')
    ).to_dict('index')

    prod_rows = []
    for row in products_df.itertuples(index=False):
        en_cat = pt_to_en.get(row.product_category_name, 'Uncategorized')
        cid = cat_id_map[en_cat]
        pstat = prod_price_stats.get(row.product_id, {'avg_price': 59.90, 'units_sold': 1})
        price = round(float(pstat['avg_price']), 2)
        cost = round(price * 0.62, 2)
        r_units = int(recent_units.get(row.product_id, 0))
        daily_burn = max(0.2, r_units / 60.0)

        # Deterministic stock derived from velocity + product hash so inventory risk has realistic spread
        h = abs(hash(row.product_id)) % 100
        if h < 8:
            days_cover = 3 + (h % 4)
        elif h < 22:
            days_cover = 10 + (h % 10)
        else:
            days_cover = 30 + (h % 60)
        stock = max(2, int(round(daily_burn * days_cover)))
        reorder_pt = max(5, int(round(daily_burn * 14)))

        rstat = prod_rev_stats.get(row.product_id, {'avg_rating': 4.1, 'rev_cnt': 0})
        title = f"{en_cat} #{row.product_id[:6].upper()}"
        sku = f"OL-{row.product_id[:10].upper()}"

        def clean_int(v):
            return 0 if pd.isna(v) else int(v)

        prod_rows.append((
            row.product_id,
            title[:255],
            cid,
            sku,
            price,
            cost,
            clean_int(row.product_weight_g),
            clean_int(row.product_length_cm),
            clean_int(row.product_height_cm),
            clean_int(row.product_width_cm),
            max(1, clean_int(row.product_photos_qty)),
            round(float(rstat['avg_rating']), 2),
            int(rstat['rev_cnt']),
            stock,
            reorder_pt,
            'olist'
        ))
    batch_insert(
        conn,
        """INSERT INTO products (product_id, title, category_id, sku, price, cost_price,
           weight_g, length_cm, height_cm, width_cm, photos_qty, rating, review_count,
           stock_quantity, reorder_point, source)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        prod_rows,
        label="products"
    )

    # 5. Orders
    print("[5/7] Loading orders & order items...")
    items_df['cost_price'] = (items_df['price'] * 0.62).round(2)
    items_df['profit'] = (items_df['price'] - items_df['cost_price']).round(2)

    order_aggs = items_df.groupby('order_id').agg(
        items_price=('price', 'sum'),
        freight_total=('freight_value', 'sum'),
        total_profit=('profit', 'sum'),
        item_count=('order_item_id', 'count')
    ).to_dict('index')

    order_rows = []
    valid_order_ids = set()
    for row in orders_df.itertuples(index=False):
        agg = order_aggs.get(row.order_id, {'items_price': 0.0, 'freight_total': 0.0, 'total_profit': 0.0, 'item_count': 0})
        total_amt = round(float(agg['items_price']) + float(agg['freight_total']), 2)
        valid_order_ids.add(row.order_id)
        order_rows.append((
            row.order_id,
            row.unique_customer_id,
            to_dt(row.order_purchase_timestamp),
            to_dt(row.order_approved_at),
            to_dt(row.order_delivered_carrier_date),
            to_dt(row.order_delivered_customer_date),
            to_dt(row.order_estimated_delivery_date),
            str(row.order_status)[:32],
            total_amt,
            round(float(agg['freight_total']), 2),
            round(float(agg['total_profit']), 2),
            int(agg['item_count']),
            'olist'
        ))
    batch_insert(
        conn,
        """INSERT INTO orders (order_id, customer_id, order_date, approved_at, delivered_carrier_date,
           delivered_customer_date, estimated_delivery_date, status, total_amount, freight_total,
           total_profit, item_count, source)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        order_rows,
        label="orders"
    )

    # 6. Order Items
    oi_rows = []
    for row in items_df.itertuples(index=False):
        if row.order_id not in valid_order_ids:
            continue
        oi_rows.append((
            row.order_id,
            int(row.order_item_id),
            row.product_id,
            row.seller_id,
            to_dt(row.shipping_limit_date),
            round(float(row.price), 2),
            round(float(row.freight_value), 2),
            round(float(row.cost_price), 2),
            round(float(row.profit), 2),
            'olist'
        ))
    batch_insert(
        conn,
        """INSERT INTO order_items (order_id, order_item_id, product_id, seller_id, shipping_limit_date,
           price, freight_value, cost_price, profit, source)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        oi_rows,
        label="order_items"
    )

    # 7. Payments & Reviews
    print("[6/7] Loading payments & reviews...")
    pay_rows = []
    for row in payments_df.itertuples(index=False):
        if row.order_id not in valid_order_ids:
            continue
        pay_rows.append((
            row.order_id,
            int(row.payment_sequential),
            str(row.payment_type)[:32],
            int(row.payment_installments),
            round(float(row.payment_value), 2),
            'olist'
        ))
    batch_insert(
        conn,
        """INSERT INTO payments (order_id, payment_sequential, payment_type, payment_installments, payment_value, source)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        pay_rows,
        label="payments"
    )

    rev_rows = []
    for row in reviews_df.itertuples(index=False):
        if row.order_id not in valid_order_ids:
            continue
        title = None if pd.isna(row.review_comment_title) else str(row.review_comment_title)[:255]
        msg = None if pd.isna(row.review_comment_message) else str(row.review_comment_message)
        rev_rows.append((
            row.review_id,
            row.order_id,
            int(row.review_score),
            title,
            msg,
            to_dt(row.review_creation_date),
            to_dt(row.review_answer_timestamp),
            'olist'
        ))
    batch_insert(
        conn,
        """INSERT INTO reviews (review_id, order_id, review_score, review_comment_title, review_comment_message,
           review_creation_date, review_answer_timestamp, source)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        rev_rows,
        label="reviews"
    )

    # 8. Seed initial system alerts from real Olist inventory/orders
    print("[7/7] Generating initial system alerts from Olist data...")
    with conn.cursor() as cur:
        cur.execute("""
            SELECT p.product_id, p.title, p.stock_quantity, p.reorder_point
            FROM products p
            WHERE p.stock_quantity <= p.reorder_point
            ORDER BY p.stock_quantity ASC
            LIMIT 2
        """)
        low_prods = cur.fetchall()
        for lp in low_prods:
            cur.execute("""
                INSERT INTO system_alerts (alert_type, severity, title, message, entity_type, entity_id, status, next_step)
                VALUES ('Stockout Risk', 'Critical', %s, %s, 'Product', %s, 'Active', %s)
            """, (
                f"Low Stock: {lp['title']}",
                f"Stock on hand ({lp['stock_quantity']} units) is below reorder point ({lp['reorder_point']}).",
                lp['product_id'],
                f"Create replenishment PO for {lp['product_id']}"
            ))
        conn.commit()

    conn.close()
    print("=== OLIST BATCH ETL COMPLETED SUCCESSFULLY! ===")


if __name__ == '__main__':
    run_etl()
