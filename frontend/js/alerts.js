// Enhanced Alerts Management System
const API_BASE_URL = '/E-Commerce-Data-Analytics-Platform/backend/api/';
const API_KEY = 'testkey';

// Global state
let currentAlerts = [];
let currentFilters = {};

document.addEventListener('DOMContentLoaded', function () {
    initializeAlerts();
    setupEventListeners();
});

async function fetchAPI(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}.php`;
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'X-API-KEY': API_KEY
        }
    };

    const finalOptions = { ...defaultOptions, ...options };

    try {
        const response = await fetch(url, finalOptions);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

async function initializeAlerts() {
    try {
        await loadAlerts();
        setupAutoRefresh();
    } catch (error) {
        console.error('Failed to initialize alerts:', error);
        showNotification('Failed to initialize alerts system', 'error');
    }
}

function normalizeAlert(alert) {
    // Support both ML anomaly format and legacy format
    return {
        id: alert.id || Math.random().toString(36).substr(2, 9), // Generate unique ID if not present
        type: alert.type || alert.Type || 'Anomaly',
        category: alert.category || alert.Category || 'General',
        severity: alert.severity || alert.Severity || 'Medium',
        message: alert.message || alert.Message || alert.description || alert.Description || 'Anomaly detected',
        description: alert.description || alert.Description || '',
        status: alert.status || 'Active',
        created_at: alert.created_at || alert.Date || alert.timestamp || new Date().toISOString(),
        updated_at: alert.updated_at || alert.Date || alert.timestamp || new Date().toISOString(),
    };
}

// Load alerts directly from anomalies.json file
async function loadAlerts() {
    showLoading();
    try {
        // Fetch data directly from the anomalies.json file
        const response = await fetch('/E-Commerce-Data-Analytics-Platform/data/ml_results/anomalies.json');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        // Normalize all alerts from the JSON structure
        currentAlerts = (data.anomalies || []).map(normalizeAlert);

        // Apply filters if any
        let alertsToDisplay = currentAlerts;
        if (Object.keys(currentFilters).length > 0) {
            alertsToDisplay = applyFiltersToAlerts(currentAlerts, currentFilters);
        }

        renderAnomalyList(alertsToDisplay);
    } catch (error) {
        console.error('Error loading alerts:', error);
        const list = document.getElementById('anomaly-list');
        list.innerHTML = '<div class="text-red-400">Failed to load anomalies from anomalies.json file.</div>';
    } finally {
        hideLoading();
    }
}

// Apply filters to the loaded alerts
function applyFiltersToAlerts(alerts, filters) {
    return alerts.filter(alert => {
        // Severity filter
        if (filters.severity && alert.severity !== filters.severity) {
            return false;
        }

        // Category filter
        if (filters.category && alert.category !== filters.category) {
            return false;
        }

        // Status filter
        if (filters.status && alert.status !== filters.status) {
            return false;
        }

        return true;
    });
}

function renderAnomalyList(alerts) {
    const list = document.getElementById('anomaly-list');
    list.innerHTML = '';
    if (!alerts.length) {
        list.innerHTML = '<div class="text-gray-400">No anomalies detected by the ML model.</div>';
        return;
    }
    alerts.forEach(anomaly => {
        const item = document.createElement('div');
        item.className = `alert-card ${getSeverityClass(anomaly.severity)} glass-card rounded-xl p-6 flex flex-col md:flex-row md:items-center md:justify-between gap-4 slide-in`;
        item.innerHTML = `
            <div class="flex-1">
                <div class="flex items-center gap-3 mb-2">
                    <div class="p-2 rounded-lg ${getSeverityIconClass(anomaly.severity)}">
                        <i class="fas ${getSeverityIcon(anomaly.severity)} ${getSeverityTextClass(anomaly.severity)}"></i>
                    </div>
                    <div>
                        <div class="text-lg font-semibold text-white">${anomaly.type}</div>
                        <div class="text-sm text-gray-400">${anomaly.category}</div>
                    </div>
                </div>
                <div class="text-gray-300 text-sm mb-2">${anomaly.description || anomaly.message}</div>
                <div class="flex items-center gap-4 text-xs text-gray-400">
                    <span>Date: ${anomaly.created_at.split('T')[0] || anomaly.created_at}</span>
                    <span class="px-2 py-1 rounded ${getSeverityBadgeClass(anomaly.severity)}">${anomaly.severity}</span>
                    <span class="px-2 py-1 rounded ${getStatusClass(anomaly.status)}">${anomaly.status}</span>
                </div>
            </div>
            <div class="flex flex-col gap-2">
                ${anomaly.status === 'Active' ? `
                    <button onclick="performAlertAction('${anomaly.id}', 'acknowledge')" class="text-xs bg-teal-600 hover:bg-teal-700 text-white px-3 py-1 rounded transition-all">Acknowledge</button>
                    <button onclick="performAlertAction('${anomaly.id}', 'dismiss')" class="text-xs bg-gray-600 hover:bg-gray-700 text-white px-3 py-1 rounded transition-all">Dismiss</button>
                ` : ''}
                ${anomaly.status === 'Acknowledged' ? `
                    <button onclick="performAlertAction('${anomaly.id}', 'resolve')" class="text-xs bg-green-600 hover:bg-green-700 text-white px-3 py-1 rounded transition-all">Resolve</button>
                ` : ''}
            </div>
        `;
        list.appendChild(item);
    });
}

function updateAlertStatistics(stats) {
    if (!stats) return;

    const elements = {
        'totalAlerts': stats.total || 0,
        'highAlerts': stats.high_count || 0,
        'mediumAlerts': stats.medium_count || 0,
        'resolvedAlerts': stats.resolved_count || 0
    };

    Object.entries(elements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
}

function renderAlertCards(alerts) {
    const cards = document.getElementById('anomaly-cards');
    if (!cards) return;

    cards.innerHTML = '';

    if (!alerts.length) {
        cards.innerHTML = `
            <div class="col-span-full text-center py-12">
                <div class="text-gray-400 mb-4">
                    <i class="fas fa-check-circle text-4xl"></i>
                </div>
                <h3 class="text-lg font-medium text-white mb-2">No Alerts</h3>
                <p class="text-gray-400">All systems are running smoothly!</p>
            </div>
        `;
        return;
    }

    alerts.slice(0, 6).forEach(alert => {
        const card = createAlertCard(alert);
        cards.appendChild(card);
    });
}

function createAlertCard(alert) {
    const severityClass = getSeverityClass(alert.severity);
    const statusClass = getStatusClass(alert.status);

    const card = document.createElement('div');
    card.className = `alert-card ${severityClass} glass-card rounded-xl p-6 slide-in`;
    card.innerHTML = `
        <div class="flex items-start justify-between mb-4">
            <div class="flex items-center gap-3">
                <div class="p-2 rounded-lg ${getSeverityIconClass(alert.severity)}">
                    <i class="fas ${getSeverityIcon(alert.severity)} ${getSeverityTextClass(alert.severity)}"></i>
                </div>
                <div>
                    <h4 class="font-semibold text-white">${alert.type}</h4>
                    <p class="text-sm text-gray-400">${alert.category}</p>
                </div>
            </div>
            <div class="flex flex-col items-end gap-2">
                <span class="px-2 py-1 rounded text-xs font-bold ${getSeverityBadgeClass(alert.severity)}">${alert.severity}</span>
                <span class="px-2 py-1 rounded text-xs ${statusClass}">${alert.status}</span>
            </div>
        </div>
        <p class="text-gray-300 text-sm mb-4">${alert.description || alert.message}</p>
        <div class="flex items-center justify-between">
            <span class="text-xs text-gray-400">${formatDate(alert.created_at)}</span>
            <div class="flex items-center gap-2">
                ${alert.status === 'Active' ? `
                    <button onclick="performAlertAction('${alert.id}', 'acknowledge')" class="text-xs bg-teal-600 hover:bg-teal-700 text-white px-3 py-1 rounded transition-all">Acknowledge</button>
                    <button onclick="performAlertAction('${alert.id}', 'dismiss')" class="text-xs bg-gray-600 hover:bg-gray-700 text-white px-3 py-1 rounded transition-all">Dismiss</button>
                ` : ''}
                ${alert.status === 'Acknowledged' ? `
                    <button onclick="performAlertAction('${alert.id}', 'resolve')" class="text-xs bg-green-600 hover:bg-green-700 text-white px-3 py-1 rounded transition-all">Resolve</button>
                ` : ''}
            </div>
        </div>
    `;

    return card;
}

function renderAlertTimeline(alerts) {
    const timeline = document.getElementById('alertTimeline');
    if (!timeline) return;

    timeline.innerHTML = '';

    if (!alerts.length) {
        timeline.innerHTML = `
            <div class="text-center py-8">
                <p class="text-gray-400">No alerts in timeline</p>
            </div>
        `;
        return;
    }

    alerts.slice(0, 10).forEach(alert => {
        const timelineItem = document.createElement('div');
        timelineItem.className = 'flex items-start gap-4';
        timelineItem.innerHTML = `
            <div class="flex-shrink-0 w-3 h-3 rounded-full ${getSeverityColor(alert.severity)} mt-2"></div>
            <div class="flex-1 min-w-0">
                <div class="flex items-center justify-between">
                    <h4 class="text-sm font-medium text-white">${alert.type}</h4>
                    <span class="text-xs text-gray-400">${formatDate(alert.created_at)}</span>
                </div>
                <p class="text-sm text-gray-300 mt-1">${alert.description || alert.message}</p>
                <div class="flex items-center gap-2 mt-2">
                    <span class="px-2 py-1 rounded text-xs ${getSeverityBadgeClass(alert.severity)}">${alert.severity}</span>
                    <span class="px-2 py-1 rounded text-xs bg-gray-700 text-gray-300">${alert.category}</span>
                    <span class="px-2 py-1 rounded text-xs ${getStatusClass(alert.status)}">${alert.status}</span>
                </div>
            </div>
        `;
        timeline.appendChild(timelineItem);
    });
}

function renderAlertTable(alerts) {
    const tbody = document.getElementById('anomaly-table-body');
    if (!tbody) return;

    tbody.innerHTML = '';

    if (!alerts.length) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center py-8 text-gray-400">
                    No alerts to display
                </td>
            </tr>
        `;
        return;
    }

    alerts.forEach(alert => {
        const row = document.createElement('tr');
        row.className = 'border-b border-gray-700 hover:bg-gray-800/50 transition-all';
        row.innerHTML = `
            <td class="py-3 px-4">
                <span class="px-2 py-1 rounded text-xs font-bold ${getSeverityBadgeClass(alert.severity)}">${alert.severity}</span>
            </td>
            <td class="py-3 px-4 text-white">${alert.type}</td>
            <td class="py-3 px-4 text-gray-300">${alert.category}</td>
            <td class="py-3 px-4 text-gray-300">${formatDate(alert.created_at)}</td>
            <td class="py-3 px-4 text-gray-300">${alert.description || alert.message}</td>
            <td class="py-3 px-4">
                <span class="px-2 py-1 rounded text-xs ${getStatusClass(alert.status)}">${alert.status}</span>
            </td>
            <td class="py-3 px-4">
                <div class="flex items-center gap-2">
                    ${alert.status === 'Active' ? `
                        <button onclick="performAlertAction('${alert.id}', 'acknowledge')" class="text-xs bg-teal-600 hover:bg-teal-700 text-white px-3 py-1 rounded transition-all">Acknowledge</button>
                        <button onclick="performAlertAction('${alert.id}', 'dismiss')" class="text-xs bg-gray-600 hover:bg-gray-700 text-white px-3 py-1 rounded transition-all">Dismiss</button>
                    ` : ''}
                    ${alert.status === 'Acknowledged' ? `
                        <button onclick="performAlertAction('${alert.id}', 'resolve')" class="text-xs bg-green-600 hover:bg-green-700 text-white px-3 py-1 rounded transition-all">Resolve</button>
                    ` : ''}
                </div>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function updateCategoryFilters(categories) {
    const categoryFilter = document.getElementById('categoryFilter');
    if (!categoryFilter) return;

    // Keep the "All Categories" option
    const allOption = categoryFilter.querySelector('option[value=""]');
    categoryFilter.innerHTML = '';
    if (allOption) categoryFilter.appendChild(allOption);

    if (categories && categories.length > 0) {
        categories.forEach(category => {
            const option = document.createElement('option');
            option.value = category.category;
            option.textContent = `${category.category} (${category.count})`;
            categoryFilter.appendChild(option);
        });
    }
}

function setupEventListeners() {
    // Filter event listeners
    const severityFilter = document.getElementById('severityFilter');
    const categoryFilter = document.getElementById('categoryFilter');
    const showResolved = document.getElementById('showResolved');
    const clearFilters = document.getElementById('clearFilters');
    const refreshAlerts = document.getElementById('refreshAlerts');

    if (severityFilter) {
        severityFilter.addEventListener('change', applyFilters);
    }
    if (categoryFilter) {
        categoryFilter.addEventListener('change', applyFilters);
    }
    if (showResolved) {
        showResolved.addEventListener('change', applyFilters);
    }
    if (clearFilters) {
        clearFilters.addEventListener('click', clearAllFilters);
    }
    if (refreshAlerts) {
        refreshAlerts.addEventListener('click', loadAlerts);
    }
}

function applyFilters() {
    const severityFilter = document.getElementById('severityFilter');
    const categoryFilter = document.getElementById('categoryFilter');
    const showResolved = document.getElementById('showResolved');

    currentFilters = {
        severity: severityFilter?.value || null,
        category: categoryFilter?.value || null,
        status: showResolved?.checked ? null : 'Active'
    };

    // Re-apply filters to current alerts instead of reloading
    const filteredAlerts = applyFiltersToAlerts(currentAlerts, currentFilters);
    renderAnomalyList(filteredAlerts);
}

function clearAllFilters() {
    const severityFilter = document.getElementById('severityFilter');
    const categoryFilter = document.getElementById('categoryFilter');
    const showResolved = document.getElementById('showResolved');

    if (severityFilter) severityFilter.value = '';
    if (categoryFilter) categoryFilter.value = '';
    if (showResolved) showResolved.checked = false;

    currentFilters = {};
    // Show all alerts without filters
    renderAnomalyList(currentAlerts);
}

async function performAlertAction(alertId, action) {
    try {
        // Find the alert in currentAlerts
        const alertIndex = currentAlerts.findIndex(alert => alert.id === alertId);
        if (alertIndex === -1) {
            throw new Error('Alert not found');
        }

        // Update the alert status based on the action
        const alert = currentAlerts[alertIndex];
        switch (action) {
            case 'acknowledge':
                alert.status = 'Acknowledged';
                break;
            case 'dismiss':
                alert.status = 'Dismissed';
                break;
            case 'resolve':
                alert.status = 'Resolved';
                break;
            default:
                throw new Error('Invalid action');
        }

        // Update the timestamp
        alert.updated_at = new Date().toISOString();

        showNotification(`Alert ${action}d successfully`, 'success');

        // Re-render the alerts list with current filters
        let alertsToDisplay = currentAlerts;
        if (Object.keys(currentFilters).length > 0) {
            alertsToDisplay = applyFiltersToAlerts(currentAlerts, currentFilters);
        }
        renderAnomalyList(alertsToDisplay);

    } catch (error) {
        console.error('Error performing alert action:', error);
        showNotification(`Failed to ${action} alert: ${error.message}`, 'error');
    }
}

function setupAutoRefresh() {
    // Auto-refresh every 30 seconds by reloading from the JSON file
    setInterval(async () => {
        try {
            await loadAlerts();
        } catch (error) {
            console.error('Auto-refresh failed:', error);
        }
    }, 30000);
}

// Utility functions
function getSeverityClass(severity) {
    switch (severity) {
        case 'High': return 'alert-high bg-red-900/30';
        case 'Medium': return 'alert-medium bg-yellow-900/30';
        case 'Low': return 'alert-low bg-blue-900/30';
        default: return 'alert-info bg-green-900/30';
    }
}

function getSeverityIcon(severity) {
    switch (severity) {
        case 'High': return 'fa-fire';
        case 'Medium': return 'fa-exclamation-circle';
        case 'Low': return 'fa-info-circle';
        default: return 'fa-check-circle';
    }
}

function getSeverityIconClass(severity) {
    switch (severity) {
        case 'High': return 'bg-red-500/20';
        case 'Medium': return 'bg-yellow-500/20';
        case 'Low': return 'bg-blue-500/20';
        default: return 'bg-green-500/20';
    }
}

function getSeverityTextClass(severity) {
    switch (severity) {
        case 'High': return 'text-red-400';
        case 'Medium': return 'text-yellow-400';
        case 'Low': return 'text-blue-400';
        default: return 'text-green-400';
    }
}

function getSeverityBadgeClass(severity) {
    switch (severity) {
        case 'High': return 'bg-red-500 text-white';
        case 'Medium': return 'bg-yellow-500 text-gray-900';
        case 'Low': return 'bg-blue-500 text-white';
        default: return 'bg-green-500 text-white';
    }
}

function getSeverityColor(severity) {
    switch (severity) {
        case 'High': return 'bg-red-400';
        case 'Medium': return 'bg-yellow-400';
        case 'Low': return 'bg-blue-400';
        default: return 'bg-green-400';
    }
}

function getStatusClass(status) {
    switch (status) {
        case 'Resolved': return 'bg-green-500/20 text-green-400';
        case 'Acknowledged': return 'bg-blue-500/20 text-blue-400';
        case 'Dismissed': return 'bg-gray-500/20 text-gray-400';
        default: return 'bg-yellow-500/20 text-yellow-400';
    }
}

function formatDate(dateString) {
    if (!dateString) return 'N/A';

    const date = new Date(dateString);
    const now = new Date();
    const diffInHours = (now - date) / (1000 * 60 * 60);

    if (diffInHours < 1) {
        return 'Just now';
    } else if (diffInHours < 24) {
        return `${Math.floor(diffInHours)}h ago`;
    } else if (diffInHours < 168) { // 7 days
        return `${Math.floor(diffInHours / 24)}d ago`;
    } else {
        return date.toLocaleDateString();
    }
}

function showLoading() {
    // Add loading state to the page
    const loadingOverlay = document.createElement('div');
    loadingOverlay.id = 'loading-overlay';
    loadingOverlay.className = 'fixed inset-0 bg-black/50 flex items-center justify-center z-50';
    loadingOverlay.innerHTML = `
        <div class="bg-gray-800 rounded-lg p-6 flex items-center gap-3">
            <div class="animate-spin rounded-full h-6 w-6 border-b-2 border-teal-400"></div>
            <span class="text-white">Loading alerts...</span>
        </div>
    `;
    document.body.appendChild(loadingOverlay);
}

function hideLoading() {
    const loadingOverlay = document.getElementById('loading-overlay');
    if (loadingOverlay) {
        loadingOverlay.remove();
    }
}

function renderError(message) {
    const cards = document.getElementById('anomaly-cards');
    if (cards) {
        cards.innerHTML = `
            <div class="col-span-full text-center py-12">
                <div class="text-red-400 mb-4">
                    <i class="fas fa-exclamation-triangle text-4xl"></i>
                </div>
                <h3 class="text-lg font-medium text-white mb-2">Error Loading Alerts</h3>
                <p class="text-gray-400">${message}</p>
                <button onclick="loadAlerts()" class="mt-4 bg-teal-600 hover:bg-teal-700 text-white px-4 py-2 rounded-lg transition-all">
                    Try Again
                </button>
            </div>
        `;
    }
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg transition-all slide-in ${type === 'error' ? 'bg-red-600' :
        type === 'success' ? 'bg-green-600' :
            type === 'warning' ? 'bg-yellow-600' : 'bg-blue-600'
        } text-white`;
    notification.innerHTML = `
        <div class="flex items-center gap-3">
            <i class="fas ${type === 'error' ? 'fa-exclamation-circle' : type === 'success' ? 'fa-check-circle' : type === 'warning' ? 'fa-exclamation-triangle' : 'fa-info-circle'}"></i>
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" class="ml-2 hover:opacity-75">×</button>
        </div>
    `;
    document.body.appendChild(notification);

    setTimeout(() => {
        if (notification.parentElement) {
            notification.remove();
        }
    }, 3000);
}

// Global functions for backward compatibility
window.acknowledgeAlert = function (id) {
    performAlertAction(id, 'acknowledge');
};

window.dismissAlert = function (id) {
    performAlertAction(id, 'dismiss');
};

window.resolveAlert = function (id) {
    performAlertAction(id, 'resolve');
}; 