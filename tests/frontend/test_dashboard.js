window.onload = function () {
    const testProducts = [
        { product_name: 'A', category_name: 'Cat', subcategory_name: 'Sub', total_sales: 100, total_profit: 20, order_count: 5, total_quantity: 10, profit_margin: 20 }
    ];
    const root = document;
    // Stat cards
    if (root.getElementById('total-sales') && root.getElementById('total-orders')) {
        console.log('PASS: Stat cards present');
    } else {
        console.log('FAIL: Stat cards missing');
    }
    // ML Insights
    if (root.getElementById('mlFutureSalesChart') && root.getElementById('mlProductRecommendations')) {
        console.log('PASS: ML Insights section present');
    } else {
        console.log('FAIL: ML Insights section missing');
    }
    // Customer Insights
    if (root.getElementById('customerInsightsSection')) {
        console.log('PASS: Customer Insights section present');
    } else {
        console.log('FAIL: Customer Insights section missing');
    }
    // Product Table
    if (root.querySelector('#topProductsTable tbody')) {
        console.log('PASS: Product table present');
    } else {
        console.log('FAIL: Product table missing');
    }
}; 