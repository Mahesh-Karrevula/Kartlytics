<?php
/**
 * Sales by Category API Endpoint
 * Returns sales data grouped by product category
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
    
    // Query sales by category
    $sql = "
        SELECT 
            pc.category_name,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as order_count,
            COUNT(oi.order_item_id) as item_count
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_categories pc ON p.category_id = pc.category_id
        JOIN orders o ON oi.order_id = o.order_id
        GROUP BY pc.category_id, pc.category_name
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
    error_log('Sales by Category API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
}
?> 