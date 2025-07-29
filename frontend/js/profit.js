// Fetch and render real profit data for profit.html
const API_BASE_URL = '/E-Commerce-Data-Analytics-Platform/backend/api/';
const API_KEY = 'testkey';

const KPI_API = API_BASE_URL + 'stats/summary.php';
const CATEGORY_API = API_BASE_URL + 'sales/by-category.php';
const REGION_API = API_BASE_URL + 'sales/by-region.php';

let profitTrendsChartInstance = null;
let profitMarginChartInstance = null;
let profitByCategoryChartInstance = null;
let profitByRegionChartInstance = null;

document.addEventListener('DOMContentLoaded', function () {
    renderAllProfitAnalytics();
});

async function fetchAPI(endpoint) {
    const url = `${API_BASE_URL}${endpoint}.php`;
    const response = await fetch(url, {
        headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'X-API-KEY': API_KEY
        }
    });
    if (!response.ok) throw new Error('API error: ' + response.status);
    return response.json();
}

async function renderAllProfitAnalytics() {
    showLoading();
    await Promise.all([
        fetchAndRenderKPICards(),
        fetchAndRenderProfitCharts(),
        fetchAndRenderProfitByCategory(),
        fetchAndRenderProfitByRegion(),
        fetchAndRenderMLProfitPrediction(),
        fetchAndRenderProfitBySegment(),
        fetchAndRenderCostBreakdown(),
        fetchAndRenderProfitabilityClassification()
    ]);
    hideLoading();
}

function showLoading() {
    // Optionally add a loading spinner overlay
}
function hideLoading() {
    // Remove loading spinner overlay
}

async function fetchAndRenderKPICards() {
    const kpiDiv = document.getElementById('kpi-cards');
    kpiDiv.innerHTML = '';
    try {
        const res = await fetch(KPI_API, { headers: { 'X-API-KEY': API_KEY } });
        const json = await res.json();
        if (!json.success) throw new Error(json.error || 'Failed to load KPIs');
        const d = json.data;

        // Calculate profit metrics
        const totalProfit = d.total_profit; // Total profit
        const avgProfitPerOrder = d.avg_profit_per_order ? d.avg_profit_per_order.toFixed(2) : '0.00';

        const cards = [
            { label: 'Total Profit', value: '$' + totalProfit.toLocaleString(), icon: 'fa-coins', color: 'green-400' },
            { label: 'Profit Margin', value: d.profit_margin + '%', icon: 'fa-percent', color: 'yellow-400' },
            { label: 'Avg. Profit/Order', value: '$' + avgProfitPerOrder, icon: 'fa-receipt', color: 'cyan-400' },
            { label: 'Total Orders', value: d.total_orders.toLocaleString(), icon: 'fa-shopping-cart', color: 'blue-400' }
        ];
        cards.forEach(card => {
            const noteHtml = card.note ? `<div class="text-xs text-gray-500 mt-1">${card.note}</div>` : '';
            kpiDiv.innerHTML += `<div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-${card.color} bg-gray-800/70 shadow-lg">
                <div class="flex items-center justify-between"><span class="text-sm text-gray-400 font-medium">${card.label}</span><i class="fas ${card.icon} text-${card.color}"></i></div>
                <span class="text-3xl font-bold">${card.value}</span>
                ${noteHtml}
            </div>`;
        });
    } catch (e) {
        kpiDiv.innerHTML = `<div class='text-red-400 col-span-4'>Failed to load KPIs</div>`;
    }
}

async function fetchAndRenderProfitCharts() {
    try {
        // Fetch monthly sales (includes profit)
        const monthly = await fetchAPI('sales/monthly');
        renderProfitTrendsChart(monthly.data);
        renderProfitMarginChart(monthly.data);
    } catch (e) {
        renderChartError('profitTrendsChart');
        renderChartError('profitMarginChart');
    }
}

async function fetchAndRenderProfitByCategory() {
    try {
        const res = await fetch(CATEGORY_API, { headers: { 'X-API-KEY': API_KEY } });
        const json = await res.json();
        if (!json.success) throw new Error(json.error || 'Failed to load category data');
        if (!json.data || json.data.length === 0) {
            renderNoDataMessage('profitByCategoryChart', 'No category profit data available.');
            return;
        }
        renderProfitByCategoryChart(json.data);
    } catch (e) {
        renderNoDataMessage('profitByCategoryChart', 'No category profit data available.');
    }
}

async function fetchAndRenderProfitByRegion() {
    try {
        const res = await fetch(REGION_API, { headers: { 'X-API-KEY': API_KEY } });
        const json = await res.json();
        if (!json.success) throw new Error(json.error || 'Failed to load region data');
        if (!json.data || json.data.length === 0) {
            renderNoDataMessage('profitByRegionChart', 'No region profit data available.');
            return;
        }
        renderProfitByRegionChart(json.data);
    } catch (e) {
        renderNoDataMessage('profitByRegionChart', 'No region profit data available.');
    }
}

// Set global default font color for Chart.js
if (window.Chart) {
    Chart.defaults.color = '#fff';
}

function renderProfitTrendsChart(data) {
    const ctx = document.getElementById('profitTrendsChart');
    if (!ctx || !data || !Array.isArray(data) || data.length === 0) {
        renderNoDataMessage('profitTrendsChart', 'No profit trend data available.');
        return;
    }
    if (profitTrendsChartInstance) profitTrendsChartInstance.destroy();
    const labels = data.map(item => item.month);
    const profit = data.map(item => parseFloat(item.total_profit));
    profitTrendsChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [
                { label: 'Profit', data: profit, borderColor: '#14b8a6', backgroundColor: '#14b8a6', tension: 0.4, fill: false }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false, labels: { color: '#fff' } },
                title: { display: false, color: '#fff' },
                tooltip: { bodyColor: '#fff', titleColor: '#fff', backgroundColor: '#222' }
            },
            scales: {
                x: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                },
                y: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                }
            }
        }
    });
}

function renderProfitMarginChart(data) {
    const ctx = document.getElementById('profitMarginChart');
    if (!ctx || !data || !Array.isArray(data) || data.length === 0) {
        renderNoDataMessage('profitMarginChart', 'No profit margin data available.');
        return;
    }
    if (profitMarginChartInstance) profitMarginChartInstance.destroy();
    const labels = data.map(item => item.month);
    // Calculate margin as (profit/sales)*100 for each month
    const margin = data.map(item => {
        const sales = parseFloat(item.total_sales);
        const profit = parseFloat(item.total_profit);
        return sales > 0 ? (profit / sales) * 100 : 0;
    });
    profitMarginChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: 'Margin (%)', data: margin, backgroundColor: '#22d3ee' }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false, labels: { color: '#fff' } },
                title: { display: false, color: '#fff' },
                tooltip: { bodyColor: '#fff', titleColor: '#fff', backgroundColor: '#222' }
            },
            scales: {
                x: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                },
                y: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                }
            }
        }
    });
}

function renderProfitByCategoryChart(data) {
    const ctx = document.getElementById('profitByCategoryChart');
    if (!ctx || !data || !Array.isArray(data) || data.length === 0) {
        renderNoDataMessage('profitByCategoryChart', 'No category profit data available.');
        return;
    }
    if (profitByCategoryChartInstance) profitByCategoryChartInstance.destroy();
    // Support both 'category' and 'category_name' fields
    const labels = data.map(item => item.category_name || item.category);
    const profit = data.map(item => parseFloat(item.total_profit));
    profitByCategoryChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: 'Profit', data: profit, backgroundColor: '#facc15' }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false, labels: { color: '#fff' } },
                title: { display: false, color: '#fff' },
                tooltip: { bodyColor: '#fff', titleColor: '#fff', backgroundColor: '#222' }
            },
            scales: {
                x: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                },
                y: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                }
            }
        }
    });
}

function renderProfitByRegionChart(data) {
    const ctx = document.getElementById('profitByRegionChart');
    if (!ctx || !data || !Array.isArray(data) || data.length === 0) {
        renderNoDataMessage('profitByRegionChart', 'No region profit data available.');
        return;
    }
    if (profitByRegionChartInstance) profitByRegionChartInstance.destroy();
    const labels = data.map(item => item.region_name || item.region);
    const profit = data.map(item => parseFloat(item.total_profit));
    profitByRegionChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: 'Profit', data: profit, backgroundColor: '#14b8a6' }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false, labels: { color: '#fff' } },
                title: { display: false, color: '#fff' },
                tooltip: { bodyColor: '#fff', titleColor: '#fff', backgroundColor: '#222' }
            },
            scales: {
                x: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                },
                y: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                }
            }
        }
    });
}

function renderChartError(canvasId) {
    const ctx = document.getElementById(canvasId);
    if (ctx) {
        ctx.parentNode.innerHTML = `<div class='text-red-400 text-center py-8'>Failed to load chart data</div>`;
    }
}

function renderNoDataMessage(canvasId, message) {
    const ctx = document.getElementById(canvasId);
    if (ctx) {
        ctx.parentNode.innerHTML = `<div class='text-gray-400 text-center py-8'>${message}</div>`;
    }
}

// --- Additional Profit Analysis Charts ---
async function fetchAndRenderMLProfitPrediction() {
    try {
        const res = await fetchAPI('predictions/predicted-sales');
        const ml = res.data || {};
        const profitPred = ml.future_profit && ml.future_profit.predictions ? ml.future_profit.predictions : [];
        const ctx = document.getElementById('mlProfitPredictionChart');
        const modelPerformanceEl = document.getElementById('profitModelPerformance');
        const avgHistoricalProfitEl = document.getElementById('avgHistoricalProfit');
        const predictionConfidenceEl = document.getElementById('predictionConfidence');
        // Model performance/confidence
        if (ml.future_profit && ml.future_profit.model_performance) {
            const r2 = ml.future_profit.model_performance.r2 || 0;
            const confidence = r2 > 0.7 ? 'High' : r2 > 0.5 ? 'Medium' : 'Low';
            const confidenceColor = r2 > 0.7 ? 'bg-green-500' : r2 > 0.5 ? 'bg-yellow-500' : 'bg-red-500';
            if (modelPerformanceEl) {
                modelPerformanceEl.className = `text-xs px-2 py-1 rounded-full ${confidenceColor} text-white`;
                modelPerformanceEl.textContent = `R 2 = ${(r2 * 100).toFixed(1)}%`;
            }
            if (predictionConfidenceEl) {
                predictionConfidenceEl.textContent = confidence;
                predictionConfidenceEl.className = `text-sm font-semibold ${r2 > 0.7 ? 'text-green-400' : r2 > 0.5 ? 'text-yellow-400' : 'text-red-400'}`;
            }
        }
        // Chart
        if (ctx && profitPred.length) {
            if (ctx._chart) ctx._chart.destroy();
            const avgPred = profitPred.reduce((a, b) => a + b, 0) / profitPred.length;
            const stdDev = Math.sqrt(profitPred.reduce((sq, n) => sq + Math.pow(n - avgPred, 2), 0) / profitPred.length);
            const confidenceInterval = stdDev * 0.5;
            ctx._chart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: profitPred.map((_, i) => `Month ${i + 1}`),
                    datasets: [
                        {
                            label: 'Predicted Profit',
                            data: profitPred,
                            borderColor: '#a21caf',
                            backgroundColor: 'rgba(162,28,175,0.1)',
                            fill: false,
                            tension: 0.4,
                            borderWidth: 3
                        },
                        {
                            label: 'Confidence Upper',
                            data: profitPred.map(p => p + confidenceInterval),
                            borderColor: 'rgba(162,28,175,0.3)',
                            backgroundColor: 'rgba(162,28,175,0.05)',
                            fill: '+1',
                            tension: 0.4,
                            borderWidth: 1,
                            borderDash: [5, 5]
                        },
                        {
                            label: 'Confidence Lower',
                            data: profitPred.map(p => p - confidenceInterval),
                            borderColor: 'rgba(162,28,175,0.3)',
                            backgroundColor: 'rgba(162,28,175,0.05)',
                            fill: false,
                            tension: 0.4,
                            borderWidth: 1,
                            borderDash: [5, 5]
                        }
                    ]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { labels: { color: '#fff' }, display: true },
                        title: { display: true, text: 'ML Profit Prediction with Confidence Intervals', color: '#fff' },
                        tooltip: {
                            callbacks: {
                                label: function (context) {
                                    return context.dataset.label + ': $' + context.parsed.y.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 });
                                }
                            }
                        }
                    },
                    scales: {
                        x: { ticks: { color: '#fff' }, title: { color: '#fff', text: 'Future Months' }, grid: { color: 'rgba(255,255,255,0.15)' } },
                        y: { ticks: { color: '#fff', callback: function (value) { return '$' + value.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 }); } }, title: { color: '#fff', text: 'Predicted Profit ($)' }, grid: { color: 'rgba(255,255,255,0.15)' } }
                    },
                    interaction: { intersect: false, mode: 'index' }
                }
            });
        } else {
            renderNoDataMessage('mlProfitPredictionChart', 'No ML profit prediction data available.');
        }
        // Avg historical profit
        const monthly = await fetchAPI('sales/monthly');
        if (monthly.data && Array.isArray(monthly.data)) {
            const avgProfit = monthly.data.reduce((sum, d) => sum + (parseFloat(d.total_profit) || 0), 0) / monthly.data.length;
            if (avgHistoricalProfitEl) {
                avgHistoricalProfitEl.textContent = `$${avgProfit.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;
            }
        }
    } catch (e) {
        renderNoDataMessage('mlProfitPredictionChart', 'No ML profit prediction data available.');
    }
}

async function fetchAndRenderProfitBySegment() {
    try {
        const res = await fetchAPI('customers/insights');
        const data = res.data && res.data.profit_by_segment ? res.data.profit_by_segment : [];
        renderBarChart('profitBySegmentChart', data, { x: 'segment', y: 'total_profit', label: 'Profit by Segment' });
    } catch (e) {
        renderChartError('profitBySegmentChart');
    }
}

async function fetchAndRenderCostBreakdown() {
    try {
        const monthly = await fetchAPI('sales/monthly');
        const totalSales = Array.isArray(monthly.data) ? monthly.data.reduce((sum, d) => sum + (parseFloat(d.total_sales) || 0), 0) : 0;
        const totalProfit = Array.isArray(monthly.data) ? monthly.data.reduce((sum, d) => sum + (parseFloat(d.total_profit) || 0), 0) : 0;
        const totalCost = Array.isArray(monthly.data) ? monthly.data.reduce((sum, d) => sum + (parseFloat(d.total_cost) || 0), 0) : 0;
        const costCtx = document.getElementById('costBreakdownChart');
        if (costCtx && (totalCost > 0 || totalProfit > 0)) {
            if (costCtx._chart) costCtx._chart.destroy();
            costCtx._chart = new Chart(costCtx, {
                type: 'pie',
                data: {
                    labels: ['Cost', 'Profit'],
                    datasets: [{ data: [totalCost, totalProfit], backgroundColor: ['#f59e42', '#14b8a6'], borderWidth: 1 }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { position: 'bottom', labels: { color: '#fff' } },
                        title: { display: true, text: 'Cost vs Profit Breakdown', color: '#fff' }
                    }
                }
            });
        } else {
            renderNoDataMessage('costBreakdownChart', 'No cost breakdown data available.');
        }
    } catch (e) {
        renderNoDataMessage('costBreakdownChart', 'No cost breakdown data available.');
    }
}

async function fetchAndRenderProfitabilityClassification() {
    try {
        const res = await fetchAPI('predictions/predicted-sales');
        const ml = res.data || {};
        const marginData = { High: 0, Medium: 0, Low: 0 };
        if (ml.top_categories && Array.isArray(ml.top_categories) && ml.top_categories.length > 0) {
            ml.top_categories.forEach(cat => {
                let margin = 0;
                if ((cat.total_sales || 0) > 0) margin = cat.total_profit / cat.total_sales;
                if (margin >= 0.2) marginData.High++;
                else if (margin >= 0.1) marginData.Medium++;
                else marginData.Low++;
            });
        }
        const classCtx = document.getElementById('profitabilityClassificationChart');
        if (classCtx) {
            if (classCtx._chart) classCtx._chart.destroy();
            if (marginData.High === 0 && marginData.Medium === 0 && marginData.Low === 0) {
                renderNoDataMessage('profitabilityClassificationChart', 'No margin classification data available.');
                return;
            }
            classCtx._chart = new Chart(classCtx, {
                type: 'bar',
                data: {
                    labels: ['High Margin', 'Medium Margin', 'Low Margin'],
                    datasets: [{ label: 'Number of Categories', data: [marginData.High, marginData.Medium, marginData.Low], backgroundColor: ['#22c55e', '#facc15', '#f87171'] }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { display: false, labels: { color: '#fff' } },
                        title: { display: true, text: 'Category Margin Classification', color: '#fff' }
                    },
                    scales: {
                        x: { ticks: { color: '#fff' }, title: { color: '#fff' }, grid: { color: 'rgba(255,255,255,0.15)' } },
                        y: { beginAtZero: true, ticks: { color: '#fff' }, title: { color: '#fff' }, grid: { color: 'rgba(255,255,255,0.15)' } }
                    }
                }
            });
        }
    } catch (e) {
        renderNoDataMessage('profitabilityClassificationChart', 'No margin classification data available.');
    }
}

function renderBarChart(canvasId, data, opts) {
    const ctx = document.getElementById(canvasId);
    if (!ctx || !data || !Array.isArray(data) || data.length === 0) {
        renderNoDataMessage(canvasId, 'No data available.');
        return;
    }
    if (ctx._chart) ctx._chart.destroy();
    const labels = data.map(item => item[opts.x]);
    const values = data.map(item => parseFloat(item[opts.y]));
    ctx._chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: opts.label, data: values, backgroundColor: '#f472b6' }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false, labels: { color: '#fff' } },
                title: { display: false, color: '#fff' },
                tooltip: { bodyColor: '#fff', titleColor: '#fff', backgroundColor: '#222' }
            },
            scales: {
                x: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                },
                y: {
                    ticks: { color: '#fff' },
                    title: { color: '#fff' },
                    grid: { color: '#374151' }
                }
            }
        }
    });
}

// --- Update main render function to include all charts ---
async function renderAllProfitAnalytics() {
    showLoading();
    await Promise.all([
        fetchAndRenderKPICards(),
        fetchAndRenderProfitCharts(),
        fetchAndRenderProfitByCategory(),
        fetchAndRenderProfitByRegion(),
        fetchAndRenderMLProfitPrediction(),
        fetchAndRenderProfitBySegment(),
        fetchAndRenderCostBreakdown(),
        fetchAndRenderProfitabilityClassification()
    ]);
    hideLoading();
} 