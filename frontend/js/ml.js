// Fetch and render ML Panel data for ml.html
const API_BASE_URL = '/E-Commerce-Data-Analytics-Platform/backend/api/';
const API_KEY = 'testkey';

let salesPredictionsChartInstance = null;
let customerSegmentationChartInstance = null;

document.addEventListener('DOMContentLoaded', function () {
    renderMLPanel();
    document.getElementById('retrainBtn').addEventListener('click', retrainModels);
});

async function fetchMLAPI() {
    const url = `${API_BASE_URL}predictions/predicted-sales.php`;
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

async function renderMLPanel() {
    showLoading();
    try {
        const res = await fetchMLAPI();
        console.log('ML Panel API response:', res); // Debug log
        if (!res.success || !res.data) throw new Error('No data');
        renderMLModelsTable(res.data.model_performance?.models || []);
        renderMLPerformanceMetrics(res.data.model_performance || {});
        renderSalesPredictionsChart(res.data.future_sales.predictions || []);
        renderCustomerSegmentationChart(res.data.customer_segments.segment_distribution || {});
    } catch (e) {
        renderError('Failed to load ML panel data.');
    }
    hideLoading();
}

function showLoading() {
    // Optionally add a loading spinner overlay
}
function hideLoading() {
    // Remove loading spinner overlay
}
function renderError(msg) {
    document.body.innerHTML += `<div class='text-red-400 text-center py-8'>${msg}</div>`;
}

function renderMLModelsTable(models) {
    const tbody = document.getElementById('mlModelsBody');
    tbody.innerHTML = '';
    if (!models.length) {
        tbody.innerHTML = `<tr><td colspan='4' class='text-gray-400 px-4 py-2'>No model data available.</td></tr>`;
        return;
    }
    models.forEach(model => {
        tbody.innerHTML += `<tr>
            <td class='px-4 py-2'>${model.name}</td>
            <td class='px-4 py-2'>${model.purpose}</td>
            <td class='px-4 py-2'>${model.status}</td>
            <td class='px-4 py-2'>${model.last_trained}</td>
        </tr>`;
    });
}

function renderMLPerformanceMetrics(perf) {
    const el = document.getElementById('mlPerformanceMetrics');
    if (!el) return;
    if (!perf || Object.keys(perf).length === 0) {
        el.innerHTML = '<div class="text-gray-400">No performance metrics available.</div>';
        return;
    }
    let html = '';
    if (perf.mae !== undefined) html += `<div><strong>MAE:</strong> ${perf.mae}</div>`;
    if (perf.rmse !== undefined) html += `<div><strong>RMSE:</strong> ${perf.rmse}</div>`;
    if (perf.auc !== undefined) html += `<div><strong>AUC:</strong> ${perf.auc}</div>`;
    if (perf.confusion_matrix) html += `<div><strong>Confusion Matrix:</strong><pre>${JSON.stringify(perf.confusion_matrix, null, 2)}</pre></div>`;
    if (!html) html = '<div class="text-gray-400">No detailed metrics available.</div>';
    el.innerHTML = html;
}

function retrainModels() {
    alert('Retrain functionality coming soon!');
}

function renderSalesPredictionsChart(predictions) {
    const ctx = document.getElementById('salesPredictionsChart');
    if (!ctx || !predictions.length) {
        renderNoDataMessage('salesPredictionsChart', 'No sales predictions available.');
        return;
    }
    if (salesPredictionsChartInstance) salesPredictionsChartInstance.destroy();
    const labels = predictions.map((_, i) => `Month ${i + 1}`);
    salesPredictionsChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [
                { label: 'Predicted Sales', data: predictions, borderColor: '#14b8a6', backgroundColor: 'rgba(20,184,166,0.1)', fill: true }
            ]
        },
        options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
    });
}

function renderCustomerSegmentationChart(segmentDist) {
    const ctx = document.getElementById('customerSegmentationChart');
    const labels = Object.keys(segmentDist);
    const values = Object.values(segmentDist);
    if (!ctx || !labels.length) {
        renderNoDataMessage('customerSegmentationChart', 'No customer segmentation data available.');
        return;
    }
    if (customerSegmentationChartInstance) customerSegmentationChartInstance.destroy();
    customerSegmentationChartInstance = new Chart(ctx, {
        type: 'pie',
        data: {
            labels,
            datasets: [
                { data: values, backgroundColor: ['#14b8a6', '#f87171', '#facc15', '#22d3ee', '#a78bfa'] }
            ]
        },
        options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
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