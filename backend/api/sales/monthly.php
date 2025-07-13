<?php
/**
 * Monthly Sales API Endpoint
 * Returns monthly sales and profit data for charts
 */

// Set CORS for production (replace with your domain)
// Example: header('Access-Control-Allow-Origin: https://mycompany.com');
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *'); // For testing only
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

require_once __DIR__ . '/../../../config/database.php';
// Simple API key authentication example
$expectedApiKey = 'YOUR_SECURE_API_KEY';
$providedApiKey = $_SERVER['HTTP_AUTHORIZATION'] ?? '';
if ($providedApiKey !== 'Bearer ' . $expectedApiKey) {
    http_response_code(401);
    echo json_encode(['success' => false, 'error' => 'Unauthorized']);
    exit();
}

try {
    $db = getDB();
    
    // Query monthly sales data
    $sql = "
        SELECT 
            DATE_FORMAT(o.order_date, '%Y-%m') as month,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as order_count
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
        ORDER BY month ASC
        LIMIT 12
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
    error_log('Monthly Sales API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
}
?> 