# Advanced E-Commerce Analytics Platform

## Project Statement
A comprehensive platform designed to empower e-commerce businesses with advanced analytics, actionable insights, and predictive modeling. The system integrates data processing, backend APIs, a modular frontend dashboard, and machine learning to drive data-driven decision-making for sales, customers, and products.

## Objectives
- Provide real-time and historical analytics for sales, customers, and products
- Enable data-driven business decisions through interactive dashboards
- Integrate machine learning for sales forecasting, customer segmentation, and profitability analysis
- Offer modular, extensible architecture for future enhancements
- Ensure ease of deployment and use for technical and non-technical users

## Quick Start: How to Run the Project

### Prerequisites
- XAMPP (Apache + MySQL) installed and running
- Python 3.9+ (for ML modules)

### 1. Database Setup
- Import the database schema and sample data:
  - `database/schemas/database_schema.sql`
  - `database/migrations/data_migration_script.sql`
- Default database: `ecommerce_analytics` (see `config/database.php` for credentials)

### 2. Backend (PHP API)
- Place the project folder in your XAMPP `htdocs` directory
- Start Apache and MySQL from XAMPP Control Panel
- Test API endpoints (e.g., `http://localhost/Internship_project/backend/api/stats/summary.php`)

### 3. Frontend (Dashboard)
- Access the dashboard at: `http://localhost/Internship_project/frontend/`
- Main entry point: `http://localhost/Internship_project/`

### 4. Machine Learning Modules
- Navigate to the `ml/` directory
- Install dependencies: `pip install -r ml/requirements.txt`
- Run the ML pipeline: `python ml/run_ml_pipeline.py`
- Outputs are saved to `data/ml_results/` for use by backend APIs

### 5. Troubleshooting & More
- See `docs/deployment/SETUP_GUIDE.md` for detailed setup, troubleshooting, and production deployment instructions
- See `docs/PROJECT_STRUCTURE.md` for a full breakdown of folders and roles

## Project Overview

A platform for e-commerce analytics integrating data processing, backend APIs, a modular frontend, and machine learning for sales analytics, customer segmentation, product performance tracking, and predictive analytics.

## Completed Features

- Data ingestion and processing: Cleans and aggregates sales data, generates monthly sales summaries and customer-level features.
- Backend REST APIs: PHP endpoints for sales, customers, products, and predictions.
- Frontend dashboard: HTML/CSS/JS structure for dashboard and analytics pages. (Visualization and export features are pending.)
- Machine learning integration: Automated pipeline for data processing and ML model training. Predicts future sales, profit, customer segments, and profitability. Outputs results for use in APIs and future dashboard visualizations.
- Testing: Unit and integration tests for backend and ML modules.

## Directory Structure

data/ - Raw and processed datasets, ML results
backend/ - PHP APIs, controllers, models, middleware
frontend/ - HTML, CSS, JS, and component structure
ml/ - Data processing scripts, ML models, pipeline runner, requirements
database/ - Schemas, migrations, queries
docs/ - Documentation

## Machine Learning Modules

### Data Processing
Cleans raw sales data, handles missing values, extracts date features, and aggregates monthly sales and customer-level statistics for ML tasks.

### ML Pipeline Overview

- Sales Prediction: XGBoost with ARIMA Features. Combines ARIMA's temporal insights (trend, seasonality, residuals) with XGBoost for superior accuracy through comprehensive feature engineering and optimal hyperparameters.
- Profit Prediction: XGBoost Regression. Chosen for handling non-linear relationships and complex feature interactions in profit prediction.
- Customer Segmentation: K-Means Clustering. Chosen for efficient unsupervised segmentation on numerical features.
- Profitability Classification: Logistic Regression. Chosen for binary classification and probability estimates.
- Product Recommendation: Currently recommends top 5 products by sales. Advanced methods planned.
- Anomaly Detection: Flags months with sales >2 standard deviations from mean. Advanced methods planned.

### Integration & Outputs

The ML workflow is automated and outputs predictions and results to data/ml_results/ for use by backend APIs. Algorithms are chosen for interpretability, performance, and suitability for business analytics.

## Testing

Unit tests for backend PHP models and controllers. Integration tests for API endpoints and ML pipeline outputs.

## Roadmap / Pending Features

- Data export (CSV/PDF)
- Dashboard visualization
- Advanced ML models for recommendations and anomaly detection
- User authentication and roles

## References

See docs/PROJECT_STRUCTURE.md for detailed file and folder descriptions. See ml/requirements.txt for ML dependencies.

For questions or contributions, refer to the main README or contact the project team. 