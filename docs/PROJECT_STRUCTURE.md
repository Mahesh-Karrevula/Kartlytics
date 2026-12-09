# Advanced E-Commerce Analytics Platform (V2) - Project Structure

## 📁 Complete Folder Structure

```
E-Commerce-Data-Analytics-Platform/
├── 📊 data/                           # Dataset files and precomputed predictions
│   ├── superstore.csv                 # Core e-commerce transaction dataset
│   └── ml_results/                    # Machine learning output JSONs
│
├── 🎨 frontend/                       # Modern React 19 SPA (Vite + Recharts + Lucide)
│   ├── public/                        # Static assets (favicons, SVGs)
│   ├── src/
│   │   ├── components/                # Modular UI components (Sidebar, Header, Cards)
│   │   ├── pages/                     # Application pages
│   │   │   ├── ExecutiveOverview.jsx  # KPI dashboard & macro trends
│   │   │   ├── DemandForecast.jsx     # Predictive sales forecast & scenario modeling
│   │   │   ├── CustomerIntelligence.jsx # RFM clusters & churn risk analytics
│   │   │   ├── InventoryRisk.jsx      # Stockout risk & automated PO recommendations
│   │   │   ├── Recommendations.jsx    # Market basket association rules
│   │   │   └── AlertsCenter.jsx       # Real-time anomaly alerts feed
│   │   ├── api.js                     # Centralized Axios client for FastAPI
│   │   ├── App.jsx                    # Root app layout and navigation
│   │   ├── App.css                    # Component layout styles
│   │   └── index.css                  # Core CSS design tokens & utilities
│   ├── package.json                   # React dependencies and scripts
│   └── vite.config.js                 # Vite bundler configuration
│
├── 🔧 backend/                        # Python FastAPI REST API Backend
│   ├── config.py                      # MySQL database connection pool & settings
│   ├── main.py                        # FastAPI entrypoint, CORS, route registry
│   ├── routers/                       # API route handlers
│   │   ├── analytics.py               # Executive KPIs, sales trends, category performance
│   │   ├── predictions.py             # Forecasts, RFM segments, inventory risk, market basket
│   │   ├── products.py                # Top-selling and category listings
│   │   ├── customers.py               # Customer demographic and segment queries
│   │   └── alerts_live.py             # Live alerts feed and resolution endpoints
│   ├── ml/                            # Production predictive intelligence engines
│   │   ├── forecast_engine.py         # Demand forecasting algorithms
│   │   ├── customer_intelligence.py   # RFM segmentation & churn scoring
│   │   ├── inventory_risk.py          # Burn rates & stockout risk horizon
│   │   └── market_basket.py           # Apriori / association rule mining
│   └── data_engine/                   # Database seeding and migration
│       └── seed_real_data.py          # High-fidelity realistic dataset generator
│
├── 🗄️ database/                       # Database Schema & Definitions
│   ├── schema.sql                     # Canonical normalized MySQL schema
│   └── schemas/
│       └── schema_v2.sql              # V2 database schema definition
│
├── 🤖 ml/                             # Machine Learning Training Pipelines
│   ├── models/                        # Saved models & predictors (sales_predictor.py)
│   ├── data_processing/               # Historical aggregation & preprocessing
│   └── run_ml_pipeline.py             # Pipeline execution script
│
├── 📈 assets/                         # Static brand assets
│   └── icons/                         # Logo and branding files
│
├── 📚 docs/                           # Project Documentation
│   ├── database/
│   │   └── ER_Diagram.md              # Entity-Relationship diagram
│   ├── CUSTOMER_INSIGHTS_FEATURES.md  # Customer analytics documentation
│   ├── ML_PANEL_FEATURES.md           # Machine learning documentation
│   └── PROJECT_STRUCTURE.md           # This file
│
├── 📄 requirements.txt                # Python environment dependencies
├── 📄 README.md                       # Comprehensive project guide & API docs
├── 📄 LICENSE                         # MIT License
└── 📄 .gitignore                      # Git ignore rules
```