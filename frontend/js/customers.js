// Fetch and render real customer insights for customers.html
const API_BASE_URL = '/E-Commerce-Data-Analytics-Platform/backend/api/';
const API_KEY = 'testkey';

document.addEventListener('DOMContentLoaded', function () {
    fetchAndRenderCustomerInsights();
    document.getElementById('exportRFMBtn').addEventListener('click', exportRFMTableToCSV);
    document.getElementById('exportTopCustomersBtn').addEventListener('click', exportTopCustomersToCSV);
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

async function fetchAndRenderCustomerInsights() {
    showLoading();
    try {
        const res = await fetchAPI('customers/insights');
        console.log('Customer Insights API response:', res);
        if (!res.success || !res.data) throw new Error('No data');
        renderKPICards(res.data);
        renderCustomerSegmentsChart(res.data.segments);
        renderRFMTable(res.data.rfm || []);
        renderCustomerLTVChart(res.data.ltv_by_segment || []);
        renderTopCustomersTable(res.data.top_customers || []);
        renderRegionalDistributionChart(res.data.regions || []);
        // Placeholder: New vs Returning Customers (requires backend support)
        renderNewReturningCustomersChart(res.data.new_vs_returning || { new: 0, returning: 0 });
    } catch (e) {
        renderError('Failed to load customer insights.');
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

function renderKPICards(data) {
    const kpiDiv = document.getElementById('kpi-cards');
    kpiDiv.innerHTML = '';
    const cards = [
        { label: 'Total Customers', value: data.total_customers, icon: 'fa-users', color: 'teal-400' },
        { label: 'New Customers', value: data.new_vs_returning?.new ?? '-', icon: 'fa-user-plus', color: 'green-400' },
        { label: 'Returning Customers', value: data.new_vs_returning?.returning ?? '-', icon: 'fa-undo', color: 'blue-400' },
        { label: 'Churn Risk', value: data.churn_risk ?? 'N/A', icon: 'fa-exclamation-triangle', color: 'red-400' }
    ];
    cards.forEach(card => {
        kpiDiv.innerHTML += `<div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-${card.color} bg-gray-800/70 shadow-lg">
            <div class="flex items-center justify-between"><span class="text-sm text-gray-400 font-medium">${card.label}</span><i class="fas ${card.icon} text-${card.color}"></i></div>
            <span class="text-3xl font-bold">${card.value}</span>
        </div>`;
    });
}

function renderCustomerSegmentsChart(segments) {
    const ctx = document.getElementById('customerSegmentsChart');
    if (!ctx || !segments) return;
    const labels = segments.map(s => s.segment_name);
    const values = segments.map(s => s.count);
    new Chart(ctx, {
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

function renderRFMTable(rfm) {
    const tbody = document.getElementById('rfm-tbody');
    if (!tbody) return;
    tbody.innerHTML = '';
    rfm.forEach((row, idx) => {
        let badgeClass = 'bg-yellow-600 text-yellow-100 border border-yellow-400';
        if (row.segment === 'Champion') badgeClass = 'bg-green-600 text-green-100 border border-green-400';
        else if (row.segment === 'At Risk') badgeClass = 'bg-red-600 text-red-100 border border-red-400';
        const tr = document.createElement('tr');
        tr.className = (idx % 2 === 0 ? 'bg-gray-900' : 'bg-gray-800') + ' hover:shadow-md hover:bg-gray-700 transition-all';
        tr.innerHTML = `
            <td class="py-4 px-6 text-gray-100 text-lg">${row.customer_name}</td>
            <td class="py-4 px-6 text-gray-100 text-lg">${row.recency}</td>
            <td class="py-4 px-6 text-gray-100 text-lg">${row.frequency}</td>
            <td class="py-4 px-6 text-gray-100 text-lg">${parseFloat(row.monetary).toLocaleString(undefined, {style: 'currency', currency: 'USD'})}</td>
            <td class="py-4 px-6"><span class="inline-block rounded-full px-4 py-1 text-base font-semibold ${badgeClass}">${row.segment}</span></td>
        `;
        tbody.appendChild(tr);
    });
}

function renderCustomerLTVChart(ltvData) {
    const ctx = document.getElementById('customerLTVChart');
    if (!ctx || !ltvData.length) return;
    const labels = ltvData.map(s => s.segment_name);
    const values = ltvData.map(s => parseFloat(s.avg_ltv));
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: 'Avg LTV', data: values, backgroundColor: ['#14b8a6', '#f87171', '#facc15', '#22d3ee', '#a78bfa'] }
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, ticks: { color: '#fff' } }, x: { ticks: { color: '#fff' } } }
        }
    });
}

function renderTopCustomersTable(topCustomers) {
    const tbody = document.getElementById('topCustomersBody');
    tbody.innerHTML = '';
    topCustomers.forEach((c, i) => {
        tbody.innerHTML += `<tr>
            <td class='px-4 py-2'>${i + 1}</td>
            <td class='px-4 py-2'>${c.customer_name}</td>
            <td class='px-4 py-2'>${parseFloat(c.total_sales).toLocaleString(undefined, {style: 'currency', currency: 'USD'})}</td>
        </tr>`;
    });
}

function renderRegionalDistributionChart(regions) {
    const ctx = document.getElementById('regionalDistributionChart');
    if (!ctx || !regions.length) return;
    const labels = regions.map(r => r.region_name);
    const values = regions.map(r => r.customer_count);
    new Chart(ctx, {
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

function renderNewReturningCustomersChart(data) {
    const ctx = document.getElementById('newReturningCustomersChart');
    if (!ctx) return;
    const labels = ['New', 'Returning'];
    const values = [data.new || 0, data.returning || 0];
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: 'Customers', data: values, backgroundColor: ['#14b8a6', '#facc15'] }
            ]
        },
        options: { responsive: true, plugins: { legend: { display: false } } }
    });
}

function exportRFMTableToCSV() {
    const rows = Array.from(document.querySelectorAll('#rfm-tbody tr'));
    let csv = 'Customer,Recency,Frequency,Monetary,Segment\n';
    rows.forEach(row => {
        const cols = Array.from(row.querySelectorAll('td')).map(td => td.innerText.replace(/,/g, ''));
        csv += cols.join(',') + '\n';
    });
    downloadCSV(csv, 'rfm_segmentation.csv');
}

function exportTopCustomersToCSV() {
    const rows = Array.from(document.querySelectorAll('#topCustomersBody tr'));
    let csv = 'Rank,Customer,Total Sales\n';
    rows.forEach((row, i) => {
        const cols = Array.from(row.querySelectorAll('td')).map(td => td.innerText.replace(/,/g, ''));
        csv += [i + 1, ...cols.slice(1)].join(',') + '\n';
    });
    downloadCSV(csv, 'top_customers.csv');
}

function downloadCSV(csv, filename) {
    const blob = new Blob([csv], { type: 'text/csv' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
} 