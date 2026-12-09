import math
from backend.config import get_db_cursor


class InventoryRiskEngine:
    @staticmethod
    def get_inventory_risk_report(source: str = "all", limit: int = 100):
        """
        Calculates 60-day daily burn rates with a minimum SKU sales threshold (>= 5 units/60d)
        and category-level fallback for sparse SKUs.
        Note: Olist has no stock/reorder columns; initial stock & reorder points are simulated.
        """
        src_sql = " AND o.source = %s" if source in ("olist", "synthetic") else ""
        params = [source] if source in ("olist", "synthetic") else []

        with get_db_cursor() as cur:
            query = f"""
                SELECT 
                    p.product_id,
                    p.title,
                    p.sku,
                    p.price,
                    p.cost_price,
                    p.stock_quantity,
                    p.reorder_point,
                    c.category_id,
                    c.category_name,
                    COALESCE(sales.units_sold_last_60d, 0) as units_sold_60d
                FROM products p
                JOIN categories c ON p.category_id = c.category_id
                LEFT JOIN (
                    SELECT 
                        oi.product_id,
                        COUNT(oi.id) as units_sold_last_60d
                    FROM order_items oi
                    JOIN orders o ON oi.order_id = o.order_id
                    WHERE o.order_date >= DATE_SUB(NOW(), INTERVAL 60 DAY)
                      AND o.status != 'canceled' {src_sql}
                    GROUP BY oi.product_id
                ) sales ON p.product_id = sales.product_id
            """
            cur.execute(query, params)
            rows = cur.fetchall()

        # Compute category-level average burn rate across active SKUs for sparse fallback
        cat_totals = {}
        cat_counts = {}
        for r in rows:
            cid = r['category_id']
            u = int(r['units_sold_60d'])
            if u > 0:
                cat_totals[cid] = cat_totals.get(cid, 0) + u
                cat_counts[cid] = cat_counts.get(cid, 0) + 1
        cat_avg_daily = {
            cid: max(0.05, round((cat_totals[cid] / max(1, cat_counts[cid])) / 60.0, 2))
            for cid in cat_totals
        }

        inventory_list = []
        critical_count = 0
        warning_count = 0
        healthy_count = 0
        total_inventory_value = 0.0

        for r in rows:
            stock = int(r['stock_quantity'])
            reorder_pt = int(r['reorder_point'])
            units_60d = int(r['units_sold_60d'])
            price = float(r['price'])
            cost = float(r['cost_price'])
            total_inventory_value += stock * cost

            if units_60d >= 5:
                daily_burn = round(units_60d / 60.0, 2)
                velocity_basis = "SKU (60d >= 5)"
            else:
                daily_burn = cat_avg_daily.get(r['category_id'], 0.05)
                velocity_basis = "Category Avg"

            days_remaining = int(math.floor(stock / max(0.05, daily_burn)))

            if days_remaining <= 7 or stock <= (reorder_pt * 0.5):
                risk_status = 'Critical'
                stockout_prob = round(min(99.0, max(80.0, (1.0 - (stock / max(1, reorder_pt))) * 100)), 1)
                critical_count += 1
                recommended_reorder_qty = max(25, int(daily_burn * 45) - stock)
            elif days_remaining <= 21 or stock <= reorder_pt:
                risk_status = 'Warning'
                stockout_prob = round(min(79.0, max(40.0, (1.0 - (stock / max(1, reorder_pt * 2))) * 100)), 1)
                warning_count += 1
                recommended_reorder_qty = max(15, int(daily_burn * 30) - stock)
            else:
                risk_status = 'Healthy'
                stockout_prob = round(max(2.0, min(35.0, 100.0 / max(1, days_remaining))), 1)
                healthy_count += 1
                recommended_reorder_qty = 0

            inventory_list.append({
                "product_id": r['product_id'],
                "title": r['title'],
                "sku": r['sku'],
                "category": r['category_name'],
                "price": price,
                "cost_price": cost,
                "stock_quantity": stock,
                "reorder_point": reorder_pt,
                "daily_burn_rate": daily_burn,
                "velocity_basis": velocity_basis,
                "days_remaining": days_remaining,
                "risk_status": risk_status,
                "stockout_probability_pct": stockout_prob,
                "recommended_reorder_qty": recommended_reorder_qty,
                "estimated_restock_cost": round(recommended_reorder_qty * cost, 2)
            })

        inventory_list.sort(key=lambda x: (x['days_remaining'], -x['daily_burn_rate']))

        return {
            "source": source,
            "summary": {
                "total_skus": len(rows),
                "critical_stockout_skus": critical_count,
                "warning_skus": warning_count,
                "healthy_skus": healthy_count,
                "total_inventory_valuation": round(total_inventory_value, 2),
                "stock_note": "Olist has no stock/reorder columns; initial stock and reorder points are simulated from historical velocity."
            },
            "inventory": inventory_list[:limit]
        }
