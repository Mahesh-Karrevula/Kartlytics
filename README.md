# Advanced E-Commerce Analytics Platform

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