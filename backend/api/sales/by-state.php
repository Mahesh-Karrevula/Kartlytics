<?php
/**
 * Sales by State API Endpoint
 * Returns sales data grouped by US state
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

require_once '../../../config/database.php';
require_once '../../../utils/csv_utils.php';

try {
    // Read all-time, processed data from CSV
    $csv_path = __DIR__ . '/../../../data/processed/cleaned_superstore.csv';
    $rows = readCSV($csv_path);

    // Aggregate by state
    $state_data = [];
    foreach ($rows as $row) {
        $state = $row['State'];
        if (!isset($state_data[$state])) {
            $state_data[$state] = [
                'state' => $state,
                'state_code' => isset($row['State Code']) ? $row['State Code'] : '',
                'total_sales' => 0,
                'total_profit' => 0,
                'total_cost' => 0,
                'order_count' => 0,
                'item_count' => 0,
                'profit_margin' => 0,
                'margin_class' => null
            ];
        }
        $state_data[$state]['total_sales'] += (float)$row['Sales'];
        $state_data[$state]['total_profit'] += (float)$row['Profit'];
        $state_data[$state]['total_cost'] += ((float)$row['Sales'] - (float)$row['Profit']);
        $state_data[$state]['order_count'] += 1; // Each row is an order item
        $state_data[$state]['item_count'] += (int)$row['Quantity'];
    }
    // Calculate margin and class for each state
    foreach ($state_data as &$s) {
        $s['profit_margin'] = $s['total_sales'] > 0 ? $s['total_profit'] / $s['total_sales'] : 0;
        if ($s['profit_margin'] >= 0.2) {
            $s['margin_class'] = 'High';
        } elseif ($s['profit_margin'] >= 0.1) {
            $s['margin_class'] = 'Medium';
        } else {
            $s['margin_class'] = 'Low';
        }
    }
    unset($s);
    // Re-index for output
    $data = array_values($state_data);
    echo json_encode([
        'success' => true,
        'data' => $data,
        'count' => count($data)
    ]);
} catch (Exception $e) {
    error_log('Sales by State API error: ' . $e->getMessage());
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database query failed'
    ]);
} 