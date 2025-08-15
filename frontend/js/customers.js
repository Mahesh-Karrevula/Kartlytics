const API_BASE_URL = '/E-Commerce-Data-Analytics-Platform/backend/api/';
const API_KEY = 'testkey';

document.addEventListener('DOMContentLoaded', function () {
    fetchAndRenderCustomerInsights();
    setupEventListeners();
});

function setupEventListeners() {
    document.getElementById('export-top-customers')?.addEventListener('click', exportTopCustomersToCSV);
    document.getElementById('export-churn-risk')?.addEventListener('click', exportChurnRiskToCSV);
    document.getElementById('export-rfm-table')?.addEventListener('click', exportRFMTableToCSV);
}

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
        renderRFMChart(res.data.rfm_data);
        renderCustomerLTVChart(res.data.clv_by_segment);
        renderNewReturningCustomersChart(res.data.new_vs_returning);
        renderClusterChart(res.data.cluster_analysis);
        renderRegionalChart(res.data.regions);
        renderRFMSegmentChart(res.data.rfm_segments);
        renderClusterLegend(res.data.cluster_analysis);
        renderChurnRiskTable(res.data.churn_risk_customers);
        renderTopCustomersTable(res.data.top_customers);
        renderRFMTable(res.data.rfm_data);
        renderProfitabilityChart(res.data.rfm_data);
        renderValueDistributionChart(res.data.rfm_data);
        renderInsightsSummary(res.data);

    } catch (e) {
        console.error('Error fetching customer insights:', e);
        renderError('Failed to load customer insights: ' + e.message);
    }
    hideLoading();
}

function showLoading() {

}

function hideLoading() {

}

function renderError(msg) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'text-red-400 text-center py-8 bg-red-900/20 rounded-lg mx-4';
    errorDiv.textContent = msg;
    document.querySelector('main').prepend(errorDiv);
}

function renderKPICards(data) {
    const kpiDiv = document.getElementById('kpi-cards');
    if (!kpiDiv) return;

    kpiDiv.innerHTML = '';
    const cards = [
        {
            label: 'Total Customers',
            value: data.total_customers?.toLocaleString() || '0',
            icon: 'fa-users',
            color: 'teal-400',
            subtitle: 'Active customers'
        },
        {
            label: 'Churn Risk',
            value: data.churn_risk?.percentage + '%' || 'N/A',
            icon: 'fa-exclamation-triangle',
            color: 'red-400',
            subtitle: data.churn_risk?.count + ' customers'
        },
        {
            label: 'Profitable Customers',
            value: data.profitable_customers?.percentage + '%' || 'N/A',
            icon: 'fa-chart-line',
            color: 'green-400',
            subtitle: data.profitable_customers?.count + ' customers'
        },
        {
            label: 'New Customers',
            value: data.new_vs_returning?.new?.toLocaleString() || '0',
            icon: 'fa-user-plus',
            color: 'blue-400',
            subtitle: 'Last 30 days'
        }
    ];

    cards.forEach(card => {
        kpiDiv.innerHTML += `
            <div class="rounded-2xl p-6 flex flex-col gap-3 border-l-4 border-${card.color} bg-gray-800/70 shadow-lg">
                <div class="flex items-center justify-between">
                    <span class="text-sm text-gray-400 font-medium">${card.label}</span>
                    <i class="fas ${card.icon} text-${card.color}"></i>
                </div>
                <span class="text-3xl font-bold">${card.value}</span>
                <span class="text-xs text-gray-500">${card.subtitle}</span>
            </div>
        `;
    });
}

function renderRFMChart(rfmData) {
    const ctx = document.getElementById('rfmChart');
    if (!ctx || !rfmData?.length) return;

    if (ctx._chart) ctx._chart.destroy();

    const data = rfmData.slice(0, 100).map(c => ({
        x: c.frequency,
        y: c.monetary,
        r: Math.max(3, 15 - c.recency / 20)
    }));

    ctx._chart = new Chart(ctx, {
        type: 'scatter',
        data: {
            datasets: [{
                label: 'Customers',
                data: data,
                backgroundColor: '#14b8a6',
                pointRadius: data.map(d => d.r),
                pointHoverRadius: 8
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: 'RFM Analysis (Frequency vs Monetary, size=Recency)',
                    color: '#fff'
                }
            },
            scales: {
                x: {
                    title: { display: true, text: 'Frequency (Orders)', color: '#fff' },
                    ticks: { color: '#fff' }
                },
                y: {
                    title: { display: true, text: 'Monetary (Total Sales)', color: '#fff' },
                    ticks: { color: '#fff' }
                }
            }
        }
    });
}

function renderCustomerLTVChart(clvData) {
    const ctx = document.getElementById('customerLTVChart');
    if (!ctx || !clvData?.length) return;

    if (ctx._chart) ctx._chart.destroy();

    const labels = clvData.map(s => s.segment);
    const values = clvData.map(s => s.avg_clv);

    ctx._chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Average CLV',
                data: values,
                backgroundColor: ['#14b8a6', '#f87171', '#facc15', '#22d3ee', '#a78bfa'],
                borderColor: ['#0d9488', '#ef4444', '#eab308', '#06b6d4', '#8b5cf6'],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: 'Customer Lifetime Value by Segment',
                    color: '#fff'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: '#fff' },
                    title: { display: true, text: 'Average CLV ($)', color: '#fff' }
                },
                x: { ticks: { color: '#fff' } }
            }
        }
    });
}

function renderNewReturningCustomersChart(data) {
    const ctx = document.getElementById('newReturningChart');
    if (!ctx) return;

    if (ctx._chart) ctx._chart.destroy();

    const labels = ['New Customers', 'Returning Customers'];
    const values = [data.new || 0, data.returning || 0];

    ctx._chart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: ['#38bdf8', '#6366f1'],
                borderColor: ['#0284c7', '#4f46e5'],
                borderWidth: 2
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
                    text: 'New vs Returning Customers',
                    color: '#fff'
                }
            }
        }
    });
}

function renderClusterChart(clusterData) {
    const ctx = document.getElementById('clusterChart');
    if (!ctx || !clusterData?.length) return;

    if (ctx._chart) ctx._chart.destroy();

    const labels = clusterData.map(c => `Cluster ${c.cluster}`);
    const counts = clusterData.map(c => c.count);
    const percentages = clusterData.map(c => c.percentage);

    ctx._chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Customer Count',
                data: counts,
                backgroundColor: ['#10b981', '#f59e0b', '#3b82f6', '#8b5cf6'],
                borderColor: ['#059669', '#d97706', '#2563eb', '#7c3aed'],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: 'ML Customer Segments',
                    color: '#fff'
                },
                tooltip: {
                    callbacks: {
                        afterLabel: function (context) {
                            const index = context.dataIndex;
                            return `Percentage: ${percentages[index]}%`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: '#fff' },
                    title: { display: true, text: 'Customer Count', color: '#fff' }
                },
                x: { ticks: { color: '#fff' } }
            }
        }
    });
}

function renderRegionalChart(regionData) {
    const ctx = document.getElementById('regionalChart');
    if (!ctx || !regionData?.length) return;

    if (ctx._chart) ctx._chart.destroy();

    const labels = regionData.map(r => r.region);
    const values = regionData.map(r => r.customer_count);

    ctx._chart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: ['#14b8a6', '#f87171', '#facc15', '#22d3ee', '#a78bfa'],
                borderColor: ['#0d9488', '#ef4444', '#eab308', '#06b6d4', '#8b5cf6'],
                borderWidth: 2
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
                    text: 'Customer Distribution by Region',
                    color: '#fff'
                }
            }
        }
    });
}

function renderRFMSegmentChart(rfmSegmentData) {
    const ctx = document.getElementById('rfmSegmentChart');
    if (!ctx || !rfmSegmentData?.length) return;

    if (ctx._chart) ctx._chart.destroy();

    const labels = rfmSegmentData.map(s => s.segment);
    const values = rfmSegmentData.map(s => s.count);

    ctx._chart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: ['#10b981', '#f59e0b', '#ef4444', '#3b82f6', '#8b5cf6'],
                borderColor: ['#059669', '#d97706', '#dc2626', '#2563eb', '#7c3aed'],
                borderWidth: 2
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
                    text: 'RFM Segment Distribution',
                    color: '#fff'
                }
            }
        }
    });
}

function renderClusterLegend(clusterData) {
    const legendDiv = document.getElementById('cluster-legend');
    if (!legendDiv || !clusterData?.length) return;

    legendDiv.innerHTML = '';
    const colors = ['#10b981', '#f59e0b', '#3b82f6', '#8b5cf6'];
    const descriptions = [
        'High-Value Loyal Customers',
        'Medium-Value Regular Customers',
        'High-Frequency Low-Value Customers',
        'Low-Value At-Risk Customers'
    ];

    clusterData.forEach((cluster, index) => {
        const legendItem = document.createElement('div');
        legendItem.className = 'flex items-center gap-2 bg-gray-700 px-3 py-2 rounded-lg';
        legendItem.innerHTML = `
            <div class="w-4 h-4 rounded-full" style="background-color: ${colors[index]}"></div>
            <span class="text-sm font-medium">Cluster ${cluster.cluster}:</span>
            <span class="text-sm text-gray-300">${descriptions[index] || 'Customer Segment'}</span>
            <span class="text-xs text-gray-400">(${cluster.count} customers, ${cluster.percentage}%)</span>
        `;
        legendDiv.appendChild(legendItem);
    });
}

function renderChurnRiskTable(churnData) {
    const tbody = document.getElementById('churn-risk-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (!churnData?.length) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center py-4 text-gray-400">No churn risk customers found</td></tr>';
        return;
    }

    churnData.forEach((customer, idx) => {
        const riskLevel = getRiskLevel(customer.recency, customer.frequency);
        const riskClass = getRiskClass(riskLevel);

        const tr = document.createElement('tr');
        tr.className = (idx % 2 === 0 ? 'bg-gray-900' : 'bg-gray-800') + ' hover:bg-gray-700 transition-all';
        tr.innerHTML = `
            <td class="px-4 py-2 text-gray-100">${customer.customer_id}</td>
            <td class="px-4 py-2 text-gray-100">${customer.recency}</td>
            <td class="px-4 py-2 text-gray-100">${customer.frequency}</td>
            <td class="px-4 py-2 text-gray-100">$${customer.monetary.toLocaleString()}</td>
            <td class="px-4 py-2 text-gray-100">$${customer.total_profit.toLocaleString()}</td>
            <td class="px-4 py-2 text-gray-100">${customer.rfm_score}</td>
            <td class="px-4 py-2">
                <span class="inline-block rounded-full px-3 py-1 text-xs font-semibold ${riskClass}">${riskLevel}</span>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function renderTopCustomersTable(topCustomers) {
    const tbody = document.getElementById('top-customers-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (!topCustomers?.length) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center py-4 text-gray-400">No customer data available</td></tr>';
        return;
    }

    topCustomers.forEach((customer, idx) => {
        const tr = document.createElement('tr');
        tr.className = (idx % 2 === 0 ? 'bg-gray-900' : 'bg-gray-800') + ' hover:bg-gray-700 transition-all';
        tr.innerHTML = `
            <td class="px-4 py-2 text-gray-100">${customer.customer_id}</td>
            <td class="px-4 py-2 text-gray-100">$${customer.monetary.toLocaleString()}</td>
            <td class="px-4 py-2 text-gray-100">$${customer.total_profit.toLocaleString()}</td>
            <td class="px-4 py-2 text-gray-100">$${customer.clv.toLocaleString()}</td>
            <td class="px-4 py-2 text-gray-100">${customer.recency}</td>
            <td class="px-4 py-2 text-gray-100">${customer.rfm_score}</td>
            <td class="px-4 py-2 text-gray-100">${customer.segment}</td>
            <td class="px-4 py-2 text-gray-100">${customer.cluster || 'N/A'}</td>
        `;
        tbody.appendChild(tr);
    });
}

function renderRFMTable(rfmData) {
    const tbody = document.getElementById('rfm-tbody');
    if (!tbody) return;

    tbody.innerHTML = '';
    if (!rfmData?.length) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center py-4 text-gray-400">No RFM data available</td></tr>';
        return;
    }

    rfmData.slice(0, 20).forEach((customer, idx) => {
        const tr = document.createElement('tr');
        tr.className = (idx % 2 === 0 ? 'bg-gray-900' : 'bg-gray-800') + ' hover:bg-gray-700 transition-all';
        tr.innerHTML = `
            <td class="px-4 py-2 text-gray-100">${customer.customer_id}</td>
            <td class="px-4 py-2 text-gray-100">${customer.recency}</td>
            <td class="px-4 py-2 text-gray-100">${customer.frequency}</td>
            <td class="px-4 py-2 text-gray-100">$${customer.monetary.toLocaleString()}</td>
            <td class="px-4 py-2 text-gray-100">${customer.rfm_score}</td>
            <td class="px-4 py-2 text-gray-100">${customer.rfm_segment}</td>
            <td class="px-4 py-2 text-gray-100">$${customer.clv.toLocaleString()}</td>
            <td class="px-4 py-2 text-gray-100">${customer.region}</td>
        `;
        tbody.appendChild(tr);
    });
}

function renderProfitabilityChart(rfmData) {
    const ctx = document.getElementById('profitabilityChart');
    if (!ctx || !rfmData?.length) return;

    if (ctx._chart) ctx._chart.destroy();

    const segmentData = {};
    rfmData.forEach(customer => {
        const segment = customer.rfm_segment;
        if (!segmentData[segment]) {
            segmentData[segment] = { profits: [], count: 0 };
        }
        segmentData[segment].profits.push(customer.total_profit);
        segmentData[segment].count++;
    });

    const labels = Object.keys(segmentData);
    const values = labels.map(segment => {
        const avgProfit = segmentData[segment].profits.reduce((a, b) => a + b, 0) / segmentData[segment].count;
        return Math.round(avgProfit);
    });

    ctx._chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Average Profit',
                data: values,
                backgroundColor: ['#10b981', '#f59e0b', '#ef4444', '#3b82f6', '#8b5cf6'],
                borderColor: ['#059669', '#d97706', '#dc2626', '#2563eb', '#7c3aed'],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: 'Average Profit by RFM Segment',
                    color: '#fff'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: '#fff' },
                    title: { display: true, text: 'Average Profit ($)', color: '#fff' }
                },
                x: { ticks: { color: '#fff' } }
            }
        }
    });
}

function renderValueDistributionChart(rfmData) {
    const ctx = document.getElementById('valueDistributionChart');
    if (!ctx || !rfmData?.length) return;

    if (ctx._chart) ctx._chart.destroy();

    const segmentData = {};
    rfmData.forEach(customer => {
        const segment = customer.rfm_segment;
        if (!segmentData[segment]) {
            segmentData[segment] = { clv: [], count: 0 };
        }
        segmentData[segment].clv.push(customer.clv);
        segmentData[segment].count++;
    });

    const labels = Object.keys(segmentData);
    const values = labels.map(segment => {
        const avgCLV = segmentData[segment].clv.reduce((a, b) => a + b, 0) / segmentData[segment].count;
        return Math.round(avgCLV);
    });

    ctx._chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Average CLV',
                data: values,
                backgroundColor: ['#10b981', '#f59e0b', '#ef4444', '#3b82f6', '#8b5cf6'],
                borderColor: ['#059669', '#d97706', '#dc2626', '#2563eb', '#7c3aed'],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: 'Average CLV by RFM Segment',
                    color: '#fff'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: '#fff' },
                    title: { display: true, text: 'Average CLV ($)', color: '#fff' }
                },
                x: { ticks: { color: '#fff' } }
            }
        }
    });
}

function renderInsightsSummary(data) {
    const insightsDiv = document.getElementById('insights-summary');
    if (!insightsDiv) return;

    insightsDiv.innerHTML = '';

    const totalCustomers = data.total_customers || 0;
    const churnRiskCount = data.churn_risk?.count || 0;
    const profitableCount = data.profitable_customers?.count || 0;
    const newCustomers = data.new_vs_returning?.new || 0;

    const churnPercentage = totalCustomers > 0 ? ((churnRiskCount / totalCustomers) * 100).toFixed(1) : 0;
    const profitablePercentage = totalCustomers > 0 ? ((profitableCount / totalCustomers) * 100).toFixed(1) : 0;
    const newCustomerPercentage = totalCustomers > 0 ? ((newCustomers / totalCustomers) * 100).toFixed(1) : 0;

    const summaryItems = [
        {
            title: 'Churn Risk Alert',
            value: `${churnPercentage}%`,
            icon: 'fa-exclamation-triangle',
            color: 'red-400',
            description: `${churnRiskCount} customers need immediate attention to prevent churn`
        },
        {
            title: 'Revenue Opportunity',
            value: `${profitablePercentage}%`,
            icon: 'fa-chart-line',
            color: 'green-400',
            description: `${profitableCount} customers are profitable - focus retention efforts here`
        },
        {
            title: 'Growth Potential',
            value: `${newCustomerPercentage}%`,
            icon: 'fa-user-plus',
            color: 'blue-400',
            description: `${newCustomers} new customers acquired - nurture these relationships`
        },
        {
            title: 'Customer Health',
            value: churnPercentage < 5 ? 'Good' : churnPercentage < 10 ? 'Fair' : 'Poor',
            icon: 'fa-heartbeat',
            color: churnPercentage < 5 ? 'green-400' : churnPercentage < 10 ? 'yellow-400' : 'red-400',
            description: `Overall customer retention health based on churn risk`
        },
        {
            title: 'Action Required',
            value: churnRiskCount > 0 ? 'Yes' : 'No',
            icon: 'fa-tasks',
            color: churnRiskCount > 0 ? 'orange-400' : 'green-400',
            description: churnRiskCount > 0 ? `${churnRiskCount} customers need immediate intervention` : 'All customers are stable'
        },
        {
            title: 'Focus Area',
            value: profitableCount > churnRiskCount ? 'Retention' : 'Acquisition',
            icon: 'fa-bullseye',
            color: profitableCount > churnRiskCount ? 'purple-400' : 'cyan-400',
            description: profitableCount > churnRiskCount ? 'Focus on retaining profitable customers' : 'Focus on acquiring new customers'
        }
    ];

    summaryItems.forEach(item => {
        insightsDiv.innerHTML += `
            <div class="rounded-lg p-4 flex flex-col gap-2 border-l-4 border-${item.color} bg-gray-800/50 shadow-md">
                <div class="flex items-center justify-between">
                    <span class="text-sm text-gray-300 font-medium">${item.title}</span>
                    <i class="fas ${item.icon} text-${item.color}"></i>
                </div>
                <span class="text-2xl font-bold text-${item.color}">${item.value}</span>
                <span class="text-xs text-gray-400 leading-relaxed">${item.description}</span>
            </div>
        `;
    });
}

function getRiskLevel(recency, frequency) {
    if (recency > 200 && frequency < 3) return 'High Risk';
    if (recency > 100 && frequency < 5) return 'Medium Risk';
    if (recency > 50 && frequency < 8) return 'Low Risk';
    return 'Safe';
}

function getRiskClass(riskLevel) {
    switch (riskLevel) {
        case 'High Risk': return 'bg-red-600 text-red-100 border border-red-400';
        case 'Medium Risk': return 'bg-yellow-600 text-yellow-100 border border-yellow-400';
        case 'Low Risk': return 'bg-orange-600 text-orange-100 border border-orange-400';
        default: return 'bg-green-600 text-green-100 border border-green-400';
    }
}

function exportTopCustomersToCSV() {
    const rows = Array.from(document.querySelectorAll('#top-customers-tbody tr'));
    let csv = 'Customer ID,Total Sales,Total Profit,CLV,Recency,RFM Score,Segment,Cluster\n';
    rows.forEach(row => {
        const cols = Array.from(row.querySelectorAll('td')).map(td => td.innerText.replace(/,/g, ''));
        csv += cols.join(',') + '\n';
    });
    downloadCSV(csv, 'top_customers.csv');
}

function exportChurnRiskToCSV() {
    const rows = Array.from(document.querySelectorAll('#churn-risk-tbody tr'));
    let csv = 'Customer ID,Recency (Days),Order Count,Total Sales,Total Profit,RFM Score,Risk Level\n';
    rows.forEach(row => {
        const cols = Array.from(row.querySelectorAll('td')).map(td => td.innerText.replace(/,/g, ''));
        csv += cols.join(',') + '\n';
    });
    downloadCSV(csv, 'churn_risk_customers.csv');
}

function exportRFMTableToCSV() {
    const rows = Array.from(document.querySelectorAll('#rfm-tbody tr'));
    let csv = 'Customer ID,Recency,Frequency,Monetary,RFM Score,RFM Segment,CLV,Region\n';
    rows.forEach(row => {
        const cols = Array.from(row.querySelectorAll('td')).map(td => td.innerText.replace(/,/g, ''));
        csv += cols.join(',') + '\n';
    });
    downloadCSV(csv, 'rfm_analysis.csv');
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

// AI/ML Enhanced Customer Analytics
async function loadAICustomerAnalytics() {
    try {
        const [clvResponse, anomaliesResponse, recommendationsResponse, deepLearningResponse] = await Promise.all([
            fetchAPI('ml/ai_predictions?action=clv&limit=10'),
            fetchAPI('ml/ai_predictions?action=anomalies&limit=5'),
            fetchAPI('ml/ai_predictions?action=recommendations&customer_id=1'),
            fetchAPI('ml/ai_predictions?action=deep_learning')
        ]);

        updateAICustomerMetrics(clvResponse?.data, deepLearningResponse?.data);
        updateAIRecommendations(recommendationsResponse?.data);
        updateAIAnomalies(anomaliesResponse?.data);
    } catch (error) {
        console.error('Failed to load AI customer analytics:', error);
    }
}

function updateAICustomerMetrics(clvData, deepLearningData) {
    // Update AI CLV Score
    const clvScoreElement = document.getElementById('ai-clv-score');
    if (clvScoreElement && clvData?.model_score) {
        clvScoreElement.textContent = `${(clvData.model_score * 100).toFixed(1)}%`;
    }

    // Update Churn Risk (simulated based on CLV data)
    const churnRiskElement = document.getElementById('ai-churn-risk');
    if (churnRiskElement && clvData?.summary) {
        const totalCustomers = Object.values(clvData.summary).reduce((sum, category) => sum + category.count, 0);
        const lowValueCustomers = clvData.summary['Bronze']?.count || 0;
        const churnRisk = totalCustomers > 0 ? ((lowValueCustomers / totalCustomers) * 100).toFixed(1) : '0.0';
        churnRiskElement.textContent = `${churnRisk}%`;
    }

    // Update Recommendation Score (based on deep learning performance)
    const recommendationScoreElement = document.getElementById('ai-recommendation-score');
    if (recommendationScoreElement && deepLearningData?.metrics?.r2) {
        const score = (deepLearningData.metrics.r2 * 100).toFixed(1);
        recommendationScoreElement.textContent = `${score}%`;
    }

    // Update Segment Prediction
    const segmentPredictionElement = document.getElementById('ai-segment-prediction');
    if (segmentPredictionElement && clvData?.summary) {
        const topSegment = Object.entries(clvData.summary).sort((a, b) => b[1].count - a[1].count)[0];
        if (topSegment) {
            segmentPredictionElement.textContent = topSegment[0];
        }
    }
}

function updateAIRecommendations(recommendationsData) {
    const recommendationsList = document.getElementById('ai-recommendations-list');
    if (!recommendationsList) return;

    if (recommendationsData?.recommendations && recommendationsData.recommendations.length > 0) {
        const recommendations = recommendationsData.recommendations.slice(0, 5);
        recommendationsList.innerHTML = recommendations.map(product => `
            <div class="flex justify-between items-center p-2 bg-gray-700/50 rounded">
                <div>
                    <div class="font-medium text-sm">${product.Product_Name}</div>
                    <div class="text-xs text-gray-400">${product.Category}</div>
                </div>
                <div class="text-right">
                    <div class="text-sm font-medium">$${product.Sales}</div>
                    <div class="text-xs text-gray-400">Profit: $${product.Profit}</div>
                </div>
            </div>
        `).join('');
    } else {
        recommendationsList.innerHTML = '<div class="text-gray-400 text-sm">No AI recommendations available</div>';
    }
}

function updateAIAnomalies(anomaliesData) {
    const anomaliesList = document.getElementById('ai-anomalies-list');
    if (!anomaliesList) return;

    if (anomaliesData?.anomalies && anomaliesData.anomalies.length > 0) {
        const anomalies = anomaliesData.anomalies.slice(0, 5);
        anomaliesList.innerHTML = anomalies.map(anomaly => `
            <div class="flex justify-between items-center p-2 bg-red-900/30 rounded border border-red-500/30">
                <div>
                    <div class="font-medium text-sm text-red-300">Order ${anomaly.Order_ID}</div>
                    <div class="text-xs text-gray-400">Sales: $${anomaly.Sales}</div>
                </div>
                <div class="text-right">
                    <div class="text-sm font-medium text-red-300">${(anomaly.anomaly_score * 100).toFixed(1)}%</div>
                    <div class="text-xs text-gray-400">Risk Score</div>
                </div>
            </div>
        `).join('');
    } else {
        anomaliesList.innerHTML = '<div class="text-gray-400 text-sm">No anomalies detected</div>';
    }
}

// Initialize AI/ML features when page loads
document.addEventListener('DOMContentLoaded', function () {
    if (window.location.pathname.includes('customers.html')) {
        loadAICustomerAnalytics();
    }
});
