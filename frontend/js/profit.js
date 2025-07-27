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
        fetchAndRenderProfitByRegion()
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
        const cards = [
            { label: 'Gross Profit', value: d.total_profit, icon: 'fa-coins', color: 'orange-400' },
            { label: 'Net Profit', value: d.total_profit, icon: 'fa-money-bill-wave', color: 'green-400' },
            { label: 'Profit Margin', value: d.profit_margin + '%', icon: 'fa-percent', color: 'yellow-400' },
            { label: 'Avg. Profit/Order', value: d.avg_profit_per_order, icon: 'fa-receipt', color: 'cyan-400' }
        ];
        cards.forEach(card => {
            kpiDiv.innerHTML += `<div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-${card.color} bg-gray-800/70 shadow-lg">
                <div class="flex items-center justify-between"><span class="text-sm text-gray-400 font-medium">${card.label}</span><i class="fas ${card.icon} text-${card.color}"></i></div>
                <span class="text-3xl font-bold">${card.value}</span>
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
        console.log('Profit by Category API response:', json); // Debug log
        if (!json.success) throw new Error(json.error || 'Failed to load category data');
        if (!json.data || json.data.length === 0) {
            renderNoDataMessage('profitByCategoryChart', 'No category profit data available.');
            return;
        }
        renderProfitByCategoryChart(json.data);
    } catch (e) {
        renderChartError('profitByCategoryChart');
    }
}

async function fetchAndRenderProfitByRegion() {
    try {
        const res = await fetch(REGION_API, { headers: { 'X-API-KEY': API_KEY } });
        const json = await res.json();
        console.log('Profit by Region API response:', json); // Debug log
        if (!json.success) throw new Error(json.error || 'Failed to load region data');
        if (!json.data || json.data.length === 0) {
            renderNoDataMessage('profitByRegionChart', 'No region profit data available.');
            return;
        }
        renderProfitByRegionChart(json.data);
    } catch (e) {
        renderChartError('profitByRegionChart');
    }
}

// Set global default font color for Chart.js
if (window.Chart) {
    Chart.defaults.color = '#fff';
}

function renderProfitTrendsChart(data) {
    const ctx = document.getElementById('profitTrendsChart');
    if (!ctx || !data) return;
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
    if (!ctx || !data) return;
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
    if (!ctx || !data) return;
    if (profitByCategoryChartInstance) profitByCategoryChartInstance.destroy();
    const labels = data.map(item => item.category_name);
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
    if (!ctx || !data) return;
    if (profitByRegionChartInstance) profitByRegionChartInstance.destroy();
    const labels = data.map(item => item.region_name);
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