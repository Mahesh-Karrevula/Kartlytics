from fastapi import APIRouter, Query
from typing import Optional
from backend.ml.forecast_engine import ForecastEngine
from backend.ml.customer_intelligence import CustomerIntelligenceEngine
from backend.ml.inventory_risk import InventoryRiskEngine
from backend.ml.market_basket import MarketBasketEngine
from backend.config import get_db_cursor

router = APIRouter(prefix="/api/predictions", tags=["Predictions & ML"])


@router.get("/demand-forecast")
def get_demand_forecast(
    days: int = Query(30, ge=7, le=180),
    category_id: Optional[int] = Query(None),
    discount_scenario: float = Query(0.0, ge=0.0, le=50.0)
):
    """
    Returns time-series forecast trained strictly on Olist history (source='olist').
    """
    return ForecastEngine.get_sales_forecast(
        days_ahead=days,
        category_id=category_id,
        discount_scenario=discount_scenario
    )


@router.get("/rfm-segments")
def get_rfm_segments():
    return CustomerIntelligenceEngine.get_rfm_analysis()


@router.get("/churn-risk")
def get_churn_risk_list(
    limit: int = Query(50, ge=5, le=200),
    risk_level: Optional[str] = Query(None, enum=["Low", "Medium", "High", "Critical"])
):
    return CustomerIntelligenceEngine.get_high_risk_churn_customers(limit=limit, risk_level=risk_level)


@router.get("/inventory-risk")
def get_inventory_risk(source: str = Query("all", enum=["all", "olist", "synthetic"])):
    return InventoryRiskEngine.get_inventory_risk_report(source=source)


@router.get("/market-basket")
def get_market_basket(min_lift: float = Query(1.0, ge=0.5), limit: int = Query(25, ge=5, le=100)):
    return MarketBasketEngine.get_association_rules(min_lift=min_lift, limit=limit)


@router.get("/alerts")
def get_alerts(status: Optional[str] = Query("Active")):
    with get_db_cursor() as cur:
        query = "SELECT * FROM system_alerts WHERE status = %s ORDER BY created_at DESC LIMIT 50" if status else "SELECT * FROM system_alerts ORDER BY created_at DESC LIMIT 50"
        params = [status] if status else []
        cur.execute(query, params)
        rows = cur.fetchall()

    return {"alerts": rows}
