from fastapi import APIRouter, Query
from typing import Optional
from backend.config import get_db_cursor

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get("/")
def get_products(
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    with get_db_cursor() as cur:
        conditions = ["1=1"]
        params = []

        if category_id:
            conditions.append("p.category_id = %s")
            params.append(category_id)
        if search:
            conditions.append("(p.title LIKE %s OR p.sku LIKE %s)")
            params.extend([f"%{search}%", f"%{search}%"])

        where_clause = " AND ".join(conditions)
        cur.execute(f"SELECT COUNT(*) as total FROM products p WHERE {where_clause}", params)
        total = cur.fetchone()['total']

        sql = f"""
            SELECT 
                p.product_id,
                p.title,
                p.sku,
                p.price,
                p.cost_price,
                p.rating,
                p.review_count,
                p.stock_quantity,
                p.reorder_point,
                p.source,
                c.category_id,
                c.category_name
            FROM products p
            JOIN categories c ON p.category_id = c.category_id
            WHERE {where_clause}
            ORDER BY p.rating DESC, p.stock_quantity ASC
            LIMIT %s OFFSET %s
        """
        params.extend([limit, offset])
        cur.execute(sql, params)
        products = cur.fetchall()

    return {"total": total, "products": products}


@router.get("/top-selling")
def get_top_selling_products(
    limit: int = 10,
    source: str = Query("all", enum=["all", "olist", "synthetic"])
):
    src_sql = " AND o.source = %s" if source in ("olist", "synthetic") else ""
    params = [source, limit] if source in ("olist", "synthetic") else [limit]

    with get_db_cursor() as cur:
        cur.execute(f"""
            SELECT 
                p.product_id,
                p.title,
                p.sku,
                p.price,
                c.category_name,
                COUNT(oi.id) as units_sold,
                SUM(oi.price) as total_revenue,
                SUM(oi.profit) as total_profit
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            JOIN orders o ON oi.order_id = o.order_id
            WHERE o.status != 'canceled' {src_sql}
            GROUP BY p.product_id, p.title, p.sku, p.price, c.category_name
            ORDER BY total_revenue DESC
            LIMIT %s
        """, params)
        rows = cur.fetchall()

    return {"source": source, "top_products": rows}


@router.get("/categories")
def get_categories():
    with get_db_cursor() as cur:
        cur.execute("""
            SELECT c.category_id, c.category_name, c.slug, c.icon, COUNT(p.product_id) as product_count
            FROM categories c
            LEFT JOIN products p ON c.category_id = p.category_id
            GROUP BY c.category_id, c.category_name, c.slug, c.icon
            ORDER BY product_count DESC
        """)
        rows = cur.fetchall()
    return {"categories": rows}
