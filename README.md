# E-Commerce Data Analytics & Predictive Engine (V2.0)

A modern, full-stack enterprise analytics platform and predictive intelligence engine for e-commerce businesses. Built with **FastAPI**, **React 19**, **MySQL/MariaDB**, and machine learning pipelines for predictive sales forecasting, RFM customer segmentation, inventory depletion risk modeling, and market basket association mining.

---

## Architecture Overview

```
E-Commerce-Data-Analytics-Platform/
├── backend/                  # Python FastAPI REST API Backend
│   ├── config.py             # Database configuration & connection pooling
│   ├── main.py               # FastAPI application entrypoint & CORS middleware
│   ├── data_engine/          # Data generation and realistic seeding scripts
│   ├── routers/              # REST API endpoints (Analytics, Predictions, Products, Customers, Alerts)
│   └── ml/                   # Production predictive engines (Forecast, Churn, Inventory, Market Basket)
│
├── frontend/                 # Modern React 19 Single Page Application (SPA)
│   ├── src/
│   │   ├── pages/            # Executive Overview, Forecast, Customers, Inventory, Recommendations, Alerts
│   │   ├── components/       # Responsive Sidebar, Header, KPI cards, interactive charts
│   │   ├── api.js            # Axios client communicating with FastAPI
│   │   └── App.jsx           # Main application routing & tab management
│   ├── index.html            # HTML5 entrypoint
│   └── vite.config.js        # Vite 8 build and bundler configuration
│
├── database/                 # Database schema definitions
│   ├── schema.sql            # Normalized relational schema (V2)
│   └── schemas/schema_v2.sql # Canonical schema with tables, indices & views
│
├── ml/                       # Machine Learning training pipeline & models
│   ├── models/               # XGBoost + ARIMA sales predictor
│   ├── data_processing/      # Historical aggregation & feature engineering
│   └── run_ml_pipeline.py    # Pipeline runner
│
├── data/                     # Data assets and precomputed ML results
│   ├── superstore.csv        # Baseline e-commerce dataset
│   └── ml_results/           # Exported JSON forecasts and recommendations
│
└── requirements.txt          # Python dependencies
```

---

## Core Features & Intelligence Modules

1. **Executive Overview & Real-Time KPIs**:
   - Total Gross Revenue, Profit Margins, Total Orders, Average Order Value (AOV).
   - Monthly and quarterly revenue trends with period-over-period growth comparisons.
   - Category performance breakdown and multi-channel traffic attribution.

2. **Demand Forecasting Engine**:
   - Time-series forward forecasting (7 to 180 days ahead).
   - Category-level projections and interactive discount scenario simulation.

3. **Customer Intelligence & RFM Segmentation**:
   - Recency, Frequency, and Monetary (RFM) clustering.
   - Churn probability scoring and customer lifetime value (CLV) estimation.

4. **Inventory Risk & Depletion Horizon**:
   - Daily inventory burn rate calculation and stockout probability scoring.
   - Automatic replenishment recommendations and reorder priority horizon.

5. **Market Basket Mining & Product Recommendations**:
   - Association rule mining (Support, Confidence, and Lift).
   - "Frequently Bought Together" bundle discovery.

6. **Live Anomaly & System Alerts**:
   - Real-time alerts for sales anomalies, stockout risks, and margin drops.
   - One-click resolution and action triggers.

---

## Quick Start Guide

### Prerequisites

- **Python 3.9+**
- **Node.js 18+ & npm**
- **MySQL / MariaDB** (Running locally on port `3306`)

---

### 1. Database Configuration

1. Ensure MySQL is running on port `3306`.
2. Configure credentials in [`backend/config.py`](file:///c:/xampp/htdocs/E-Commerce-Data-Analytics-Platform/backend/config.py) (or set environment variables `DB_HOST`, `DB_USER`, `DB_PASS`, `DB_NAME`).
3. Seed the database with high-fidelity realistic orders and analytics data:
   ```bash
   python -m backend.data_engine.seed_real_data
   ```

---

### 2. Backend (FastAPI REST API)

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the FastAPI development server:
   ```bash
   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
   ```
   *Alternatively:*
   ```bash
   python backend/main.py
   ```
3. Interactive API documentation:
   - **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

### 3. Frontend (React SPA)

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. Open the application in your browser:
   - [http://localhost:5173](http://localhost:5173)

To build the production bundle:
```bash
npm run build
```

---

## REST API Endpoints Reference

| Endpoint | Method | Description |
| :--- | :---: | :--- |
| `/api/analytics/kpis` | `GET` | Executive metrics (Revenue, Profit, Margin, Orders, AOV) |
| `/api/analytics/sales-trend` | `GET` | Historical sales and profit trends (monthly, weekly, daily) |
| `/api/analytics/category-performance` | `GET` | Breakdown of sales and profits by category |
| `/api/analytics/traffic-attribution` | `GET` | Sessions, conversions, and conversion rate by source |
| `/api/predictions/demand-forecast` | `GET` | Predictive demand forecasting with discount simulation |
| `/api/predictions/rfm-segments` | `GET` | RFM customer segment distribution and counts |
| `/api/predictions/churn-risk` | `GET` | Churn risk analysis and flagged high-risk accounts |
| `/api/predictions/inventory-risk` | `GET` | Burn rate, days to stockout, and reorder suggestions |
| `/api/predictions/market-basket` | `GET` | Association rules mining with support, confidence, lift |
| `/api/alerts-live/feed` | `GET` | Active system and business intelligence alerts |
| `/api/alerts-live/resolve` | `POST` | Acknowledge and resolve alerts |

---

## License

This project is licensed under the MIT License. See [LICENSE](file:///c:/xampp/htdocs/E-Commerce-Data-Analytics-Platform/LICENSE) for details.