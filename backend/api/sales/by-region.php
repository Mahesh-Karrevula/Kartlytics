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
require_once('../../../utils/csv_utils.php');

try {
    // Read all-time, processed data from CSV
    $csv_path = __DIR__ . '/../../../data/processed/monthly_sales.csv';
    $rows = readCSV($csv_path);

    // Aggregate by region for all-time
    $region_data = [];
    foreach ($rows as $row) {
        $region = $row['Region'];
        if (!isset($region_data[$region])) {
            $region_data[$region] = [
                'region' => $region,
                'total_sales' => 0,
                'total_profit' => 0,
                'total_cost' => 0,
                'order_count' => 0,
                'item_count' => 0,
                'profit_margin' => 0,
                'margin_class' => null
            ];
        }
        $region_data[$region]['total_sales'] += (float)$row['Sales'];
        $region_data[$region]['total_profit'] += (float)$row['Profit'];
        $region_data[$region]['total_cost'] += (float)$row['Cost'];
        $region_data[$region]['order_count'] += (int)$row['Order ID'];
        $region_data[$region]['item_count'] += (int)$row['Quantity'];
    }
    // Calculate margin and class for each region
    foreach ($region_data as &$reg) {
        $reg['profit_margin'] = $reg['total_sales'] > 0 ? $reg['total_profit'] / $reg['total_sales'] : 0;
        if ($reg['profit_margin'] >= 0.2) {
            $reg['margin_class'] = 'High';
        } elseif ($reg['profit_margin'] >= 0.1) {
            $reg['margin_class'] = 'Medium';
        } else {
            $reg['margin_class'] = 'Low';
        }
    }
    unset($reg);
    // Re-index for output
    $data = array_values($region_data);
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
