<?php
/**
 * Customer Insights API Endpoint
 * Returns customer analytics for the dashboard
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
require_once dirname(__DIR__, 2) . '/middleware/AuthMiddleware.php';

AuthMiddleware::check();



try {
    $db = getDB();
    // Total customers
    $total_customers = $db->fetchOne('SELECT COUNT(*) as total FROM customers')['total'];
    // Segment distribution
    $segments = $db->fetchAll('SELECT cs.segment_name, COUNT(*) as count FROM customers c JOIN customer_segments cs ON c.segment_id = cs.segment_id GROUP BY cs.segment_id, cs.segment_name');
    // Top customers by sales
    $top_customers = $db->fetchAll('SELECT c.customer_id, c.customer_name, SUM(oi.sales) as total_sales FROM customers c JOIN orders o ON c.customer_id = o.customer_id JOIN order_items oi ON o.order_id = oi.order_id GROUP BY c.customer_id, c.customer_name ORDER BY total_sales DESC LIMIT 10');
    // Regional distribution
    $regions = $db->fetchAll('SELECT r.region_name, COUNT(DISTINCT c.customer_id) as customer_count FROM customers c JOIN cities ci ON c.city_id = ci.city_id JOIN states s ON ci.state_id = s.state_id JOIN regions r ON s.region_id = r.region_id GROUP BY r.region_id, r.region_name');
    echo json_encode([
        'success' => true,
        'data' => [
            'total_customers' => $total_customers,
            'segments' => $segments,
            'top_customers' => $top_customers,
            'regions' => $regions
        ]
    ]);
} catch (Exception $e) {
    http_response_code(500);
    error_log('Customer Insights API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
} 