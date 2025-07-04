<?php
/**
 * Top Products API Endpoint
 * Returns top performing products by sales
 */

// Set CORS for production (replace with your domain)
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: https://yourdomain.com');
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

// TODO: Add authentication/authorization here

try {
    $db = getDB();
    
    // Query top products
    $sql = "
        SELECT 
            p.product_name,
            pc.category_name,
            psc.subcategory_name,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as order_count,
            SUM(oi.quantity) as total_quantity,
            ROUND((SUM(oi.profit) / SUM(oi.sales)) * 100, 2) as profit_margin
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_categories pc ON p.category_id = pc.category_id
        JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
        JOIN orders o ON oi.order_id = o.order_id
        GROUP BY p.product_id, p.product_name, pc.category_name, psc.subcategory_name
        ORDER BY total_sales DESC
        LIMIT 10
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
    error_log('Top Products API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
}
?> 