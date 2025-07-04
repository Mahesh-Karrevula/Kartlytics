window.onload = function () {
    const testProducts = [
        { product_name: 'A', category_name: 'Cat', subcategory_name: 'Sub', total_sales: 100, total_profit: 20, order_count: 5, total_quantity: 10, profit_margin: 20 }
    ];
    const root = document.createElement('div');
    document.body.appendChild(root);
    root.appendChild(ProductList(testProducts));
    if (root.querySelector('table')) {
        console.log('PASS: ProductList renders a table');
    } else {
        console.log('FAIL: ProductList does not render a table');
    }
}; 