import os
import json
import math
import numpy as np
import pandas as pd
from datetime import timedelta
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from backend.config import get_db_cursor

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
VALIDATION_PATH = os.path.join(BASE_DIR, 'data', 'model_validation.json')


class ForecastEngine:
    @staticmethod
    def get_sales_forecast(days_ahead: int = 30, category_id: int = None, discount_scenario: float = 0.0):
        """
        Time-series forecasting trained STRICTLY on dense Olist history (source='olist').
        Uses Holt-Winters / Linear+DoW with confidence bands calibrated from time-split backtest RMSE.
        Note: Promotional discount elasticity (-1.2) is an assumed scenario parameter, not learned from Olist.
        """
        with get_db_cursor() as cur:
            cat_filter = "AND p.category_id = %s" if category_id else ""
            params = [category_id] if category_id else []

            query = f"""
                SELECT 
                    DATE(o.order_date) as order_date,
                    SUM(oi.price) as daily_revenue,
                    COUNT(oi.id) as daily_units
                FROM orders o
                JOIN order_items oi ON o.order_id = oi.order_id
                JOIN products p ON oi.product_id = p.product_id
                WHERE o.status != 'canceled'
                  AND o.source = 'olist' {cat_filter}
                GROUP BY DATE(o.order_date)
                ORDER BY order_date ASC
            """
            cur.execute(query, params)
            rows = cur.fetchall()

        if not rows:
            return {"historical": [], "forecast": [], "summary": {}}

        df = pd.DataFrame(rows)
        df['order_date'] = pd.to_datetime(df['order_date'])
        df['daily_revenue'] = df['daily_revenue'].astype(float)
        df['daily_units'] = df['daily_units'].astype(int)
        df = df.set_index('order_date').asfreq('D', fill_value=0).reset_index()

        recent_df = df.tail(90).copy() if len(df) >= 90 else df.copy()
        overall_mean = max(100.0, float(recent_df['daily_revenue'].mean()))

        # Load backtest validation metrics if available
        backtest_info = {}
        backtest_rmse = None
        if os.path.exists(VALIDATION_PATH):
            try:
                with open(VALIDATION_PATH, 'r', encoding='utf-8') as f:
                    backtest_info = json.load(f).get('forecast_backtest', {})
                backtest_rmse = backtest_info.get('empirical_residual_rmse')
            except Exception:
                pass

        # Fit Holt-Winters (preferred when >= 28 days of dense history) with Linear+DoW fallback
        hw_preds = None
        model_used = "Linear Trend + Day-of-Week Seasonality"
        try:
            train_series = df['daily_revenue'].tail(180).values
            if len(train_series) >= 28:
                hw_fit = ExponentialSmoothing(
                    train_series, trend='add', seasonal='add', seasonal_periods=7
                ).fit(optimized=True)
                hw_preds = np.maximum(0.0, hw_fit.forecast(days_ahead))
                in_sample_rmse = float(np.sqrt(np.mean(hw_fit.resid ** 2)))
                model_used = "Holt-Winters Additive (7d Seasonality)"
            else:
                in_sample_rmse = float(np.std(train_series))
        except Exception:
            hw_preds = None
            in_sample_rmse = float(np.std(recent_df['daily_revenue'].values))

        if hw_preds is None:
            recent_df['day_of_week'] = recent_df['order_date'].dt.dayofweek
            dow_factors = (recent_df.groupby('day_of_week')['daily_revenue'].mean() / overall_mean).to_dict()
            x = np.arange(len(recent_df))
            y = recent_df['daily_revenue'].values
            slope, intercept = np.polyfit(x, y, 1) if (len(x) > 1 and np.std(x) > 0) else (0.0, overall_mean)
            in_sample_rmse = max(50.0, float(np.std(y - (slope * x + intercept))))

        # Calibrate band width from global backtest RMSE when unfiltered, else in-sample RMSE
        sigma = float(backtest_rmse) if (backtest_rmse and not category_id) else max(50.0, in_sample_rmse)
        elasticity_boost = 1.0 + (discount_scenario * 0.012)

        last_date = df['order_date'].max()
        forecast_points = []
        running_total_forecast = 0.0

        for i in range(1, days_ahead + 1):
            f_date = last_date + timedelta(days=i)
            if hw_preds is not None:
                base_p50 = float(hw_preds[i - 1])
            else:
                dow_factor = dow_factors.get(f_date.dayofweek, 1.0)
                base_p50 = max(50.0, (intercept + slope * (len(recent_df) + i)) * dow_factor)

            p50 = max(0.0, base_p50 * elasticity_boost)
            horizon_spread = sigma * math.sqrt(1.0 + (i / 30.0))
            p10 = max(0.0, p50 - 1.2816 * horizon_spread)
            p90 = p50 + 1.2816 * horizon_spread

            running_total_forecast += p50
            forecast_points.append({
                "date": f_date.strftime("%Y-%m-%d"),
                "p50_prediction": round(p50, 2),
                "p10_lower": round(p10, 2),
                "p90_upper": round(p90, 2),
                "is_forecast": True
            })

        historical_points = [
            {
                "date": row['order_date'].strftime("%Y-%m-%d"),
                "actual_revenue": round(float(row['daily_revenue']), 2),
                "actual_units": int(row['daily_units']),
                "is_forecast": False
            }
            for _, row in df.tail(60).iterrows()
        ]

        growth_rate = round(((forecast_points[-1]['p50_prediction'] - overall_mean) / overall_mean) * 100, 2)

        return {
            "historical": historical_points,
            "forecast": forecast_points,
            "summary": {
                "days_ahead": days_ahead,
                "projected_total_revenue": round(running_total_forecast, 2),
                "projected_daily_average": round(running_total_forecast / days_ahead, 2),
                "baseline_daily_average": round(overall_mean, 2),
                "projected_growth_rate_pct": growth_rate,
                "trained_on": "source='olist' (dense period, leakage-free)",
                "model": model_used,
                "discount_elasticity_note": "Assumed scenario parameter (-1.2), not learned from Olist",
                "backtest_validation": backtest_info
            }
        }
