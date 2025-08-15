// AI/ML Enhanced Sales Analytics
async function loadAISalesAnalytics() {
    console.log('Starting to load AI sales analytics...');

    // Check if fetchAPI is available
    if (typeof fetchAPI !== 'function') {
        console.error('fetchAPI function is not available!');
        return;
    }

    try {
        console.log('Making API calls to AI endpoints...');
        const [deepLearningResponse, anomaliesResponse, clvResponse, marketBasketResponse] = await Promise.all([
            fetchAPI('ml/ai_predictions?action=deep_learning'),
            fetchAPI('ml/ai_predictions?action=anomalies&limit=10'),
            fetchAPI('ml/ai_predictions?action=clv&limit=5'),
            fetchAPI('ml/ai_predictions?action=market_basket&limit=5')
        ]);

        console.log('AI API responses:', {
            deepLearning: deepLearningResponse,
            anomalies: anomaliesResponse,
            clv: clvResponse,
            marketBasket: marketBasketResponse
        });

        updateAISalesMetrics(deepLearningResponse?.data, anomaliesResponse?.data);
        updateAISalesInsights(clvResponse?.data, marketBasketResponse?.data);
        console.log('AI sales analytics loaded successfully!');
    } catch (error) {
        console.error('Failed to load AI sales analytics:', error);
        console.log('Error details:', error.message);

        // Try to load data directly from the ML results file as fallback
        try {
            console.log('Attempting to load ML data directly...');
            const response = await fetch('../../data/ml_results/ai_insights_report.json');
            if (response.ok) {
                const mlData = await response.json();
                console.log('Loaded ML data directly:', mlData);

                // Update metrics with real data
                updateAISalesMetricsFromData(mlData);
                updateAISalesInsightsFromData(mlData);
                return;
            }
        } catch (fallbackError) {
            console.error('Fallback data loading also failed:', fallbackError);
        }

        // Show error message when API fails
        const insightsElement = document.getElementById('ai-sales-insights');
        if (insightsElement) {
            insightsElement.innerHTML = `
                <div class="bg-red-900/20 border border-red-500/30 rounded-lg p-3">
                    <div class="text-red-400 text-sm">
                        <i class="fas fa-exclamation-triangle mr-2"></i>
                        Failed to load AI/ML insights. Please check API connection.
                    </div>
                </div>
            `;
        }

        // No need to update metric elements since they have been removed

        console.log('AI/ML insights failed to load');
    }
}

function updateAISalesMetrics(deepLearningData, anomaliesData) {
    // This function is kept for compatibility but no longer updates any elements
    // since the metric cards have been removed
    console.log('AI metrics data received:', { deepLearningData, anomaliesData });
}

// Helper function to format currency
function formatCurrency(amount) {
    if (typeof amount !== 'number') return '$0';
    return '$' + amount.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 });
}

function updateAISalesInsights(clvData, marketBasketData) {
    const insightsElement = document.getElementById('ai-sales-insights');
    if (!insightsElement) return;

    let insights = [];

    // Add CLV insights
    if (clvData?.summary) {
        const topCategory = Object.entries(clvData.summary).sort((a, b) => b[1].avg_clv - a[1].avg_clv)[0];
        if (topCategory) {
            insights.push({
                type: 'success',
                icon: '💰',
                title: 'High-Value Customers',
                description: `${topCategory[0]} customers have highest CLV: $${topCategory[1].avg_clv.toFixed(2)}`
            });
        }
    }

    // Add market basket insights
    if (marketBasketData?.association_rules && marketBasketData.association_rules.length > 0) {
        const topRule = marketBasketData.association_rules[0];
        insights.push({
            type: 'info',
            icon: '🛒',
            title: 'Cross-Selling Opportunity',
            description: `Strong association between products (Lift: ${topRule.lift.toFixed(2)})`
        });
    }

    // Add anomaly insights
    insights.push({
        type: 'warning',
        icon: '🚨',
        title: 'Fraud Detection Active',
        description: 'AI monitoring transactions for suspicious patterns'
    });

    // Add prediction insights
    insights.push({
        type: 'success',
        icon: '📈',
        title: 'Sales Forecasting',
        description: 'Deep learning models predicting future sales trends'
    });

    // Render insights
    insightsElement.innerHTML = insights.map(insight => `
        <div class="flex items-start gap-3 p-3 bg-gray-700/50 rounded-lg">
            <div class="text-2xl">${insight.icon}</div>
            <div class="flex-1">
                <div class="font-medium text-sm text-${insight.type === 'success' ? 'green' : insight.type === 'warning' ? 'yellow' : 'blue'}-300">
                    ${insight.title}
                </div>
                <div class="text-xs text-gray-400 mt-1">${insight.description}</div>
            </div>
        </div>
    `).join('');
}

// Fallback function to update metrics from direct data
function updateAISalesMetricsFromData(mlData) {
    // This function is kept for compatibility but no longer updates any elements
    // since the metric cards have been removed
    console.log('AI metrics data from fallback:', mlData);
}

// Fallback function to update insights from direct data
function updateAISalesInsightsFromData(mlData) {
    const insightsElement = document.getElementById('ai-sales-insights');
    if (!insightsElement) return;

    let insights = [];

    // Add deep learning insights
    if (mlData.deep_learning_performance) {
        insights.push({
            type: 'success',
            icon: '🧠',
            title: 'Deep Learning Model',
            description: `R² Score: ${(mlData.deep_learning_performance.r2 * 100).toFixed(1)}% | RMSE: ${mlData.deep_learning_performance.rmse?.toFixed(2) || 'N/A'}`
        });
    }

    // Add prediction insights
    if (mlData.future_sales_predictions) {
        insights.push({
            type: 'info',
            icon: '📈',
            title: 'Sales Forecasting',
            description: `Predicting ${mlData.future_sales_predictions.length} months ahead with AI models`
        });
    }

    // Add anomaly insights
    if (mlData.anomaly_detection) {
        insights.push({
            type: 'warning',
            icon: '🚨',
            title: 'Anomaly Detection',
            description: `Detected ${mlData.anomaly_detection.total_anomalies || 0} unusual patterns in sales data`
        });
    }

    // Add general AI insights
    insights.push({
        type: 'success',
        icon: '🤖',
        title: 'AI Analytics Active',
        description: 'Machine learning models analyzing sales patterns and trends'
    });

    // Render insights
    insightsElement.innerHTML = insights.map(insight => `
        <div class="flex items-start gap-3 p-3 bg-gray-700/50 rounded-lg">
            <div class="text-2xl">${insight.icon}</div>
            <div class="flex-1">
                <div class="font-medium text-sm text-${insight.type === 'success' ? 'green' : insight.type === 'warning' ? 'yellow' : 'blue'}-300">
                    ${insight.title}
                </div>
                <div class="text-xs text-gray-400 mt-1">${insight.description}</div>
            </div>
        </div>
    `).join('');
}

// Initialize AI/ML features when page loads
document.addEventListener('DOMContentLoaded', function () {
    console.log('Sales.js loaded, checking if we should load AI analytics...');
    if (window.location.pathname.includes('sales.html')) {
        console.log('Loading AI sales analytics...');
        loadAISalesAnalytics();
    }
});

// Also try to load AI analytics after a short delay to ensure everything is ready
setTimeout(() => {
    if (window.location.pathname.includes('sales.html')) {
        console.log('Loading AI sales analytics (delayed)...');
        loadAISalesAnalytics();
    }
}, 2000);
