let dashboardData = {
    stats: {},
    charts: {},
    tables: {}
};

const API_BASE_URL = '/api/';
const API_KEY = 'testkey';

document.addEventListener('DOMContentLoaded', function () {
    console.log('🚀 Dashboard initializing...');

    initializeDashboard();

    setupEventListeners();

    loadDashboardData();

    loadRecentSalesFeed();

    loadTrafficSourceChart();

    loadDashboardAlertsPanel();

    loadMLInsightWidgets();

    if (window.location.pathname.includes('customers.html')) {
        enhanceCustomerInsightsPage();
        loadAICustomerAnalytics();
    }
});

async function loadRecentSalesFeed() {
    try {
        const response = await fetchAPI('sales/recent-orders');
        if (!response || !response.data) throw new Error('No recent sales data');
        renderRecentSalesFeed(response.data);
    } catch (error) {
        console.error('Failed to load recent sales feed:', error);
        const tbody = document.querySelector('#recent-sales-feed tbody');
        if (tbody) tbody.innerHTML = '<tr><td colspan="4" class="text-red-400">Failed to load recent sales.</td></tr>';
    }
}

function renderRecentSalesFeed(orders) {
    const tbody = document.querySelector('#recent-sales-feed tbody');
    if (!tbody) return;
    if (!orders || orders.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="text-gray-400">No recent sales found.</td></tr>';
        return;
    }
    tbody.innerHTML = orders.map(order => `
        <tr>
            <td class="py-2 px-4">${order.order_id}</td>
            <td class="py-2 px-4">${formatDate(order.order_date)}</td>
            <td class="py-2 px-4">${order.customer_name}</td>
            <td class="py-2 px-4">${formatCurrency(order.order_total)}</td>
        </tr>
    `).join('');
}

async function loadTrafficSourceChart() {
    try {
        const response = await fetchAPI('traffic/sources');
        if (!response || !response.data) throw new Error('No traffic source data');
        renderTrafficSourceChart(response.data);
    } catch (error) {
        console.error('Failed to load traffic source data:', error);
        const ctx = document.getElementById('trafficSourceChart');
        if (ctx) {
            ctx.parentNode.innerHTML += '<div class="text-red-400">Failed to load traffic source data.</div>';
        }
    }
}

function renderTrafficSourceChart(data) {
    const ctx = document.getElementById('trafficSourceChart');
    if (!ctx) return;
    const labels = Object.keys(data);
    const values = Object.values(data);
    if (window.trafficSourceChart && typeof window.trafficSourceChart.destroy === 'function') {
        window.trafficSourceChart.destroy();
    }
    window.trafficSourceChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: [
                    '#14b8a6', '#6366f1', '#f59e42', '#f43f5e', '#a3e635', '#fbbf24', '#38bdf8'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'bottom',
                    labels: { color: '#fff' }
                },
                title: {
                    display: false
                }
            }
        }
    });
}

async function loadDashboardAlertsPanel() {
    try {
        const response = await fetchAPI('predictions/predicted-sales');
        const anomalies = response && response.data && response.data.anomalies && response.data.anomalies.anomalies ? response.data.anomalies.anomalies : [];
        renderDashboardAlertsPanel(anomalies);
    } catch (error) {
        console.error('Failed to load dashboard alerts:', error);
        const panel = document.getElementById('dashboard-alerts-panel');
        if (panel) panel.innerHTML = '<div class="text-red-400">Failed to load alerts.</div>';
    }
}

function renderDashboardAlertsPanel(anomalies) {
    const panel = document.getElementById('dashboard-alerts-panel');
    if (!panel) return;
    if (!anomalies || anomalies.length === 0) {
        panel.innerHTML = '<div class="text-gray-400">No recent alerts.</div>';
        return;
    }
    panel.innerHTML = anomalies.slice(0, 3).map(a => {
        const color = a.Severity === 'High' ? 'red' : a.Severity === 'Medium' ? 'yellow' : 'blue';
        return `<div class="flex items-center gap-3 mb-2 p-2 rounded border-l-4 border-${color}-500 bg-gray-900/60">
            <i class="fas fa-exclamation-triangle text-${color}-400"></i>
            <div>
                <span class="font-semibold text-${color}-400">${a.Severity}</span>
                <span class="ml-2 text-gray-200">${a.Type} - ${a.Category}</span><br>
                <span class="text-xs text-gray-400">${a.Date}</span>
            </div>
        </div>`;
    }).join('');
}

async function loadMLInsightWidgets() {
    try {
        // Load multiple AI/ML insights
        const [predictionsResponse, aiSummaryResponse, anomaliesResponse, clvResponse] = await Promise.all([
            fetchAPI('predictions/predicted-sales'),
            fetchAPI('ml/ai_predictions?action=summary'),
            fetchAPI('ml/ai_predictions?action=anomalies&limit=5'),
            fetchAPI('ml/ai_predictions?action=clv&limit=10')
        ]);

        const mlData = {
            predictions: predictionsResponse?.data || {},
            aiSummary: aiSummaryResponse?.data || {},
            anomalies: anomaliesResponse?.data || {},
            clv: clvResponse?.data || {}
        };

        renderMLInsightWidgets(mlData);
    } catch (error) {
        console.error('Failed to load ML insight widgets:', error);
        const el = document.getElementById('ml-insight-widgets');
        if (el) el.innerHTML = '<div class="text-red-400">Failed to load ML insights.</div>';
    }
}

function renderMLInsightWidgets(data) {
    const el = document.getElementById('ml-insight-widgets');
    if (!el) return;

    // Extract data from different AI/ML sources
    let nextMonthPrediction = '-';
    if (data.predictions.future_sales && Array.isArray(data.predictions.future_sales.predictions) && data.predictions.future_sales.predictions.length > 0) {
        nextMonthPrediction = formatCurrency(data.predictions.future_sales.predictions[0]);
    }

    let topSegment = '-';
    if (data.predictions.customer_segments && data.predictions.customer_segments.segment_distribution) {
        const segments = data.predictions.customer_segments.segment_distribution;
        const top = Object.entries(segments).sort((a, b) => b[1] - a[1])[0];
        if (top) topSegment = `${top[0]} (${top[1]})`;
    }

    let anomalyCount = '-';
    if (data.anomalies && data.anomalies.total_anomalies) {
        anomalyCount = data.anomalies.total_anomalies;
    }

    let aiModelsTrained = '-';
    if (data.aiSummary && data.aiSummary.advanced_results && data.aiSummary.advanced_results.models_trained) {
        aiModelsTrained = data.aiSummary.advanced_results.models_trained.length;
    }

    let topClvCategory = '-';
    if (data.clv && data.clv.summary) {
        const clvSummary = data.clv.summary;
        const topCategory = Object.entries(clvSummary).sort((a, b) => b[1].count - a[1].count)[0];
        if (topCategory) {
            topClvCategory = `${topCategory[0]} (${topCategory[1].count})`;
        }
    }

    el.innerHTML = `
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
            <div class="bg-gray-900/60 rounded-xl p-4 flex flex-col items-center">
                <span class="text-sm text-fuchsia-400 font-semibold mb-1">🧠 AI Models Trained</span>
                <span class="text-2xl font-bold text-fuchsia-200">${aiModelsTrained}</span>
            </div>
            <div class="bg-gray-900/60 rounded-xl p-4 flex flex-col items-center">
                <span class="text-sm text-fuchsia-400 font-semibold mb-1">📈 Next Month Sales</span>
                <span class="text-2xl font-bold text-fuchsia-200">${nextMonthPrediction}</span>
            </div>
            <div class="bg-gray-900/60 rounded-xl p-4 flex flex-col items-center">
                <span class="text-sm text-fuchsia-400 font-semibold mb-1">👥 Top Segment</span>
                <span class="text-2xl font-bold text-fuchsia-200">${topSegment}</span>
            </div>
            <div class="bg-gray-900/60 rounded-xl p-4 flex flex-col items-center">
                <span class="text-sm text-fuchsia-400 font-semibold mb-1">🚨 Anomalies Detected</span>
                <span class="text-2xl font-bold text-fuchsia-200">${anomalyCount}</span>
            </div>
            <div class="bg-gray-900/60 rounded-xl p-4 flex flex-col items-center">
                <span class="text-sm text-fuchsia-400 font-semibold mb-1">💰 Top CLV Category</span>
                <span class="text-2xl font-bold text-fuchsia-200">${topClvCategory}</span>
            </div>
        </div>
    `;
}

function formatDate(dateStr) {
    const d = new Date(dateStr);
    if (isNaN(d)) return dateStr;
    return d.toLocaleString();
}

function initializeDashboard() {
    console.log('📊 Initializing dashboard components...');

    initializeCharts();

    setupNavigation();

    setupLoadingStates();
}

async function loadDashboardData() {
    try {
        showLoadingState();

        const [statsData, salesData, categoryData, productData, regionData, mlPredictions] = await Promise.all([
            fetchAPI('stats/summary'),
            fetchAPI('sales/monthly'),
            fetchAPI('sales/by-category'),
            fetchAPI('products/top'),
            fetchAPI('sales/by-region'),
            fetchAPI('predictions/predicted-sales')
        ]);
        console.log("Calling updateSalesChart with:", salesData.data);
        updateDashboardStats(statsData.data);
        updateSalesChart(salesData.data);
        console.log("Called updateSalesChart");
        updateCategoryChart(categoryData.data);
        updateProductTable(productData.data);
        updateRegionChart(regionData.data);
        console.log('ML predictions response:', mlPredictions);
        updateMLCharts(mlPredictions.data);

        hideLoadingState();

        console.log('✅ Dashboard data loaded successfully');

    } catch (error) {
        console.error('❌ Error loading dashboard data:', error);
        showErrorMessage('Failed to load dashboard data. Please try again.');
        hideLoadingState();
    }
}

async function fetchAPI(endpoint, options = {}) {
    // Don't add .php for certain endpoints that are handled by the API router
    const shouldAddPhp = !endpoint.includes('ai_predictions') && !endpoint.includes('customer_recommendations');
    const url = shouldAddPhp ? `${API_BASE_URL}${endpoint}.php` : `${API_BASE_URL}${endpoint}`;
    console.log("Calling API:", url);

    const token = localStorage.getItem('authToken');

    const defaultOptions = {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'X-API-KEY': API_KEY,
            ...(token ? { 'Authorization': `Bearer ${token}` } : {})
        }
    };

    const config = { ...defaultOptions, ...options };

    try {
        const response = await fetch(url, config);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        return data;

    } catch (error) {
        console.error(`API Error (${endpoint}):`, error);
        if (window.Sentry) Sentry.captureException(error);
        throw error;
    }
}

function updateDashboardStats(data) {
    if (!data) return;
    const elTotalSales = document.getElementById('total-sales');
    if (elTotalSales) elTotalSales.textContent = formatCurrency(data.total_sales || 0);
    const elTotalOrders = document.getElementById('total-orders');
    if (elTotalOrders) elTotalOrders.textContent = formatNumber(data.total_orders || 0);
    const elTotalCustomers = document.getElementById('total-customers');
    if (elTotalCustomers) elTotalCustomers.textContent = formatNumber(data.total_customers || 0);
    const elProfitMargin = document.getElementById('profit-margin');
    if (elProfitMargin) elProfitMargin.textContent = formatPercentage(data.profit_margin || 0);
    const elConversionRate = document.getElementById('conversion-rate');
    if (elConversionRate) elConversionRate.textContent = formatPercentage(data.conversion_rate || 0);
    const elAvgOrderValue = document.getElementById('avg-order-value');
    if (elAvgOrderValue) elAvgOrderValue.textContent = formatCurrency(data.avg_order_value || 0);
    dashboardData.stats = data;
    console.log('📈 Dashboard stats updated');
    console.log("updateDashboardStats received:", data);
    console.log("Raw values:", data.total_sales, data.total_orders, data.total_customers, data.profit_margin, data.conversion_rate, data.avg_order_value);
}

function updateSalesChart(data) {
    try {
        console.log("updateSalesChart received:", data);
        if (!data || !data.length) {

            const ctx = document.getElementById('salesChart');
            if (!ctx) return;
            if (dashboardData.charts.sales) {
                dashboardData.charts.sales.destroy();
            }
            dashboardData.charts.sales = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: ['Jan', 'Feb', 'Mar'],
                    datasets: [
                        { label: 'Sales', data: [100, 200, 300], borderColor: '#007bff', fill: false },
                        { label: 'Profit', data: [10, 20, 30], borderColor: '#28a745', fill: false }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { labels: { color: '#fff' } },
                        title: { display: true, text: 'Monthly Sales & Profit Trend', color: '#fff' }
                    },
                    scales: {
                        x: { ticks: { color: '#fff' }, title: { color: '#fff' }, grid: { color: 'rgba(255,255,255,0.15)' } },
                        y: { ticks: { color: '#fff' }, title: { color: '#fff' }, grid: { color: 'rgba(255,255,255,0.15)' } }
                    }
                }
            });
            console.log('📊 Dummy sales chart rendered (no real data)');
            return;
        }

        const ctx = document.getElementById('salesChart');
        if (!ctx) return;

        const months = data.map(item => item.month);
        const sales = data.map(item => parseFloat(item.total_sales));
        const profit = data.map(item => parseFloat(item.total_profit));

        const chartData = {
            labels: months,
            datasets: [{
                label: 'Sales',
                data: sales,
                borderColor: '#007bff',
                backgroundColor: 'rgba(0, 123, 255, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }, {
                label: 'Profit',
                data: profit,
                borderColor: '#28a745',
                backgroundColor: 'rgba(40, 167, 69, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        };

        if (dashboardData.charts.sales) {
            dashboardData.charts.sales.destroy();
        }

        dashboardData.charts.sales = new Chart(ctx, {
            type: 'line',
            data: chartData,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: { color: '#fff' }
                    },
                    title: {
                        display: true,
                        text: 'Monthly Sales & Profit Trend',
                        color: '#fff'
                    }
                },
                scales: {
                    x: {
                        ticks: { color: '#fff' },
                        title: { color: '#fff' },
                        grid: { color: 'rgba(255,255,255,0.15)' }
                    },
                    y: {
                        beginAtZero: true,
                        ticks: {
                            color: '#fff',
                            callback: function (value) {
                                return '$' + value.toLocaleString();
                            }
                        },
                        title: { color: '#fff' },
                        grid: { color: 'rgba(255,255,255,0.15)' }
                    }
                }
            }
        });

        console.log('📊 Sales chart updated');
    } catch (e) {
        console.error("Error in updateSalesChart:", e);
    }
}

function updateCategoryChart(data) {
    if (!data || !data.length) return;
    const ctx = document.getElementById('categoryChart');
    if (!ctx) return;
    const chartData = {
        labels: data.map(item => item.category_name),
        datasets: [{
            data: data.map(item => item.total_sales),
            backgroundColor: [
                '#007bff', '#28a745', '#ffc107', '#dc3545', '#6c757d', '#17a2b8'
            ],
            borderWidth: 2,
            borderColor: '#fff'
        }]
    };
    if (dashboardData.charts.category) {
        dashboardData.charts.category.destroy();
    }
    dashboardData.charts.category = new Chart(ctx, {
        type: 'doughnut',
        data: chartData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#fff' }
                },
                title: {
                    display: true,
                    text: 'Sales Distribution by Category',
                    color: '#fff'
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            const i = context.dataIndex;
                            const item = data[i];
                            return `${item.category_name}: $${parseFloat(item.total_sales).toLocaleString()} | Margin: ${(item.profit_margin * 100).toFixed(1)}% | Class: ${item.margin_class}`;
                        }
                    }
                }
            }
        }
    });
    console.log('🥧 Category chart updated');
}

function updateProductTable(data) {
    if (!data || !data.length) return;
    const tbody = document.querySelector('#topProductsTable tbody');
    if (!tbody) return;
    tbody.innerHTML = '';
    data.forEach(product => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${product.product_name}</td>
            <td>${product.category}</td>
            <td>${formatCurrency(product.total_sales)}</td>
            <td>${formatCurrency(product.total_profit)}</td>
            <td>${formatCurrency(product.total_cost)}</td>
            <td>${(product.profit_margin * 100).toFixed(1)}%</td>
            <td><span class="badge badge-${product.margin_class.toLowerCase()}">${product.margin_class}</span></td>
        `;
        tbody.appendChild(row);
    });
    console.log('📋 Product table updated');
}

function updateRegionChart(data) {
    if (!data || !data.length) return;
    const ctx = document.getElementById('regionChart');
    if (!ctx) return;
    const chartData = {
        labels: data.map(item => item.region),
        datasets: [{
            label: 'Sales',
            data: data.map(item => item.total_sales),
            backgroundColor: [
                'rgba(0, 123, 255, 0.8)',
                'rgba(40, 167, 69, 0.8)',
                'rgba(255, 193, 7, 0.8)',
                'rgba(220, 53, 69, 0.8)'
            ],
            borderWidth: 1,
            borderColor: '#fff'
        }]
    };
    if (dashboardData.charts.region) {
        dashboardData.charts.region.destroy();
    }
    dashboardData.charts.region = new Chart(ctx, {
        type: 'bar',
        data: chartData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false,
                    labels: { color: '#fff' }
                },
                title: {
                    display: true,
                    text: 'Sales by Region',
                    color: '#fff'
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            const i = context.dataIndex;
                            const item = data[i];
                            return `${item.region}: $${parseFloat(item.total_sales).toLocaleString()} | Margin: ${(item.profit_margin * 100).toFixed(1)}% | Class: ${item.margin_class}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: 'rgba(255,255,255,0.15)' }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: '#fff',
                        callback: function (value) {
                            return '$' + value.toLocaleString();
                        }
                    },
                    title: { color: '#fff' },
                    grid: { color: 'rgba(255,255,255,0.15)' }
                }
            }
        }
    });
    console.log('🗺️ Region chart updated');
}

function updateMLCharts(data) {
    console.log('updateMLCharts received:', data);

    if (data.future_sales && data.future_sales.predictions) {
        const ctx = document.getElementById('mlFutureSalesChart');
        if (ctx) {
            if (window.mlFutureSalesChart && typeof window.mlFutureSalesChart.destroy === 'function') {
                window.mlFutureSalesChart.destroy();
            }
            window.mlFutureSalesChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.future_sales.predictions.map((_, i) => `Future ${i + 1}`),
                    datasets: [{
                        label: 'Sales Prediction',
                        data: data.future_sales.predictions.map(Number),
                        borderColor: '#14b8a6',
                        backgroundColor: 'rgba(20,184,166,0.1)',
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { labels: { color: '#fff' } },
                        title: { display: true, text: 'Future Sales Prediction', color: '#fff' }
                    },
                    scales: {
                        x: { ticks: { color: '#fff' }, grid: { color: 'rgba(255,255,255,0.15)' } },
                        y: { ticks: { color: '#fff' }, grid: { color: 'rgba(255,255,255,0.15)' } }
                    }
                }
            });
        }
    }

    if (data.customer_segments && data.customer_segments.segment_distribution) {
        const ctx = document.getElementById('mlCustomerSegmentsChart');
        if (ctx) {
            if (window.mlCustomerSegmentsChart && typeof window.mlCustomerSegmentsChart.destroy === 'function') {
                window.mlCustomerSegmentsChart.destroy();
            }
            window.mlCustomerSegmentsChart = new Chart(ctx, {
                type: 'pie',
                data: {
                    labels: Object.keys(data.customer_segments.segment_distribution),
                    datasets: [{
                        data: Object.values(data.customer_segments.segment_distribution),
                        backgroundColor: ['#14b8a6', '#3b82f6', '#f59e42', '#a855f7', '#ef4444']
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: { color: '#fff' }
                        },
                        title: {
                            display: true,
                            text: 'Customer Segment Distribution',
                            color: '#fff'
                        }
                    }
                }
            });
        }
    }
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}

function formatNumber(number) {
    return new Intl.NumberFormat('en-US').format(number);
}

function formatPercentage(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'percent',
        minimumFractionDigits: 1,
        maximumFractionDigits: 1
    }).format(value / 100);
}

function showLoadingState() {
    document.body.classList.add('loading');
    showMessage('Loading dashboard data...', 'info');
}

function hideLoadingState() {
    document.body.classList.remove('loading');
}

function showMessage(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    toast.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(toast);

    setTimeout(() => {
        if (toast.parentNode) {
            toast.remove();
        }
    }, 5000);
}

function showErrorMessage(message) {
    showMessage(message, 'danger');
}

function setupEventListeners() {
    const refreshBtn = document.querySelector('[data-action="refresh"]');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', loadDashboardData);
    }
}

function setupNavigation() {
    const currentSection = window.location.hash.substring(1) || 'dashboard';
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${currentSection}`) {
            link.classList.add('active');
        }
    });
}

function navigateToSection(section) {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });

    const activeLink = document.querySelector(`[href="#${section}"]`);
    if (activeLink) {
        activeLink.classList.add('active');
    }

    loadSectionData(section);
}

function loadSectionData(section) {
    console.log(`📄 Loading data for section: ${section}`);

    switch (section) {
        case 'sales':
            loadSalesAnalytics();
            break;
        case 'customers':
            loadCustomerInsights();
            break;
        case 'products':
            loadProductPerformance();
            break;
        case 'predictions':
            loadMLPredictions();
            break;
        default:
            loadDashboardData();
    }
}

async function loadSalesAnalytics() {
    try {
        const data = await fetchAPI('sales/analytics');
        console.log('📈 Sales analytics loaded');
    } catch (error) {
        console.error('Error loading sales analytics:', error);
    }
}

async function loadCustomerInsights() {
    try {
        const response = await fetchAPI('customers/insights');
        if (!response || !response.data) throw new Error('No customer data received');
        const data = response.data;
        const elTotal = document.getElementById('customerTotal');
        if (elTotal) elTotal.textContent = formatNumber(data.total_customers || 0);
        const elSegments = document.getElementById('customerSegments');
        if (elSegments && data.segments) {
            elSegments.innerHTML = '<ul class="list-disc list-inside">' +
                data.segments.map(s => `<li>${s.segment}: ${formatNumber(s.count)}</li>`).join('') +
                '</ul>';
        }
        const elTop = document.getElementById('customerTop');
        if (elTop && data.top_customers) {
            elTop.innerHTML = '<ol class="list-decimal list-inside">' +
                data.top_customers.map(c => `<li>${c.customer_id} ($${parseFloat(c.total_sales).toLocaleString()}) <span class='badge badge-${c.margin_class ? c.margin_class.toLowerCase() : 'low'}'>${c.margin_class || ''}</span> <span class='text-xs text-gray-400'>(Recency: ${c.recency})</span></li>`).join('') +
                '</ol>';
        }
        const elRegions = document.getElementById('customerRegions');
        if (elRegions && data.regions) {
            elRegions.innerHTML = '<ul class="list-disc list-inside">' +
                data.regions.map(r => `<li>${r.region}: ${formatNumber(r.customer_count)}</li>`).join('') +
                '</ul>';
        }
    } catch (error) {
        if (window.Sentry) Sentry.captureException(error);
        const section = document.getElementById('customerInsightsSection');
        if (section) section.innerHTML = '<div class="text-red-400">Failed to load customer insights.</div>';
    }
}

async function loadProductPerformance() {
    try {
        const data = await fetchAPI('products/performance');
        console.log('📦 Product performance loaded');
    } catch (error) {
        console.error('Error loading product performance:', error);
    }
}

async function loadMLPredictions() {
    try {
        const response = await fetchAPI('predictions/predicted-sales');
        if (!response || !response.data) throw new Error('No ML data received');
        const data = response.data;

        if (data.future_sales && data.future_sales.predictions) {
            const ctx = document.getElementById('mlFutureSalesChart');
            if (ctx) {
                const recent = (data.recent_sales || []).reverse();
                const future = data.future_sales.predictions;
                const labels = [];
                const salesData = [];
                recent.forEach(item => {
                    labels.push(item.month);
                    salesData.push(item.total_sales);
                });
                for (let i = 1; i <= future.length; i++) {
                    labels.push('Future ' + i);
                    salesData.push(future[i - 1]);
                }
                if (window.mlFutureSalesChart) window.mlFutureSalesChart.destroy();
                window.mlFutureSalesChart = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels,
                        datasets: [{
                            label: 'Sales Prediction',
                            data: salesData,
                            borderColor: '#14b8a6',
                            backgroundColor: 'rgba(20,184,166,0.1)',
                            fill: true,
                            tension: 0.4
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: { title: { display: true, text: 'Future Sales Predictions' } }
                    }
                });
            }
        }

        if (data.customer_segments && data.customer_segments.segment_distribution) {
            const ctx = document.getElementById('mlCustomerSegmentsChart');
            if (ctx) {
                const labels = Object.keys(data.customer_segments.segment_distribution);
                const values = Object.values(data.customer_segments.segment_distribution);
                if (window.mlCustomerSegmentsChart) window.mlCustomerSegmentsChart.destroy();
                window.mlCustomerSegmentsChart = new Chart(ctx, {
                    type: 'pie',
                    data: {
                        labels,
                        datasets: [{
                            data: values,
                            backgroundColor: ['#14b8a6', '#3b82f6', '#f59e42', '#a855f7', '#ef4444']
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: { title: { display: true, text: 'Customer Segment Distribution' } }
                    }
                });
            }
        }

        if (data.model_performance && data.model_performance.sales_prediction) {
            const perf = data.model_performance.sales_prediction;
            const el = document.getElementById('mlModelPerformance');
            if (el) {
                el.innerHTML = `
                    <div><strong>Sales Prediction R²:</strong> ${perf.r2 ? perf.r2.toFixed(3) : 'N/A'}</div>
                    <div><strong>MSE:</strong> ${perf.mse ? perf.mse.toLocaleString() : 'N/A'}</div>
                `;
            }
        }

        if (data.product_recommendations && data.product_recommendations.recommendations) {
            const el = document.getElementById('mlProductRecommendations');
            if (el) {
                el.innerHTML = '<ul class="list-disc list-inside">' +
                    data.product_recommendations.recommendations.map(p => `<li>${p}</li>`).join('') +
                    '</ul>';
            }
        }
        if (data.anomalies && data.anomalies.anomalies && data.anomalies.anomalies.length > 0) {
            const el = document.getElementById('mlAnomalies');
            if (el) {
                el.innerHTML = '<ul class="list-disc list-inside text-orange-400">' +
                    data.anomalies.anomalies.map(a => `<li>Unusual sales in ${a['Order Year']}-${String(a['Order Month']).padStart(2, '0')}: $${a['Sales'].toLocaleString()}</li>`).join('') +
                    '</ul>';
            }
        }

    } catch (error) {
        console.error('Error loading ML predictions:', error);
        const el = document.getElementById('mlModelPerformance');
        if (el) el.textContent = 'Failed to load ML insights.';
    }
}

function initializeCharts() {
    Chart.defaults.font.family = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";
    Chart.defaults.color = '#333';
    Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(0, 0, 0, 0.8)';

    console.log('📊 Charts initialized');
}

function setupLoadingStates() {
    const cards = document.querySelectorAll('.card');
    cards.forEach(card => {
        card.style.position = 'relative';
    });

    console.log('⏳ Loading states configured');
}

function registerServiceWorker() {
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/frontend/sw.js')
            .then(registration => {
                console.log('✅ Service Worker registered successfully:', registration);
            })
            .catch(error => {
                console.log('❌ Service Worker registration failed:', error);
            });
    }
}

function exportToPDF(tableId, filename = 'export.pdf') {
    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();

    const table = document.getElementById(tableId);
    if (!table) return;

    doc.autoTable({ html: table });
    doc.save(filename);
}

function exportToCSV(data, filename = 'export.csv') {
    let csv = '';

    if (data.length > 0) {
        csv += Object.keys(data[0]).join(',') + '\n';

        data.forEach(row => {
            csv += Object.values(row).join(',') + '\n';
        });
    }

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
}

function exportToExcel(data, filename = 'export.xlsx') {
    const ws = XLSX.utils.json_to_sheet(data);
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, 'Data');
    XLSX.writeFile(wb, filename);
}

function exportDashboardToPDF() {
    const doc = new window.jspdf.jsPDF();
    doc.setFontSize(18);
    doc.text('E-Commerce Analytics Dashboard Report', 14, 18);
    doc.setFontSize(12);
    doc.text('Generated: ' + new Date().toLocaleString(), 14, 28);

    const stats = dashboardData.stats || {};
    doc.text(`Total Sales: ${formatCurrency(stats.total_sales || 0)}`, 14, 40);
    doc.text(`Total Orders: ${formatNumber(stats.total_orders || 0)}`, 14, 48);
    doc.text(`Total Customers: ${formatNumber(stats.total_customers || 0)}`, 14, 56);
    doc.text(`Profit Margin: ${formatPercentage(stats.profit_margin || 0)}`, 14, 64);

    const table = document.querySelector('#topProductsTable');
    if (table && window.jspdf && window.jspdf.autoTable) {
        window.jspdf.autoTable.defaultStyles.headStyles.fillColor = [20, 184, 166];
        window.jspdf.autoTable(doc, { html: table, startY: 75, theme: 'grid' });
    }

    doc.save('dashboard_report.pdf');
}

function exportDashboardToCSV() {
    const table = document.querySelector('#topProductsTable');
    if (!table || !window.XLSX) return;
    const wb = window.XLSX.utils.table_to_book(table, { sheet: 'Top Products' });
    window.XLSX.writeFile(wb, 'dashboard_report.csv');
}

function initializeDataTables() {
    if ($.fn.DataTable) {
        $('.datatable').DataTable({
            responsive: true,
            pageLength: 10,
            lengthMenu: [[5, 10, 25, 50], [5, 10, 25, 50]],
            dom: 'Bfrtip',
            buttons: [
                'copy', 'csv', 'excel', 'pdf', 'print'
            ]
        });
    }
}

function renderKPIs(data, containerId) {
    const container = document.getElementById(containerId);
    if (!container || !data) return;
    let html = '';
    if (data.total_sales !== undefined) html += `<div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-teal-400 bg-gray-800/70 shadow-lg"><div class="flex items-center justify-between"><span class="text-sm text-gray-400 font-medium">Total Sales</span><i class="fas fa-dollar-sign text-teal-400"></i></div><span class="text-3xl font-bold">${formatCurrency(data.total_sales)}</span></div>`;
    if (data.total_orders !== undefined) html += `<div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-blue-500 bg-gray-800/70 shadow-lg"><div class="flex items-center justify-between"><span class="text-sm text-gray-400 font-medium">Total Orders</span><i class="fas fa-shopping-bag text-blue-500"></i></div><span class="text-3xl font-bold">${formatNumber(data.total_orders)}</span></div>`;
    if (data.total_customers !== undefined) html += `<div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-purple-500 bg-gray-800/70 shadow-lg"><div class="flex items-center justify-between"><span class="text-sm text-gray-400 font-medium">Total Customers</span><i class="fas fa-users text-purple-500"></i></div><span class="text-3xl font-bold">${formatNumber(data.total_customers)}</span></div>`;
    if (data.profit_margin !== undefined) html += `<div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-orange-500 bg-gray-800/70 shadow-lg"><div class="flex items-center justify-between"><span class="text-sm font-medium text-gray-400">Profit Margin</span><i class="fas fa-percent text-orange-500"></i></div><span class="text-3xl font-bold">${formatPercentage(data.profit_margin)}</span></div>`;
    if (data.total_customers && !data.total_sales && !data.total_orders && !data.profit_margin) html += `<div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-teal-400 bg-gray-800/70 shadow-lg"><div class="flex items-center justify-between"><span class="text-sm text-gray-400 font-medium">Total Customers</span><i class="fas fa-users text-teal-400"></i></div><span class="text-3xl font-bold">${formatNumber(data.total_customers)}</span></div>`;
    container.innerHTML = html;
}
function renderLineChart(canvasId, data, opts) {
    const ctx = document.getElementById(canvasId);
    if (!ctx || !data) return;
    let labels = data.map(d => d[opts.x]);

    let datasets = Array.isArray(opts.y)
        ? opts.y.map((y, i) => ({
            label: opts.labels ? opts.labels[i] : y,
            data: data.map(d => d[y]),
            borderColor: ['#14b8a6', '#facc15', '#f87171', '#22d3ee'][i % 4],
            backgroundColor: 'rgba(20,184,166,0.15)',
            fill: true,
            tension: 0.4,
            pointBackgroundColor: '#fff',
            pointBorderColor: '#fff',
            pointRadius: 4
        }))
        : [{
            label: opts.label || opts.y,
            data: data.map(d => d[opts.y]),
            borderColor: '#14b8a6',
            backgroundColor: 'rgba(20,184,166,0.15)',
            fill: true,
            tension: 0.4,
            pointBackgroundColor: '#fff',
            pointBorderColor: '#fff',
            pointRadius: 4
        }];
    if (ctx._chart) ctx._chart.destroy();
    ctx._chart = new Chart(ctx, {
        type: 'line',
        data: { labels, datasets },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom', labels: { color: '#fff' } },
                title: { display: false }
            },
            scales: {
                x: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: 'rgba(255,255,255,0.15)' }
                },
                y: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: 'rgba(255,255,255,0.15)' }
                }
            },
            backgroundColor: 'transparent'
        }
    });
}
function renderBarChart(canvasId, data, opts) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) {
        console.error('Canvas element not found:', canvasId);
        return;
    }

    if (!data || data.length === 0) {
        console.warn('No data provided for chart:', canvasId);
        if (ctx.parentNode && !ctx.parentNode.querySelector('.no-data-msg')) {
            ctx.style.display = 'none';
            const msg = document.createElement('div');
            msg.className = 'no-data-msg text-center text-gray-400 py-8';
            msg.textContent = 'No data available.';
            ctx.parentNode.appendChild(msg);
        }
        return;
    } else {
        ctx.style.display = '';
        const oldMsg = ctx.parentNode && ctx.parentNode.querySelector('.no-data-msg');
        if (oldMsg) oldMsg.remove();
    }
    console.log('Rendering bar chart for', canvasId, 'with data:', data);
    let labels = data.map(d => d[opts.x]);
    let dataset = {
        label: opts.label || opts.y,
        data: data.map(d => d[opts.y]),
        backgroundColor: [
            '#14b8a6', '#22d3ee', '#facc15', '#f87171', '#a3e635', '#f472b6', '#fbbf24', '#38bdf8', '#f43f5e', '#a3e635'
        ],
        borderWidth: 1
    };
    if (ctx._chart) ctx._chart.destroy();
    ctx._chart = new Chart(ctx, {
        type: 'bar',
        data: { labels, datasets: [dataset] },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false, labels: { color: '#fff' } },
                title: { display: false }
            },
            scales: {
                x: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: 'rgba(255,255,255,0.15)' }
                },
                y: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: 'rgba(255,255,255,0.15)' }
                }
            },
            backgroundColor: 'transparent'
        }
    });
}
function renderPieChart(canvasId, data, opts) {
    const ctx = document.getElementById(canvasId);
    if (!ctx || !data) return;
    let labels = Array.isArray(data) ? data.map(d => d[opts.x]) : Object.keys(data);
    let values = Array.isArray(data) ? data.map(d => d[opts.y]) : Object.values(data);
    if (ctx._chart) ctx._chart.destroy();
    ctx._chart = new Chart(ctx, { type: 'pie', data: { labels, datasets: [{ data: values, backgroundColor: ['#14b8a6', '#f87171', '#facc15', '#22d3ee', '#a3e635', '#f472b6'] }] }, options: { responsive: true, plugins: { legend: { position: 'bottom' }, title: { display: false } } } });
}

window.dashboard = {
    loadData: loadDashboardData,
    updateStats: updateDashboardStats,
    formatCurrency: formatCurrency,
    formatNumber: formatNumber,
    formatPercentage: formatPercentage
};

window.dashboard.exportDashboardToPDF = exportDashboardToPDF;
window.dashboard.exportDashboardToCSV = exportDashboardToCSV;

console.log('🎯 Dashboard JavaScript loaded successfully');

window.addEventListener('error', function (event) {
    if (window.Sentry) Sentry.captureException(event.error || event);
});
window.addEventListener('unhandledrejection', function (event) {
    if (window.Sentry) Sentry.captureException(event.reason || event);
});

async function enhanceCustomerInsightsPage() {

    let clusterLabels = [];
    try {
        const resp = await fetch('../../data/ml_results/model_results.json');
        if (resp.ok) {
            const modelData = await resp.json();
            if (modelData.customer_segmentation && Array.isArray(modelData.customer_segmentation.cluster_labels)) {
                clusterLabels = modelData.customer_segmentation.cluster_labels;
            }
        }
    } catch (e) { console.warn('Could not load cluster labels:', e); }

    const legendEl = document.getElementById('cluster-legend');
    if (legendEl && clusterLabels.length) {
        const colors = ['#14b8a6', '#3b82f6', '#f59e42', '#a855f7', '#ef4444', '#6366f1'];
        legendEl.innerHTML = clusterLabels.map((label, i) =>
            `<span class="flex items-center gap-2"><span class="inline-block w-4 h-4 rounded-full" style="background:${colors[i % colors.length]}"></span>${label}</span>`
        ).join(' ');
    }

    let insights = null;
    try {
        insights = await fetchAPI('customers/insights');
    } catch (e) { console.warn('Could not load customer insights:', e); }

    if (insights && insights.data && insights.data.top_customers) {
        const tbody = document.getElementById('top-customers-tbody');
        if (tbody) {
            tbody.innerHTML = insights.data.top_customers.map(c => `
                <tr>
                    <td class="px-4 py-2">${c.customer_id}</td>
                    <td class="px-4 py-2">${formatCurrency(c.total_sales)}</td>
                    <td class="px-4 py-2">${formatCurrency(c.total_profit)}</td>
                    <td class="px-4 py-2">${c.recency ?? ''}</td>
                    <td class="px-4 py-2">${c.margin_class ?? ''}</td>
                </tr>
            `).join('');
        }

        const exportBtn = document.getElementById('export-top-customers');
        if (exportBtn) {
            exportBtn.onclick = function () {
                exportToCSV(insights.data.top_customers, 'top_customers.csv');
            };
        }
    }

    if (insights && insights.data && insights.data.top_customers) {
        const tbody = document.getElementById('churn-risk-tbody');
        if (tbody) {

            const sorted = [...insights.data.top_customers].sort((a, b) => (b.recency ?? 0) - (a.recency ?? 0));
            tbody.innerHTML = sorted.map(c => {
                let risk = 'Low';
                if (c.recency >= 180) risk = 'High';
                else if (c.recency >= 90) risk = 'Medium';
                return `<tr>
                    <td class="px-4 py-2">${c.customer_id}</td>
                    <td class="px-4 py-2">${c.recency ?? ''}</td>
                    <td class="px-4 py-2">${c.order_count ?? ''}</td>
                    <td class="px-4 py-2">${formatCurrency(c.total_sales)}</td>
                    <td class="px-4 py-2">${risk}</td>
                </tr>`;
            }).join('');
        }
    }

    if (insights && insights.data && insights.data.top_customers) {

        const clvCtx = document.getElementById('customerLTVChart');
        if (clvCtx) {
            const clvData = insights.data.top_customers.map(c => ({
                customer_id: c.customer_id,
                clv: c.clv ?? 0
            }));
            if (clvCtx._chart) clvCtx._chart.destroy();
            clvCtx._chart = new Chart(clvCtx, {
                type: 'bar',
                data: {
                    labels: clvData.map(d => d.customer_id),
                    datasets: [{
                        label: 'Customer Lifetime Value',
                        data: clvData.map(d => d.clv),
                        backgroundColor: '#6366f1',
                        borderRadius: 6
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { display: false },
                        title: { display: true, text: 'Top Customers by Lifetime Value', color: '#fff' }
                    },
                    scales: {
                        x: { title: { display: true, text: 'Customer ID', color: '#fff' }, ticks: { color: '#fff' } },
                        y: { title: { display: true, text: 'CLV ($)', color: '#fff' }, ticks: { color: '#fff' } }
                    }
                }
            });
        }
    }
}
