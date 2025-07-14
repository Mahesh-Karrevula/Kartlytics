<?php
/**
 * Sales by Region API Endpoint
 * Returns sales data grouped by region
 */

// Set CORS headers
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Handle preflight OPTIONS request
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

// Only allow GET
if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once '../../../config/database.php'; // ✅ FIXED: semicolon added here

try {
    $db = getDB();

    // Query sales grouped by region and country
    $sql = "
        SELECT 
            r.region_name,
            c.country_name,
            SUM(oi.sales) AS total_sales,
            SUM(oi.profit) AS total_profit,
            COUNT(DISTINCT o.order_id) AS order_count,
            COUNT(DISTINCT o.customer_id) AS customer_count
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN customers cu ON o.customer_id = cu.customer_id
        JOIN cities ci ON cu.city_id = ci.city_id
        JOIN states s ON ci.state_id = s.state_id
        JOIN regions r ON s.region_id = r.region_id
        JOIN countries c ON s.country_id = c.country_id
        GROUP BY r.region_id, r.region_name, c.country_name
        ORDER BY total_sales DESC
    ";

    $data = $db->fetchAll($sql);

    echo json_encode([
        'success' => true,
        'data' => $data,
        'count' => count($data)
    ]);

} catch (Exception $e) {
    error_log('Sales by Region API error: ' . $e->getMessage());
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database query failed'
    ]);
}
?>
