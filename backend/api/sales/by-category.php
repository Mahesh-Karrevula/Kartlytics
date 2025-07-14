<?php
/**
 * Sales by Category API Endpoint
 * Returns sales data grouped by product category
 */

// Set CORS for production (replace with your domain)
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Handle preflight requests
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

// Only allow GET requests
if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once('../../../config/database.php');

try {
    $db = getDB();

    // ✅ Corrected SQL: join through subcategories to reach categories
    $sql = "
        SELECT 
            pc.category_name,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as order_count,
            COUNT(oi.order_item_id) as item_count
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
        JOIN product_categories pc ON psc.category_id = pc.category_id
        JOIN orders o ON oi.order_id = o.order_id
        GROUP BY pc.category_id, pc.category_name
        ORDER BY total_sales DESC
    ";

    $data = $db->fetchAll($sql);

    $response = [
        'success' => true,
        'data' => $data,
        'count' => count($data)
    ];

    echo json_encode($response);

} catch (Exception $e) {
    http_response_code(500);
    error_log('Sales by Category API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
}
