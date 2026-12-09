from fastapi import APIRouter, Query
from backend.config import get_db_cursor

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


def _source_clause(source: str, alias: str = ""):
    prefix = f"{alias}." if alias else ""
    if source in ("olist", "synthetic"):
        return f" AND {prefix}source = %s", [source]
    return "", []


@router.get("/kpis")
def get_executive_kpis(source: str = Query("all", enum=["all", "olist", "synthetic"])):
    """
    Returns executive high-level metrics: Total Revenue, Total Orders, Average Order Value (AOV),
    Total Profit, Profit Margin %, Active Customers, and 30d MoM growth.
    Supports strict separation between 'olist' (real) and 'synthetic' (simulated) data.
    """
    src_sql, src_params = _source_clause(source)

    with get_db_cursor() as cur:
        cur.execute(f"""
            SELECT 
                COALESCE(SUM(total_amount), 0) as total_revenue,
                COALESCE(SUM(total_profit), 0) as total_profit,
                COUNT(order_id) as total_orders,
                COALESCE(AVG(total_amount), 0) as aov,
                COUNT(DISTINCT customer_id) as active_customers
            FROM orders
            WHERE status != 'canceled' {src_sql}
        """, src_params)
        all_time = cur.fetchone()

        cur.execute(f"""
            SELECT 
                COALESCE(SUM(total_amount), 0) as revenue_30d,
                COALESCE(SUM(total_profit), 0) as profit_30d,
                COUNT(order_id) as orders_30d,
                COALESCE(AVG(total_amount), 0) as aov_30d
            FROM orders
            WHERE status != 'canceled'
              AND order_date >= DATE_SUB(NOW(), INTERVAL 30 DAY) {src_sql}
        """, src_params)
        last_30d = cur.fetchone()

        cur.execute(f"""
            SELECT 
                COALESCE(SUM(total_amount), 0) as prev_revenue_30d,
                COUNT(order_id) as prev_orders_30d
            FROM orders
            WHERE status != 'canceled'
              AND order_date >= DATE_SUB(NOW(), INTERVAL 60 DAY)
              AND order_date < DATE_SUB(NOW(), INTERVAL 30 DAY) {src_sql}
        """, src_params)
        prev_30d = cur.fetchone()

        rev_now = float(last_30d['revenue_30d'])
        rev_prev = float(prev_30d['prev_revenue_30d'])
        rev_growth = round(((rev_now - rev_prev) / max(1.0, rev_prev)) * 100, 1) if rev_prev > 0 else 0.0

        ord_now = int(last_30d['orders_30d'])
        ord_prev = int(prev_30d['prev_orders_30d'])
        ord_growth = round(((ord_now - ord_prev) / max(1, ord_prev)) * 100, 1) if ord_prev > 0 else 0.0

        total_rev = float(all_time['total_revenue'])
        total_prof = float(all_time['total_profit'])
        margin_pct = round((total_prof / max(1.0, total_rev)) * 100, 1)

    return {
        "source": source,
        "total_revenue": total_rev,
        "total_profit": total_prof,
        "profit_margin_pct": margin_pct,
        "total_orders": int(all_time['total_orders']),
        "average_order_value": round(float(all_time['aov']), 2),
        "active_customers": int(all_time['active_customers']),
        "period_30d": {
            "revenue": rev_now,
            "profit": float(last_30d['profit_30d']),
            "orders": ord_now,
            "aov": round(float(last_30d['aov_30d']), 2),
            "revenue_mom_growth_pct": rev_growth,
            "orders_mom_growth_pct": ord_growth
        }
    }


@router.get("/sales-trend")
def get_sales_trend(
    interval: str = Query("monthly", enum=["daily", "weekly", "monthly"]),
    source: str = Query("all", enum=["all", "olist", "synthetic"])
):
    src_sql, src_params = _source_clause(source)
    with get_db_cursor() as cur:
        if interval == "daily":
            cur.execute(f"""
                SELECT 
                    DATE(order_date) as period,
                    SUM(total_amount) as revenue,
                    SUM(total_profit) as profit,
                    COUNT(order_id) as orders
                FROM orders
                WHERE status != 'canceled' AND order_date >= DATE_SUB(NOW(), INTERVAL 60 DAY) {src_sql}
                GROUP BY DATE(order_date)
                ORDER BY period ASC
            """, src_params)
        elif interval == "weekly":
            cur.execute(f"""
                SELECT 
                    DATE_FORMAT(order_date, '%%Y-W%%u') as period,
                    SUM(total_amount) as revenue,
                    SUM(total_profit) as profit,
                    COUNT(order_id) as orders
                FROM orders
                WHERE status != 'canceled' AND order_date >= DATE_SUB(NOW(), INTERVAL 26 WEEK) {src_sql}
                GROUP BY DATE_FORMAT(order_date, '%%Y-W%%u')
                ORDER BY period ASC
            """, src_params)
        else:
            cur.execute(f"""
                SELECT 
                    DATE_FORMAT(order_date, '%%Y-%%m') as period,
                    SUM(total_amount) as revenue,
                    SUM(total_profit) as profit,
                    COUNT(order_id) as orders
                FROM orders
                WHERE status != 'canceled' {src_sql}
                GROUP BY DATE_FORMAT(order_date, '%%Y-%%m')
                ORDER BY period ASC
            """, src_params)
        rows = cur.fetchall()

    trend = [
        {
            "period": str(r['period']),
            "revenue": round(float(r['revenue']), 2),
            "profit": round(float(r['profit']), 2),
            "orders": int(r['orders'])
        }
        for r in rows
    ]
    return {"interval": interval, "source": source, "trend": trend}


@router.get("/category-performance")
def get_category_performance(source: str = Query("all", enum=["all", "olist", "synthetic"])):
    src_sql, src_params = _source_clause(source, alias="o")
    with get_db_cursor() as cur:
        cur.execute(f"""
            SELECT 
                c.category_id,
                c.category_name,
                c.icon,
                SUM(oi.price) as revenue,
                SUM(oi.profit) as profit,
                COUNT(oi.id) as units_sold,
                COUNT(DISTINCT oi.order_id) as order_count
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            JOIN orders o ON oi.order_id = o.order_id
            WHERE o.status != 'canceled' {src_sql}
            GROUP BY c.category_id, c.category_name, c.icon
            ORDER BY revenue DESC
        """, src_params)
        rows = cur.fetchall()

    total_rev = sum(float(r['revenue']) for r in rows) or 1.0
    categories = []
    for r in rows:
        rev = float(r['revenue'])
        prof = float(r['profit'])
        categories.append({
            "category_id": r['category_id'],
            "name": r['category_name'],
            "icon": r['icon'],
            "revenue": round(rev, 2),
            "profit": round(prof, 2),
            "margin_pct": round((prof / max(1.0, rev)) * 100, 1),
            "revenue_share_pct": round((rev / total_rev) * 100, 1),
            "units_sold": int(r['units_sold']),
            "orders": int(r['order_count'])
        })
    return {"source": source, "categories": categories}


@router.get("/traffic-attribution")
def get_traffic_attribution(source: str = Query("all", enum=["all", "olist", "synthetic"])):
    """
    Returns payment method distribution (from Olist payments table) as channel/payment attribution.
    """
    src_sql, src_params = _source_clause(source, alias="o")
    with get_db_cursor() as cur:
        cur.execute(f"""
            SELECT 
                py.payment_type as source_name,
                COUNT(DISTINCT py.order_id) as order_count,
                SUM(py.payment_value) as revenue,
                AVG(py.payment_value) as aov
            FROM payments py
            JOIN orders o ON py.order_id = o.order_id
            WHERE o.status != 'canceled' {src_sql}
            GROUP BY py.payment_type
            ORDER BY revenue DESC
        """, src_params)
        rows = cur.fetchall()

    total_rev = sum(float(r['revenue']) for r in rows) or 1.0
    channels = []
    for r in rows:
        rev = float(r['revenue'])
        channels.append({
            "source": r['source_name'].replace('_', ' ').title(),
            "orders": int(r['order_count']),
            "revenue": round(rev, 2),
            "aov": round(float(r['aov']), 2),
            "revenue_share_pct": round((rev / total_rev) * 100, 1)
        })
    return {"source": source, "traffic_sources": channels}
