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
require_once dirname(__DIR__, 3) . '/utils/csv_utils.php';
//AuthMiddleware::check();

// TODO: Add authentication/authorization here

try {
    // Read all-time, processed data from CSV
    $csv_path = __DIR__ . '/../../../data/processed/cleaned_superstore.csv';
    $rows = readCSV($csv_path);

    $limit = isset($_GET['limit']) ? intval($_GET['limit']) : 10;
    $direction = isset($_GET['direction']) && strtolower($_GET['direction']) === 'asc' ? 'asc' : 'desc';

    // Aggregate by product
    $product_data = [];
    foreach ($rows as $row) {
        $key = $row['Product ID'];
        if (!isset($product_data[$key])) {
            $product_data[$key] = [
                'product_id' => $row['Product ID'],
                'product_name' => $row['Product Name'],
                'category' => $row['Category'],
                'subcategory' => $row['Sub-Category'],
                'total_sales' => 0,
                'total_profit' => 0,
                'total_cost' => 0,
                'order_count' => 0,
                'total_quantity' => 0,
                'profit_margin' => 0,
                'margin_class' => null
            ];
        }
        $product_data[$key]['total_sales'] += (float)$row['Sales'];
        $product_data[$key]['total_profit'] += (float)$row['Profit'];
        $product_data[$key]['total_cost'] += ((float)$row['Sales'] - (float)$row['Profit']);
        $product_data[$key]['order_count'] += 1; // Each row is an order item
        $product_data[$key]['total_quantity'] += (int)$row['Quantity'];
    }
    // Calculate margin and class for each product
    foreach ($product_data as &$p) {
        $p['profit_margin'] = $p['total_sales'] > 0 ? $p['total_profit'] / $p['total_sales'] : 0;
        if ($p['profit_margin'] >= 0.2) {
            $p['margin_class'] = 'High';
        } elseif ($p['profit_margin'] >= 0.1) {
            $p['margin_class'] = 'Medium';
        } else {
            $p['margin_class'] = 'Low';
        }
    }
    unset($p);
    // Sort by total_sales desc or asc based on direction
    if ($direction === 'asc') {
        usort($product_data, function($a, $b) { return $a['total_sales'] <=> $b['total_sales']; });
    } else {
        usort($product_data, function($a, $b) { return $b['total_sales'] <=> $a['total_sales']; });
    }
    $data = array_slice(array_values($product_data), 0, $limit);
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
