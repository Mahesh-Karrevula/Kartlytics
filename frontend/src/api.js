import axios from 'axios';

export const API_BASE = 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 20000,
});

// Analytics & KPIs (supports source: 'all' | 'olist' | 'synthetic')
export const fetchExecutiveKPIs = (source = 'all') =>
  api.get(`/api/analytics/kpis?source=${source}`).then(res => res.data);
export const fetchSalesTrend = (interval = 'monthly', source = 'all') =>
  api.get(`/api/analytics/sales-trend?interval=${interval}&source=${source}`).then(res => res.data);
export const fetchCategoryPerformance = (source = 'all') =>
  api.get(`/api/analytics/category-performance?source=${source}`).then(res => res.data);
export const fetchTrafficAttribution = (source = 'all') =>
  api.get(`/api/analytics/traffic-attribution?source=${source}`).then(res => res.data);

// Demand Forecasting (trained strictly on Olist history)
export const fetchDemandForecast = (days = 30, categoryId = null, discount = 0) => {
  let url = `/api/predictions/demand-forecast?days=${days}&discount_scenario=${discount}`;
  if (categoryId) url += `&category_id=${categoryId}`;
  return api.get(url).then(res => res.data);
};

// Customer RFM & Churn Intelligence
export const fetchRfmSegments = () => api.get('/api/predictions/rfm-segments').then(res => res.data);
export const fetchChurnRiskList = (limit = 50, riskLevel = null) => {
  let url = `/api/predictions/churn-risk?limit=${limit}`;
  if (riskLevel) url += `&risk_level=${riskLevel}`;
  return api.get(url).then(res => res.data);
};

// Inventory Risk & Stockout Depletion
export const fetchInventoryRisk = (source = 'all') =>
  api.get(`/api/predictions/inventory-risk?source=${source}`).then(res => res.data);

// Market Basket Association Rules
export const fetchMarketBasket = (minLift = 1.0) =>
  api.get(`/api/predictions/market-basket?min_lift=${minLift}`).then(res => res.data);

// System Alerts & Anomalies
export const fetchLiveAlerts = () => api.get('/api/alerts-live/feed').then(res => res.data);
export const resolveLiveAlert = (alertId, actionType = 'resolve') =>
  api.post('/api/alerts-live/resolve', { alert_id: alertId, action_type: actionType }).then(res => res.data);

// Products
export const fetchTopSelling = (limit = 6, source = 'all') =>
  api.get(`/api/products/top-selling?limit=${limit}&source=${source}`).then(res => res.data);
export const fetchCategories = () => api.get('/api/products/categories').then(res => res.data);

// Live Synthetic Stream & Source Separation
export const simulateLiveOrders = (count = 5) =>
  api.post(`/api/stream/simulate?count=${count}`).then(res => res.data);
export const fetchSourceSummary = () =>
  api.get('/api/stream/source-summary').then(res => res.data);

export default api;
