// Fetch and render real alert data for alerts.html
const API_BASE_URL = '/E-Commerce-Data-Analytics-Platform/backend/api/';
const API_KEY = 'testkey';

document.addEventListener('DOMContentLoaded', function () {
    fetchAndRenderAlerts();
    document.querySelectorAll('#notificationSettings input[type="checkbox"]').forEach(cb => {
        cb.addEventListener('change', fetchAndRenderAlerts);
    });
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

async function fetchAndRenderAlerts() {
    showLoading();
    try {
        const res = await fetchAPI('alerts/list');
        console.log('Alerts API response:', res);
        if (!res.success || !res.data) throw new Error('No data');
        const filters = getActiveAlertFilters();
        renderAlertFeed(res.data.alerts || [], filters);
    } catch (e) {
        renderError('Failed to load alerts.');
    }
    hideLoading();
}

function getActiveAlertFilters() {
    const filters = [];
    document.querySelectorAll('#notificationSettings input[type="checkbox"]:checked').forEach(cb => {
        filters.push(cb.id.replace('alert', ''));
    });
    return filters;
}

function showLoading() {
    // Optionally add a loading spinner overlay
}
function hideLoading() {
    // Remove loading spinner overlay
}
function renderError(msg) {
    document.getElementById('alertFeed').innerHTML = `<div class='text-red-400 text-center py-8'>${msg}</div>`;
}

function renderAlertFeed(alerts, filters) {
    const feed = document.getElementById('alertFeed');
    feed.innerHTML = '';
    if (!alerts.length) {
        feed.innerHTML = `<div class='text-gray-400 text-center py-8'>No alerts at this time.</div>`;
        return;
    }
    alerts.filter(alert => {
        // Filter by type based on notification settings
        if (!filters.length) return true;
        return filters.some(f => alert.type && alert.type.toLowerCase().includes(f.toLowerCase()));
    }).forEach(alert => {
        const severityClass = alert.severity === 'High' ? 'bg-red-700 text-red-200' : alert.severity === 'Medium' ? 'bg-yellow-700 text-yellow-200' : 'bg-blue-700 text-blue-200';
        feed.innerHTML += `
            <div class="rounded-xl p-4 mb-2 flex flex-col md:flex-row md:items-center md:justify-between ${severityClass}">
                <div>
                    <div class="font-semibold">${alert.message}</div>
                    <div class="text-xs text-gray-300">${alert.reason || ''}</div>
                    <div class="text-xs text-gray-400 mt-1">${alert.timestamp}</div>
                </div>
                <div class="flex items-center gap-2 mt-2 md:mt-0">
                    <span class="inline-block px-2 py-1 rounded text-xs font-bold ${alert.severity === 'High' ? 'bg-red-500' : alert.severity === 'Medium' ? 'bg-yellow-500' : 'bg-blue-500'} text-gray-900">${alert.severity}</span>
                    <button class="ml-2 px-3 py-1 rounded bg-gray-900 text-gray-100 hover:bg-gray-700 transition-all" onclick="acknowledgeAlert('${alert.id}')">Acknowledge</button>
                    <button class="ml-2 px-3 py-1 rounded bg-gray-900 text-gray-100 hover:bg-gray-700 transition-all" onclick="dismissAlert('${alert.id}')">Dismiss</button>
                </div>
            </div>
        `;
    });
}

window.acknowledgeAlert = function(id) {
    alert('Acknowledge alert ' + id + ' (backend integration needed)');
};
window.dismissAlert = function(id) {
    alert('Dismiss alert ' + id + ' (backend integration needed)');
}; 