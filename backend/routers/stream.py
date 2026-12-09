import os
import json
from fastapi import APIRouter, Query
from backend.data_engine.synthetic_generator import generate_synthetic_orders
from backend.config import get_db_cursor

router = APIRouter(prefix="/api/stream", tags=["Live Synthetic Stream"])
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
VALIDATION_PATH = os.path.join(BASE_DIR, 'data', 'model_validation.json')


@router.post("/simulate")
def simulate_live_orders(count: int = Query(5, ge=1, le=100)):
    return generate_synthetic_orders(count=count)


@router.get("/source-summary")
def get_source_summary():
    with get_db_cursor() as cur:
        cur.execute("""
            SELECT 
                source,
                COUNT(*) as order_count,
                COALESCE(SUM(total_amount), 0) as total_revenue,
                MIN(order_date) as min_date,
                MAX(order_date) as max_date
            FROM orders
            GROUP BY source
        """)
        rows = cur.fetchall()

    summary = {}
    for r in rows:
        summary[r['source']] = {
            "orders": int(r['order_count']),
            "revenue": round(float(r['total_revenue']), 2),
            "min_date": str(r['min_date']) if r['min_date'] else None,
            "max_date": str(r['max_date']) if r['max_date'] else None
        }
    return {"sources": summary}


@router.get("/validation")
def get_model_validation():
    if os.path.exists(VALIDATION_PATH):
        with open(VALIDATION_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"message": "Run learn_patterns.py to generate backtest validation metrics."}
