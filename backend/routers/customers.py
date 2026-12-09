from fastapi import APIRouter, Query
from typing import Optional
from backend.config import get_db_cursor

router = APIRouter(prefix="/api/customers", tags=["Customers"])


@router.get("/")
def get_customers(
    segment: Optional[str] = None,
    risk_level: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    with get_db_cursor() as cur:
        conditions = ["1=1"]
        params = []

        if segment:
            conditions.append("r.rfm_segment = %s")
            params.append(segment)
        if risk_level:
            conditions.append("r.risk_level = %s")
            params.append(risk_level)
        if search:
            conditions.append("(c.customer_id LIKE %s OR c.city LIKE %s OR c.state LIKE %s)")
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

        where_clause = " AND ".join(conditions)

        cur.execute(f"""
            SELECT COUNT(*) as total
            FROM customers c
            JOIN customer_rfm r ON c.customer_id = r.customer_id
            WHERE {where_clause}
        """, params)
        total = cur.fetchone()['total']

        sql = f"""
            SELECT 
                c.customer_id,
                c.city,
                c.state,
                c.zip_code_prefix,
                c.registered_at,
                c.source,
                r.recency_days,
                r.frequency,
                r.monetary_total,
                r.avg_order_value,
                r.rfm_segment,
                r.churn_probability,
                r.predicted_clv,
                r.risk_level,
                r.recommended_action
            FROM customers c
            JOIN customer_rfm r ON c.customer_id = r.customer_id
            WHERE {where_clause}
            ORDER BY r.monetary_total DESC
            LIMIT %s OFFSET %s
        """
        params.extend([limit, offset])
        cur.execute(sql, params)
        customers = cur.fetchall()

    return {"total": total, "customers": customers}


@router.get("/{customer_id}/orders")
def get_customer_orders(customer_id: str):
    with get_db_cursor() as cur:
        cur.execute("""
            SELECT order_id, order_date, status, total_amount, total_profit, item_count, source
            FROM orders
            WHERE customer_id = %s
            ORDER BY order_date DESC
            LIMIT 20
        """, (customer_id,))
        orders = cur.fetchall()

    return {"customer_id": customer_id, "orders": orders}
