import os
import sys
import json
import uuid
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from backend.config import get_db_cursor

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PATTERNS_PATH = os.path.join(BASE_DIR, 'data', 'olist_patterns.json')


def _weighted_choice(weight_dict):
    keys = list(weight_dict.keys())
    weights = [float(weight_dict[k]) for k in keys]
    return random.choices(keys, weights=weights, k=1)[0]


def load_patterns():
    if not os.path.exists(PATTERNS_PATH):
        raise FileNotFoundError(
            f"Learned Olist patterns not found at {PATTERNS_PATH}. Run learn_patterns.py first."
        )
    with open(PATTERNS_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_synthetic_orders(count: int = 5, order_timestamp: datetime = None):
    """
    Generates `count` realistic orders using empirical distributions learned from dense Olist history:
    - Calibrated returning-customer rate (~3%, weighted toward recency)
    - Review scores conditioned on delivery delay vs. estimated delivery date
    - Reuses real Olist products & sellers, logs inventory deductions, and triggers stockout alerts.
    """
    patterns = load_patterns()
    now = order_timestamp or datetime.now()

    cat_weights = {cid: info['weight'] for cid, info in patterns['categories'].items()}
    items_pmf = patterns['items_per_order']
    pay_types = patterns['payment_types']
    rev_global = patterns['review_scores']
    rev_by_delay = patterns.get('review_scores_by_delay', {})
    deliv_by_state = patterns['delivery_days_by_state']
    repeat_rate = float(patterns.get('repeat_customer_rate', 0.03))

    generated_orders = []
    alerts_triggered = 0

    with get_db_cursor() as cur:
        # Recent Olist customers ordered by recency so returning buyers weight toward recent cohorts
        cur.execute("""
            SELECT customer_id, city, state, zip_code_prefix, latitude, longitude
            FROM customers
            WHERE source='olist'
            ORDER BY registered_at DESC
            LIMIT 500
        """)
        recent_olist_customers = cur.fetchall()

        cur.execute("SELECT seller_id FROM sellers WHERE source='olist' ORDER BY RAND() LIMIT 200")
        olist_sellers = [r['seller_id'] for r in cur.fetchall()]

        cur.execute("SELECT product_id, category_id, price, cost_price, stock_quantity, reorder_point, title FROM products WHERE source='olist'")
        all_products = cur.fetchall()

        if not recent_olist_customers or not olist_sellers or not all_products:
            return {"generated": 0, "error": "Olist base entities not found. Run etl_olist.py first."}

        prods_by_cat = {}
        for p in all_products:
            prods_by_cat.setdefault(str(p['category_id']), []).append(p)

        # Recency weights: earlier rows (more recent) get higher selection weight
        recency_weights = [1.0 / (1.0 + i * 0.05) for i in range(len(recent_olist_customers))]

        for _ in range(count):
            oid = f"SYN-{uuid.uuid4().hex[:16].upper()}"

            # Calibrated to Olist's empirical ~3% repeat rate (weighted toward recency)
            if random.random() < repeat_rate:
                cust = random.choices(recent_olist_customers, weights=recency_weights, k=1)[0]
                cid = cust['customer_id']
                cust_state = cust['state']
            else:
                template = random.choice(recent_olist_customers)
                cid = f"SYN-CUST-{uuid.uuid4().hex[:12].upper()}"
                cust_state = template['state']
                cur.execute("""
                    INSERT INTO customers (customer_id, city, state, zip_code_prefix, latitude, longitude, registered_at, source)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'synthetic')
                """, (
                    cid, template['city'], template['state'], template['zip_code_prefix'],
                    template['latitude'], template['longitude'], now
                ))

            item_count = int(_weighted_choice(items_pmf))
            order_items = []
            items_total = 0.0
            freight_total = 0.0
            profit_total = 0.0

            for idx in range(1, item_count + 1):
                cat_id = _weighted_choice(cat_weights)
                cat_prods = prods_by_cat.get(cat_id) or all_products
                prod = random.choice(cat_prods)
                seller_id = random.choice(olist_sellers)

                cat_info = patterns['categories'].get(str(prod['category_id']), {'freight_ratio': 0.2})
                unit_price = round(float(prod['price']), 2)
                unit_cost = round(float(prod['cost_price']), 2)
                freight = round(max(5.0, unit_price * float(cat_info.get('freight_ratio', 0.2)) * random.uniform(0.85, 1.15)), 2)
                profit = round(unit_price - unit_cost, 2)

                items_total += unit_price
                freight_total += freight
                profit_total += profit

                order_items.append((
                    oid, idx, prod['product_id'], seller_id,
                    now + timedelta(days=3),
                    unit_price, freight, unit_cost, profit, prod
                ))

            total_amount = round(items_total + freight_total, 2)
            st_stats = deliv_by_state.get(cust_state, {'mean': 12.0, 'std': 4.0})
            est_days = max(3, int(round(st_stats['mean'] + 2)))
            actual_days = max(2, int(round(random.gauss(st_stats['mean'], st_stats['std']))))

            status = random.choices(['delivered', 'shipped', 'processing'], weights=[0.75, 0.15, 0.10])[0]
            deliv_dt = (now + timedelta(days=actual_days)) if status == 'delivered' else None
            est_dt = now + timedelta(days=est_days)

            cur.execute("""
                INSERT INTO orders
                (order_id, customer_id, order_date, approved_at, delivered_customer_date,
                 estimated_delivery_date, status, total_amount, freight_total, total_profit, item_count, source)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'synthetic')
            """, (
                oid, cid, now, now + timedelta(minutes=15), deliv_dt,
                est_dt, status,
                total_amount, round(freight_total, 2), round(profit_total, 2), item_count
            ))

            for item in order_items:
                _oid, _idx, pid, sid, ship_lim, pr, fr, cp, pf, prod_obj = item
                cur.execute("""
                    INSERT INTO order_items
                    (order_id, order_item_id, product_id, seller_id, shipping_limit_date,
                     price, freight_value, cost_price, profit, source)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'synthetic')
                """, (_oid, _idx, pid, sid, ship_lim, pr, fr, cp, pf))

                new_stock = max(0, int(prod_obj['stock_quantity']) - 1)
                prod_obj['stock_quantity'] = new_stock
                cur.execute("UPDATE products SET stock_quantity = %s WHERE product_id = %s", (new_stock, pid))
                cur.execute("""
                    INSERT INTO inventory_logs (product_id, change_amount, new_stock_level, reason, reference_id)
                    VALUES (%s, -1, %s, 'Order Fulfilled', %s)
                """, (pid, new_stock, oid))

                if new_stock <= int(prod_obj['reorder_point']):
                    cur.execute(
                        "SELECT id FROM system_alerts WHERE entity_id = %s AND status = 'Active' LIMIT 1",
                        (pid,)
                    )
                    if not cur.fetchone():
                        cur.execute("""
                            INSERT INTO system_alerts
                            (alert_type, severity, title, message, entity_type, entity_id, status, next_step)
                            VALUES ('Stockout Risk', 'Critical', %s, %s, 'Product', %s, 'Active', %s)
                        """, (
                            f"Live Stockout Risk: {prod_obj['title']}",
                            f"Synthetic order {oid} reduced stock to {new_stock} (reorder point: {prod_obj['reorder_point']}).",
                            pid,
                            f"Replenish {prod_obj['title']}"
                        ))
                        alerts_triggered += 1

            pay_choice = random.choices(pay_types, weights=[p['weight'] for p in pay_types], k=1)[0]
            installments = pay_choice['avg_installments'] if pay_choice['type'] == 'credit_card' else 1
            cur.execute("""
                INSERT INTO payments (order_id, payment_sequential, payment_type, payment_installments, payment_value, source)
                VALUES (%s, 1, %s, %s, %s, 'synthetic')
            """, (oid, pay_choice['type'], installments, total_amount))

            # Condition review score on delivery delay vs estimate
            if deliv_dt is None:
                delay_bucket = 'unknown'
            else:
                delay_days = actual_days - est_days
                if delay_days <= 0:
                    delay_bucket = 'on_time'
                elif delay_days <= 5:
                    delay_bucket = 'late_1_to_5d'
                else:
                    delay_bucket = 'late_over_5d'

            rev_dist = rev_by_delay.get(delay_bucket) or rev_global
            rev_score = int(_weighted_choice(rev_dist))
            cur.execute("""
                INSERT INTO reviews (review_id, order_id, review_score, review_creation_date, source)
                VALUES (%s, %s, %s, %s, 'synthetic')
            """, (f"SYN-REV-{uuid.uuid4().hex[:12].upper()}", oid, rev_score, now))

            generated_orders.append({
                "order_id": oid,
                "customer_id": cid,
                "total_amount": total_amount,
                "item_count": item_count,
                "payment_type": pay_choice['type'],
                "delay_bucket": delay_bucket,
                "review_score": rev_score
            })

    return {
        "generated": len(generated_orders),
        "alerts_triggered": alerts_triggered,
        "orders": generated_orders
    }
