from backend.config import get_db_cursor


class CustomerIntelligenceEngine:
    @staticmethod
    def get_rfm_analysis():
        """
        Fetches live RFM metrics and segment aggregations trained on Olist history.
        """
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT 
                    rfm_segment,
                    risk_level,
                    COUNT(*) as customer_count,
                    AVG(recency_days) as avg_recency,
                    AVG(frequency) as avg_frequency,
                    AVG(monetary_total) as avg_monetary,
                    SUM(monetary_total) as total_revenue,
                    AVG(churn_probability) as avg_churn_rate,
                    AVG(predicted_clv) as avg_predicted_clv,
                    MAX(recommended_action) as recommended_action
                FROM customer_rfm
                WHERE source = 'olist'
                GROUP BY rfm_segment, risk_level
                ORDER BY total_revenue DESC
            """)
            segments = cur.fetchall()

            cur.execute("""
                SELECT 
                    COUNT(*) as total_customers,
                    AVG(recency_days) as overall_avg_recency,
                    AVG(frequency) as overall_avg_frequency,
                    AVG(monetary_total) as overall_avg_monetary,
                    AVG(churn_probability) as overall_churn_rate,
                    SUM(predicted_clv) as total_pipeline_clv
                FROM customer_rfm
                WHERE source = 'olist'
            """)
            summary = cur.fetchone()

        formatted_segments = []
        for s in segments:
            formatted_segments.append({
                "segment": s['rfm_segment'],
                "risk_level": s['risk_level'],
                "customer_count": int(s['customer_count']),
                "avg_recency_days": round(float(s['avg_recency'] or 0), 1),
                "avg_frequency": round(float(s['avg_frequency'] or 0), 1),
                "avg_monetary": round(float(s['avg_monetary'] or 0), 2),
                "total_revenue": round(float(s['total_revenue'] or 0), 2),
                "avg_churn_rate_pct": round(float(s['avg_churn_rate'] or 0) * 100, 1),
                "avg_predicted_clv": round(float(s['avg_predicted_clv'] or 0), 2),
                "recommended_action": s['recommended_action']
            })

        return {
            "summary": {
                "total_customers": int(summary['total_customers'] or 0),
                "avg_recency_days": round(float(summary['overall_avg_recency'] or 0), 1),
                "avg_frequency": round(float(summary['overall_avg_frequency'] or 0), 1),
                "avg_monetary": round(float(summary['overall_avg_monetary'] or 0), 2),
                "overall_churn_rate_pct": round(float(summary['overall_churn_rate'] or 0) * 100, 1),
                "total_pipeline_clv": round(float(summary['total_pipeline_clv'] or 0), 2),
                "trained_on": "source='olist'"
            },
            "segments": formatted_segments
        }

    @staticmethod
    def get_high_risk_churn_customers(limit: int = 50, risk_level: str = None):
        """
        Returns individual Olist customer profiles ranked by churn probability and monetary value.
        """
        with get_db_cursor() as cur:
            risk_filter = "AND r.risk_level = %s" if risk_level else ""
            params = [risk_level, limit] if risk_level else [limit]

            query = f"""
                SELECT 
                    c.customer_id,
                    c.city,
                    c.state,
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
                FROM customer_rfm r
                JOIN customers c ON r.customer_id = c.customer_id
                WHERE r.source = 'olist' {risk_filter}
                ORDER BY r.churn_probability DESC, r.monetary_total DESC
                LIMIT %s
            """
            cur.execute(query, params)
            rows = cur.fetchall()

        customers = []
        for r in rows:
            cid = r['customer_id']
            customers.append({
                "customer_id": cid,
                "name": f"Customer #{cid[:8].upper()}",
                "email": f"{r['city']}, {r['state']} • {r['source']}",
                "location": f"{r['city']}, {r['state']}",
                "recency_days": r['recency_days'],
                "frequency": r['frequency'],
                "monetary_total": float(r['monetary_total']),
                "avg_order_value": float(r['avg_order_value']),
                "segment": r['rfm_segment'],
                "churn_risk_pct": round(float(r['churn_probability']) * 100, 1),
                "predicted_clv": float(r['predicted_clv']),
                "risk_level": r['risk_level'],
                "action": r['recommended_action']
            })

        return {"total": len(customers), "customers": customers}
