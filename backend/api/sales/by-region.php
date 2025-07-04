<?php
/**
 * Sales by Region API Endpoint
 * Returns sales data grouped by region
 */

// Set CORS for production (replace with your domain)
// Example: header('Access-Control-Allow-Origin: https://mycompany.com');
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Handle preflight requests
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

require_once '../../config/database.php';

try {
    $db = getDB();
    
    // Query sales by region
    $sql = "
        SELECT 
            r.region_name,
            c.country_name,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as order_count,
            COUNT(DISTINCT o.customer_id) as customer_count
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN customers cust ON o.customer_id = cust.customer_id
        JOIN cities ct ON cust.city_id = ct.city_id
        JOIN states s ON ct.state_id = s.state_id
        JOIN regions r ON s.region_id = r.region_id
        JOIN countries c ON r.country_id = c.country_id
        GROUP BY r.region_id, r.region_name, c.country_name
        ORDER BY total_sales DESC
    ";
    
    $data = $db->fetchAll($sql);
    
    // Format the response
    $response = [
        'success' => true,
        'data' => $data,
        'count' => count($data)
    ];
    
    echo json_encode($response);
    
} catch (Exception $e) {
    http_response_code(500);
    // Use generic error message for client, log details server-side
    error_log('Sales by Region API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
}
?> 