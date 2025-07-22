<?php
/**
 * Monthly Sales API Endpoint
 * Returns monthly sales and profit data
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

// Allow only GET requests
if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once dirname(__DIR__, 3) . '/config/database.php';

require_once '../../middleware/AuthMiddleware.php';
//AuthMiddleware::check();

try {
    $db = getDB();

    // Parse filter parameters
    $type = isset($_GET['type']) ? $_GET['type'] : 'month';
    $start = isset($_GET['start']) ? $_GET['start'] : null;
    $end = isset($_GET['end']) ? $_GET['end'] : null;

    $where = '';

    // ✅ SQL: Monthly aggregated sales and profit
    $sql = "
        SELECT 
            DATE_FORMAT(o.order_date, '%Y-%m') AS month,
            SUM(oi.sales) AS total_sales,
            SUM(oi.profit) AS total_profit,
            COUNT(DISTINCT o.order_id) AS order_count
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        $where
        GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
        ORDER BY month ASC
    ";

    $data = $db->fetchAll($sql);

    echo json_encode([
        'success' => true,
        'data' => $data,
        'count' => count($data)
    ]);

} catch (Exception $e) {
    error_log("Monthly Sales API error: " . $e->getMessage());
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database query failed'
    ]);
}
?>
