<?php
/**
 * Top Products API Endpoint
 * Returns top performing products by sales
 */

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *'); // For testing, change to your domain in production
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Handle preflight requests
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

// Only allow GET method
if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once dirname(__DIR__, 3) . '/config/database.php';
require_once '../../middleware/AuthMiddleware.php';
//AuthMiddleware::check();

// TODO: Add authentication/authorization here

try {
    $db = getDB();

    $sql = "
        SELECT 
            p.product_name,
            pc.category_name,
            psc.subcategory_name,
            SUM(oi.sales) AS total_sales,
            SUM(oi.profit) AS total_profit,
            COUNT(DISTINCT oi.order_id) AS order_count,
            SUM(oi.quantity) AS total_quantity,
            ROUND((SUM(oi.profit) / NULLIF(SUM(oi.sales), 0)) * 100, 2) AS profit_margin
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
        JOIN product_categories pc ON psc.category_id = pc.category_id
        GROUP BY p.product_id, p.product_name, pc.category_name, psc.subcategory_name
        ORDER BY total_sales DESC
        LIMIT 10
    ";

    $data = $db->fetchAll($sql);

    echo json_encode([
        'success' => true,
        'data' => $data,
        'count' => count($data)
    ]);

} catch (Exception $e) {
    http_response_code(500);
    error_log('Top Products API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
}
