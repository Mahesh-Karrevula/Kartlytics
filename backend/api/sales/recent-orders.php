<?php
/**
 * Recent Orders API Endpoint
 * Returns the latest 10 orders for real-time sales activity feed
 */

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}
if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once dirname(__DIR__, 3) . '/config/database.php';
require_once '../../middleware/AuthMiddleware.php';
// AuthMiddleware::check(); // Uncomment if authentication is required

try {
    $db = getDB();
    $sql = "
        SELECT 
            o.order_id,
            o.order_date,
            c.customer_name,
            SUM(oi.sales) AS order_total
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN order_items oi ON o.order_id = oi.order_id
        GROUP BY o.order_id, o.order_date, c.customer_name
        ORDER BY o.order_date DESC
        LIMIT 10
    ";
    $orders = $db->fetchAll($sql);
    echo json_encode([
        'success' => true,
        'data' => $orders
    ]);
} catch (Exception $e) {
    http_response_code(500);
    error_log('Recent Orders API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
} 