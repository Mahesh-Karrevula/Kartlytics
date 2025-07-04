// ProductList.js
function ProductList(products) {
    const container = document.createElement('div');
    container.className = 'product-list';
    if (!products || products.length === 0) {
        container.innerHTML = '<p>No products found.</p>';
        return container;
    }
    const table = document.createElement('table');
    table.innerHTML = `
        <thead>
            <tr>
                <th>Product</th>
                <th>Category</th>
                <th>Subcategory</th>
                <th>Sales</th>
                <th>Profit</th>
                <th>Orders</th>
                <th>Quantity</th>
                <th>Profit Margin (%)</th>
            </tr>
        </thead>
        <tbody>
            ${products.map(p => `
                <tr>
                    <td>${p.product_name}</td>
                    <td>${p.category_name}</td>
                    <td>${p.subcategory_name}</td>
                    <td>${p.total_sales}</td>
                    <td>${p.total_profit}</td>
                    <td>${p.order_count}</td>
                    <td>${p.total_quantity}</td>
                    <td>${p.profit_margin}</td>
                </tr>
            `).join('')}
        </tbody>
    `;
    container.appendChild(table);
    return container;
}

// Export for use in dashboard.js
window.ProductList = ProductList; 