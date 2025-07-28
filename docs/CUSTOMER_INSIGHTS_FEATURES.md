# Customer Insights Features

## Overview
The Customer Insights page provides comprehensive analytics and segmentation for customer behavior analysis, helping businesses understand their customer base and make data-driven decisions.

## Key Features

### 1. Enhanced KPI Cards
- **Total Customers**: Active customer count
- **Churn Risk**: Percentage and count of customers at risk
- **Profitable Customers**: Percentage and count of profitable customers
- **New Customers**: Recent customer acquisitions

### 2. RFM Analysis
- **Recency**: How recently a customer made a purchase
- **Frequency**: How often a customer makes purchases
- **Monetary**: How much money a customer spends
- **RFM Scoring**: 1-5 scale for each metric
- **RFM Segments**: Champions, Loyal Customers, At Risk, Can't Lose, Lost

### 3. Customer Lifetime Value (CLV)
- CLV analysis by customer segment
- Average CLV calculations
- CLV distribution across segments

### 4. ML Customer Segmentation
- 4 distinct customer clusters
- Cluster characteristics and behaviors
- Visual cluster plot with descriptions

### 5. Churn Risk Detection
- Automated churn risk identification
- Risk level classification (High, Medium, Low, Safe)
- Detailed customer profiles for at-risk customers

### 6. Regional Distribution
- Customer distribution by geographic regions
- Regional performance analysis

### 7. Profitability Analysis
- Average profit by RFM segment
- Customer value distribution
- Profit margin insights

### 8. Data Tables
- **Top Customers**: Highest value customers with detailed metrics
- **Churn Risk Table**: Customers identified as at-risk
- **RFM Analysis Table**: Detailed RFM scores and segments

### 9. Export Functionality
- CSV export for all data tables
- Downloadable reports for further analysis

## Technical Implementation

### Backend API (`backend/api/customers/insights.php`)
- Comprehensive RFM calculation
- ML cluster integration
- Churn risk detection algorithms
- Performance-optimized data processing

### Frontend (`frontend/pages/customers.html`)
- Responsive design with Tailwind CSS
- Interactive charts using Chart.js
- Real-time data visualization
- Export functionality

### JavaScript (`frontend/js/customers.js`)
- Dynamic chart rendering
- Data processing and visualization
- Export functionality
- Error handling and loading states

## Data Sources
- `data/processed/customer_features.csv`: Customer behavioral data
- `data/ml_results/customer_segments.csv`: ML clustering results
- `data/ml_results/plots/customer_segmentation.png`: Visual cluster plot

## Business Insights
1. **Customer Segmentation**: Identify high-value vs low-value customers
2. **Churn Prevention**: Proactively identify at-risk customers
3. **Revenue Optimization**: Focus on profitable customer segments
4. **Geographic Analysis**: Understand regional customer patterns
5. **Lifetime Value**: Maximize long-term customer value

## Usage
1. Navigate to the Customer Insights page
2. Review KPI cards for quick overview
3. Analyze charts for detailed insights
4. Export data for further analysis
5. Use insights for targeted marketing and retention strategies 