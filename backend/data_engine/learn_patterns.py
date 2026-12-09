import os
import sys
import json
import math
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from backend.config import get_db_cursor

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PATTERNS_PATH = os.path.join(BASE_DIR, 'data', 'olist_patterns.json')
VALIDATION_PATH = os.path.join(BASE_DIR, 'data', 'model_validation.json')


def learn_olist_patterns():
    print("=== LEARNING EMPIRICAL PATTERNS FROM DENSE OLIST (source='olist') ===")
    patterns = {}

    with get_db_cursor() as cur:
        # 1. Orders per hour & weekday
        cur.execute("""
            SELECT HOUR(order_date) as hr, COUNT(*) as cnt
            FROM orders WHERE source = 'olist'
            GROUP BY HOUR(order_date) ORDER BY hr
        """)
        hr_rows = cur.fetchall()
        total_hr = sum(r['cnt'] for r in hr_rows) or 1
        patterns['hourly_weights'] = {str(r['hr']): round(r['cnt'] / total_hr, 6) for r in hr_rows}

        cur.execute("""
            SELECT WEEKDAY(order_date) as wd, COUNT(*) as cnt
            FROM orders WHERE source = 'olist'
            GROUP BY WEEKDAY(order_date) ORDER BY wd
        """)
        wd_rows = cur.fetchall()
        total_wd = sum(r['cnt'] for r in wd_rows) or 1
        patterns['weekday_weights'] = {str(r['wd']): round(r['cnt'] / total_wd, 6) for r in wd_rows}

        # Recent 90-day dense daily order rate
        cur.execute("""
            SELECT COUNT(*) / 90.0 as avg_daily_orders
            FROM orders
            WHERE source = 'olist' AND order_date >= DATE_SUB(NOW(), INTERVAL 90 DAY)
        """)
        avg_daily = float(cur.fetchone()['avg_daily_orders'] or 200.0)
        patterns['avg_daily_orders'] = round(max(10.0, avg_daily), 2)

        # 2. Category popularity & price/freight ranges
        cur.execute("""
            SELECT 
                p.category_id,
                c.category_name,
                COUNT(*) as item_cnt,
                AVG(oi.price) as mean_price,
                MIN(oi.price) as min_price,
                MAX(oi.price) as max_price,
                AVG(oi.freight_value) as mean_freight
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            WHERE oi.source = 'olist'
            GROUP BY p.category_id, c.category_name
            ORDER BY item_cnt DESC
        """)
        cat_rows = cur.fetchall()
        total_items = sum(r['item_cnt'] for r in cat_rows) or 1
        patterns['categories'] = {}
        for r in cat_rows:
            cid = str(r['category_id'])
            mean_p = float(r['mean_price'] or 50.0)
            mean_f = float(r['mean_freight'] or 15.0)
            patterns['categories'][cid] = {
                'name': r['category_name'],
                'weight': round(r['item_cnt'] / total_items, 6),
                'mean_price': round(mean_p, 2),
                'min_price': round(float(r['min_price'] or 5.0), 2),
                'max_price': round(float(r['max_price'] or 500.0), 2),
                'freight_ratio': round(mean_f / max(1.0, mean_p), 4)
            }

        # 3. Payment type mix & installments
        cur.execute("""
            SELECT payment_type, COUNT(*) as cnt, AVG(payment_installments) as avg_inst
            FROM payments WHERE source = 'olist'
            GROUP BY payment_type ORDER BY cnt DESC
        """)
        pay_rows = cur.fetchall()
        total_pay = sum(r['cnt'] for r in pay_rows) or 1
        patterns['payment_types'] = [
            {
                'type': r['payment_type'],
                'weight': round(r['cnt'] / total_pay, 6),
                'avg_installments': max(1, round(float(r['avg_inst'] or 1)))
            }
            for r in pay_rows
        ]

        # 4. Items per order PMF
        cur.execute("""
            SELECT LEAST(item_count, 5) as items_bucket, COUNT(*) as cnt
            FROM orders WHERE source = 'olist' AND item_count > 0
            GROUP BY LEAST(item_count, 5) ORDER BY items_bucket
        """)
        ipo_rows = cur.fetchall()
        total_ipo = sum(r['cnt'] for r in ipo_rows) or 1
        patterns['items_per_order'] = {
            str(r['items_bucket']): round(r['cnt'] / total_ipo, 6) for r in ipo_rows
        }

        # 5. Delivery time by state
        cur.execute("""
            SELECT c.state, AVG(DATEDIFF(o.delivered_customer_date, o.order_date)) as avg_days,
                   STDDEV(DATEDIFF(o.delivered_customer_date, o.order_date)) as std_days
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            WHERE o.source = 'olist' AND o.delivered_customer_date IS NOT NULL
            GROUP BY c.state
        """)
        patterns['delivery_days_by_state'] = {
            r['state']: {
                'mean': round(max(2.0, float(r['avg_days'] or 12.0)), 1),
                'std': round(max(1.0, float(r['std_days'] or 4.0)), 1)
            }
            for r in cur.fetchall()
        }

        # 6. Review score distribution conditioned on delivery delay vs estimate
        cur.execute("""
            SELECT
                CASE
                    WHEN o.delivered_customer_date IS NULL OR o.estimated_delivery_date IS NULL THEN 'unknown'
                    WHEN DATEDIFF(o.delivered_customer_date, o.estimated_delivery_date) <= 0 THEN 'on_time'
                    WHEN DATEDIFF(o.delivered_customer_date, o.estimated_delivery_date) <= 5 THEN 'late_1_to_5d'
                    ELSE 'late_over_5d'
                END as delay_bucket,
                r.review_score,
                COUNT(*) as cnt
            FROM reviews r
            JOIN orders o ON r.order_id = o.order_id
            WHERE r.source = 'olist' AND o.source = 'olist'
            GROUP BY delay_bucket, r.review_score
        """)
        rev_cond_rows = cur.fetchall()
        bucket_totals = {}
        for row in rev_cond_rows:
            b = row['delay_bucket']
            bucket_totals[b] = bucket_totals.get(b, 0) + row['cnt']

        rev_by_delay = {}
        for row in rev_cond_rows:
            b = row['delay_bucket']
            rev_by_delay.setdefault(b, {})[str(row['review_score'])] = round(row['cnt'] / max(1, bucket_totals[b]), 6)
        patterns['review_scores_by_delay'] = rev_by_delay

        # Global fallback
        cur.execute("""
            SELECT review_score, COUNT(*) as cnt
            FROM reviews WHERE source = 'olist'
            GROUP BY review_score ORDER BY review_score
        """)
        rev_rows = cur.fetchall()
        total_rev = sum(r['cnt'] for r in rev_rows) or 1
        patterns['review_scores'] = {str(r['review_score']): round(r['cnt'] / total_rev, 6) for r in rev_rows}

        # 7. True repeat customer rate (~3%)
        cur.execute("""
            SELECT COUNT(*) as total_orders, COUNT(DISTINCT customer_id) as unique_custs
            FROM orders WHERE source = 'olist'
        """)
        rc = cur.fetchone()
        total_ord = max(1, rc['total_orders'])
        repeat_orders = max(0, total_ord - rc['unique_custs'])
        patterns['repeat_customer_rate'] = round(repeat_orders / total_ord, 4)

        # 8. Category-level co-occurrence associations (dense alternative to sparse SKU pairs)
        cur.execute("""
            SELECT 
                LEAST(p1.category_id, p2.category_id) as cat_a,
                GREATEST(p1.category_id, p2.category_id) as cat_b,
                COUNT(DISTINCT oi1.order_id) as pair_cnt
            FROM order_items oi1
            JOIN order_items oi2 ON oi1.order_id = oi2.order_id AND oi1.product_id < oi2.product_id
            JOIN products p1 ON oi1.product_id = p1.product_id
            JOIN products p2 ON oi2.product_id = p2.product_id
            WHERE oi1.source = 'olist' AND oi2.source = 'olist'
              AND p1.category_id != p2.category_id
            GROUP BY cat_a, cat_b
            HAVING pair_cnt >= 10
            ORDER BY pair_cnt DESC
            LIMIT 30
        """)
        patterns['category_associations'] = [
            {"cat_a": r['cat_a'], "cat_b": r['cat_b'], "co_occurrences": int(r['pair_cnt'])}
            for r in cur.fetchall()
        ]

    os.makedirs(os.path.dirname(PATTERNS_PATH), exist_ok=True)
    with open(PATTERNS_PATH, 'w', encoding='utf-8') as f:
        json.dump(patterns, f, indent=2)
    print(f"Saved empirical patterns to {PATTERNS_PATH} (avg_daily_orders={patterns['avg_daily_orders']}, repeat_rate={patterns['repeat_customer_rate']})")
    return patterns


def compute_olist_ml_tables():
    """
    Computes leakage-free RFM + churn and true Market Basket lift (min pair_cnt >= 5)
    strictly from Olist records (source = 'olist', status != 'canceled').
    """
    print("=== COMPUTING LEAKAGE-FREE RFM & MARKET BASKET ON OLIST HISTORY ===")
    with get_db_cursor() as cur:
        cur.execute("""
            SELECT 
                c.customer_id,
                COALESCE(DATEDIFF(NOW(), MAX(o.order_date)), 999) as recency_days,
                COUNT(o.order_id) as frequency,
                COALESCE(SUM(o.total_amount), 0) as monetary_total,
                COALESCE(AVG(o.total_amount), 0) as aov
            FROM customers c
            JOIN orders o ON c.customer_id = o.customer_id
            WHERE c.source = 'olist' AND o.source = 'olist' AND o.status != 'canceled'
            GROUP BY c.customer_id
        """)
        rows = cur.fetchall()

    if rows:
        df = pd.DataFrame(rows)
        df['recency_days'] = df['recency_days'].astype(int)
        df['frequency'] = df['frequency'].astype(int)
        df['monetary_total'] = df['monetary_total'].astype(float)
        df['aov'] = df['aov'].astype(float)

        df['r_score'] = pd.qcut(df['recency_days'].rank(method='first'), 5, labels=[5, 4, 3, 2, 1]).astype(int)
        # Note: ~97% of Olist buyers have frequency=1, so tiering is used instead of degenerate qcut
        df['f_score'] = np.where(df['frequency'] >= 4, 5,
                        np.where(df['frequency'] == 3, 4,
                        np.where(df['frequency'] == 2, 3, 1)))
        df['m_score'] = pd.qcut(df['monetary_total'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)

        median_recency = max(30.0, float(df['recency_days'].median()))

        rfm_inserts = []
        for row in df.itertuples(index=False):
            r_s, f_s, m_s = int(row.r_score), int(row.f_score), int(row.m_score)
            freq_factor = 1.0 + 0.4 * (row.frequency - 1)
            churn_p = round(min(0.98, max(0.02, 1.0 - math.exp(-row.recency_days / (median_recency * 1.4 * freq_factor)))), 4)

            if r_s >= 4 and f_s >= 3:
                seg = 'Champions'
                action = 'Exclusive VIP rewards & early access'
            elif r_s >= 3 and f_s >= 3:
                seg = 'Loyal Customers'
                action = 'Cross-sell high value bundles'
            elif r_s >= 4 and f_s == 1:
                seg = 'Promising Newcomers'
                action = 'Onboarding nurture & 2nd order coupon'
            elif r_s <= 2 and f_s >= 3:
                seg = 'At Risk'
                action = 'Winback email campaign with 15% discount'
            elif r_s == 1 and f_s == 1:
                seg = 'Lost'
                action = 'Re-engagement survey or archive'
            else:
                seg = 'Need Attention'
                action = 'Personalized category recommendations'

            risk = 'Critical' if churn_p >= 0.75 else ('High' if churn_p >= 0.55 else ('Medium' if churn_p >= 0.30 else 'Low'))
            predicted_clv = round(max(0.0, row.monetary_total * (1.0 + (f_s * 0.25) - (churn_p * 0.4))), 2)
            rfm_inserts.append((
                row.customer_id, int(row.recency_days), int(row.frequency),
                round(row.monetary_total, 2), round(row.aov, 2),
                r_s, f_s, m_s, seg, churn_p, predicted_clv, risk, action, 'olist'
            ))

        with get_db_cursor() as cur:
            sql = """
                INSERT INTO customer_rfm
                (customer_id, recency_days, frequency, monetary_total, avg_order_value,
                 r_score, f_score, m_score, rfm_segment, churn_probability, predicted_clv,
                 risk_level, recommended_action, source)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                recency_days=VALUES(recency_days), frequency=VALUES(frequency),
                monetary_total=VALUES(monetary_total), rfm_segment=VALUES(rfm_segment),
                churn_probability=VALUES(churn_probability), predicted_clv=VALUES(predicted_clv),
                risk_level=VALUES(risk_level), recommended_action=VALUES(recommended_action)
            """
            for i in range(0, len(rfm_inserts), 5000):
                cur.executemany(sql, rfm_inserts[i:i + 5000])
        print(f"  Computed RFM & churn for {len(rfm_inserts):,} Olist customers (non-canceled orders).")

    # 2. True Market Basket with minimum pair count >= 5 to avoid sparse lift spikes
    with get_db_cursor() as cur:
        cur.execute("SELECT COUNT(DISTINCT order_id) as total_orders FROM order_items WHERE source = 'olist'")
        total_orders = max(1, cur.fetchone()['total_orders'])

        cur.execute("""
            SELECT product_id, COUNT(DISTINCT order_id) as ord_cnt
            FROM order_items WHERE source = 'olist'
            GROUP BY product_id
        """)
        prod_counts = {r['product_id']: r['ord_cnt'] for r in cur.fetchall()}

        cur.execute("""
            SELECT oi1.product_id as prod_a, oi2.product_id as prod_b, COUNT(DISTINCT oi1.order_id) as pair_cnt
            FROM order_items oi1
            JOIN order_items oi2
              ON oi1.order_id = oi2.order_id
             AND oi1.product_id < oi2.product_id
            WHERE oi1.source = 'olist' AND oi2.source = 'olist'
            GROUP BY oi1.product_id, oi2.product_id
            HAVING pair_cnt >= 5
            ORDER BY pair_cnt DESC
            LIMIT 100
        """)
        pairs = cur.fetchall()

        assoc_inserts = []
        for p in pairs:
            pa, pb, cnt = p['prod_a'], p['prod_b'], p['pair_cnt']
            cnt_a = max(1, prod_counts.get(pa, 1))
            cnt_b = max(1, prod_counts.get(pb, 1))
            p_ab = cnt / total_orders
            p_a = cnt_a / total_orders
            p_b = cnt_b / total_orders
            confidence = cnt / cnt_a
            lift = p_ab / max(1e-9, p_a * p_b)
            assoc_inserts.append((
                pa, pb, round(p_ab, 6), round(min(1.0, confidence), 5),
                round(lift, 4), int(cnt), 'olist'
            ))

        if assoc_inserts:
            cur.executemany("""
                INSERT INTO product_associations
                (product_a_id, product_b_id, support, confidence, lift, co_occurrences, source)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                support=VALUES(support), confidence=VALUES(confidence),
                lift=VALUES(lift), co_occurrences=VALUES(co_occurrences)
            """, assoc_inserts)
        print(f"  Mined {len(assoc_inserts)} Apriori rules (min pair_cnt >= 5) from Olist.")


def run_model_backtests():
    """
    1. Time-split forecast backtest (train up to last 60d, test final 60d) comparing
       Seasonal Naive, Linear+DoW, and Holt-Winters via WAPE & MAPE.
    2. 90-day temporal churn backtest on Olist customers.
    """
    print("=== RUNNING TIME-SPLIT FORECAST & CHURN BACKTESTS ===")
    validation = {}

    with get_db_cursor() as cur:
        # Forecast daily revenue series
        cur.execute("""
            SELECT DATE(o.order_date) as dt, SUM(oi.price) as rev
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            WHERE o.source = 'olist' AND o.status != 'canceled'
            GROUP BY DATE(o.order_date)
            ORDER BY dt ASC
        """)
        rev_rows = cur.fetchall()

        # Churn backtest orders
        cur.execute("""
            SELECT customer_id, order_date
            FROM orders
            WHERE source = 'olist' AND status != 'canceled'
        """)
        ord_rows = cur.fetchall()

    # 1. Forecast backtest
    if len(rev_rows) > 120:
        df = pd.DataFrame(rev_rows)
        df['dt'] = pd.to_datetime(df['dt'])
        df['rev'] = df['rev'].astype(float)
        df = df.set_index('dt').asfreq('D', fill_value=0).reset_index()

        test_days = 60
        train_df = df.iloc[:-test_days].copy()
        test_df = df.iloc[-test_days:].copy()
        y_true = test_df['rev'].values

        def calc_metrics(y_t, y_p):
            wape = float(np.sum(np.abs(y_t - y_p)) / max(1.0, np.sum(y_t)) * 100.0)
            mask = y_t > 0
            mape = float(np.mean(np.abs((y_t[mask] - y_p[mask]) / y_t[mask])) * 100.0) if mask.any() else 0.0
            rmse = float(np.sqrt(np.mean((y_t - y_p) ** 2)))
            return {"wape_pct": round(wape, 2), "mape_pct": round(mape, 2), "rmse": round(rmse, 2)}

        # Model A: Seasonal Naive (last 7 days repeated)
        last_7 = train_df['rev'].iloc[-7:].values
        y_naive = np.array([last_7[i % 7] for i in range(test_days)])

        # Model B: Linear Trend (last 90d of train) + DoW
        recent = train_df.tail(90).copy()
        recent['dow'] = recent['dt'].dt.dayofweek
        mean_r = max(100.0, float(recent['rev'].mean()))
        dow_f = (recent.groupby('dow')['rev'].mean() / mean_r).to_dict()
        x = np.arange(len(recent))
        slope, intercept = np.polyfit(x, recent['rev'].values, 1)
        y_lin = np.array([
            max(0.0, (intercept + slope * (len(recent) + i + 1)) * dow_f.get(d.dayofweek, 1.0))
            for i, d in enumerate(test_df['dt'])
        ])

        # Model C: Holt-Winters Additive (weekly seasonality = 7)
        try:
            hw_train = train_df['rev'].tail(180).values
            hw_model = ExponentialSmoothing(hw_train, trend='add', seasonal='add', seasonal_periods=7).fit(optimized=True)
            y_hw = np.maximum(0.0, hw_model.forecast(test_days))
        except Exception:
            y_hw = y_lin

        m_naive = calc_metrics(y_true, y_naive)
        m_lin = calc_metrics(y_true, y_lin)
        m_hw = calc_metrics(y_true, y_hw)

        candidates = {"seasonal_naive": m_naive, "linear_dow": m_lin, "holt_winters": m_hw}
        best_name = min(candidates, key=lambda k: candidates[k]["wape_pct"])
        validation['forecast_backtest'] = {
            "test_window_days": test_days,
            "models": candidates,
            "best_model": best_name,
            "best_wape_pct": candidates[best_name]["wape_pct"],
            "empirical_residual_rmse": candidates[best_name]["rmse"]
        }
        print(f"  Forecast Backtest (60d): Naive WAPE={m_naive['wape_pct']}%, Linear+DoW WAPE={m_lin['wape_pct']}%, Holt-Winters WAPE={m_hw['wape_pct']}% -> Best: {best_name}")

    # 2. Temporal Churn Backtest (90-day holdout)
    if ord_rows:
        odf = pd.DataFrame(ord_rows)
        odf['order_date'] = pd.to_datetime(odf['order_date'])
        cutoff = odf['order_date'].max() - pd.Timedelta(days=90)
        pre = odf[odf['order_date'] <= cutoff]
        post = odf[odf['order_date'] > cutoff]

        pre_stats = pre.groupby('customer_id').agg(
            last_ord=('order_date', 'max'),
            freq=('order_date', 'count')
        ).reset_index()
        pre_stats['recency'] = (cutoff - pre_stats['last_ord']).dt.days
        med_rec = max(30.0, float(pre_stats['recency'].median()))
        pre_stats['churn_p'] = 1.0 - np.exp(-pre_stats['recency'] / (med_rec * 1.4 * (1.0 + 0.4 * (pre_stats['freq'] - 1))))

        post_buyers = set(post['customer_id'].unique())
        pre_stats['reordered_in_90d'] = pre_stats['customer_id'].isin(post_buyers)

        low_risk = pre_stats[pre_stats['churn_p'] < 0.5]
        high_risk = pre_stats[pre_stats['churn_p'] >= 0.5]

        low_rate = float(low_risk['reordered_in_90d'].mean() * 100) if len(low_risk) else 0.0
        high_rate = float(high_risk['reordered_in_90d'].mean() * 100) if len(high_risk) else 0.0
        overall_rate = float(pre_stats['reordered_in_90d'].mean() * 100)

        validation['churn_backtest'] = {
            "pre_cutoff_customers": int(len(pre_stats)),
            "overall_90d_repeat_rate_pct": round(overall_rate, 3),
            "low_risk_repeat_rate_pct": round(low_rate, 3),
            "high_risk_repeat_rate_pct": round(high_rate, 3),
            "note": "Olist has ~3% lifetime repeat buyers; 90-day holdout repeat rate is naturally low (~0.5-1%)."
        }
        print(f"  Churn Backtest (90d holdout): Low-risk repeat={low_rate:.2f}% vs High-risk repeat={high_rate:.2f}%")

    with open(VALIDATION_PATH, 'w', encoding='utf-8') as f:
        json.dump(validation, f, indent=2)
    print(f"Saved validation metrics to {VALIDATION_PATH}")


if __name__ == '__main__':
    learn_olist_patterns()
    compute_olist_ml_tables()
    run_model_backtests()
