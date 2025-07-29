<?php
/**
 * Sales by Category API Endpoint
 * Returns sales data grouped by product category
 */

// Set CORS for production (replace with your domain)
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Handle preflight requests
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

// Only allow GET requests
if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once('../../../utils/csv_utils.php');

try {
    // Read all-time, processed data from CSV
    $csv_path = __DIR__ . '/../../../data/processed/monthly_sales.csv';
    $rows = readCSV($csv_path);

    // Aggregate by category for all-time
    $category_data = [];
    foreach ($rows as $row) {
        $cat = $row['Category'];
        if (!isset($category_data[$cat])) {
            $category_data[$cat] = [
                'category_name' => $cat,
                'total_sales' => 0,
                'total_profit' => 0,
                'total_cost' => 0,
                'order_count' => 0,
                'item_count' => 0,
                'profit_margin' => 0,
                'margin_class' => null
            ];
        }
        $category_data[$cat]['total_sales'] += (float)$row['Sales'];
        $category_data[$cat]['total_profit'] += (float)$row['Profit'];
        $category_data[$cat]['total_cost'] += (float)$row['Cost'];
        $category_data[$cat]['order_count'] += (int)$row['Order ID'];
        $category_data[$cat]['item_count'] += (int)$row['Quantity'];
    }
    // Calculate margin and class for each category
    foreach ($category_data as &$cat) {
        $cat['profit_margin'] = $cat['total_sales'] > 0 ? $cat['total_profit'] / $cat['total_sales'] : 0;
        if ($cat['profit_margin'] >= 0.2) {
            $cat['margin_class'] = 'High';
        } elseif ($cat['profit_margin'] >= 0.1) {
            $cat['margin_class'] = 'Medium';
        } else {
            $cat['margin_class'] = 'Low';
        }
    }
    unset($cat);
    // Re-index for output
    $data = array_values($category_data);
    $response = [
        'success' => true,
        'data' => $data,
        'count' => count($data)
    ];
    echo json_encode($response);

} catch (Exception $e) {
    http_response_code(500);
    error_log('Sales by Category API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
}
