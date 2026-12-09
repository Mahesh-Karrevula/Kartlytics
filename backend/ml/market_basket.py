from backend.config import get_db_cursor


class MarketBasketEngine:
    @staticmethod
    def get_association_rules(min_lift: float = 1.0, limit: int = 25):
        """
        Retrieves Apriori association rules mined strictly from historical Olist co-occurrences.
        """
        with get_db_cursor() as cur:
            query = """
                SELECT 
                    pa.id,
                    pa.product_a_id,
                    pa.product_b_id,
                    pa.support,
                    pa.confidence,
                    pa.lift,
                    pa.co_occurrences,
                    pa.source,
                    p1.title as product_a_title,
                    p1.price as product_a_price,
                    c1.category_name as product_a_category,
                    p2.title as product_b_title,
                    p2.price as product_b_price,
                    c2.category_name as product_b_category
                FROM product_associations pa
                JOIN products p1 ON pa.product_a_id = p1.product_id
                JOIN categories c1 ON p1.category_id = c1.category_id
                JOIN products p2 ON pa.product_b_id = p2.product_id
                JOIN categories c2 ON p2.category_id = c2.category_id
                WHERE pa.lift >= %s AND pa.source = 'olist'
                ORDER BY pa.lift DESC, pa.confidence DESC
                LIMIT %s
            """
            cur.execute(query, (min_lift, limit))
            rows = cur.fetchall()

        rules = []
        for r in rows:
            bundle_price = round(float(r['product_a_price']) + float(r['product_b_price']), 2)
            bundle_savings = round(bundle_price * 0.10, 2)

            rules.append({
                "id": r['id'],
                "source": r['source'],
                "product_a": {
                    "id": r['product_a_id'],
                    "title": r['product_a_title'],
                    "price": float(r['product_a_price']),
                    "category": r['product_a_category']
                },
                "product_b": {
                    "id": r['product_b_id'],
                    "title": r['product_b_title'],
                    "price": float(r['product_b_price']),
                    "category": r['product_b_category']
                },
                "metrics": {
                    "support_pct": round(float(r['support']) * 100, 4),
                    "confidence_pct": round(float(r['confidence']) * 100, 1),
                    "lift": round(float(r['lift']), 2),
                    "co_occurrence_orders": int(r['co_occurrences'])
                },
                "recommended_bundle": {
                    "bundle_price": bundle_price,
                    "suggested_discount_price": round(bundle_price - bundle_savings, 2),
                    "bundle_savings": bundle_savings
                }
            })

        return {"total_rules": len(rules), "trained_on": "source='olist'", "rules": rules}
