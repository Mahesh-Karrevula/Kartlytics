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

require_once dirname(__DIR__, 3) . '/utils/csv_utils.php';

try {
    // Read all-time, processed data from CSV
    $csv_path = __DIR__ . '/../../../data/processed/monthly_sales.csv';
    $rows = readCSV($csv_path);

    // Aggregate by month (YYYY-MM)
    $monthly_data = [];
    foreach ($rows as $row) {
        $month = $row['Order Year'] . '-' . str_pad($row['Order Month'], 2, '0', STR_PAD_LEFT);
        if (!isset($monthly_data[$month])) {
            $monthly_data[$month] = [
                'month' => $month,
                'total_sales' => 0,
                'total_profit' => 0,
                'total_cost' => 0,
                'order_count' => 0,
                'item_count' => 0,
                'profit_margin' => 0,
                'margin_class' => null
            ];
        }
        $monthly_data[$month]['total_sales'] += (float)$row['Sales'];
        $monthly_data[$month]['total_profit'] += (float)$row['Profit'];
        $monthly_data[$month]['total_cost'] += (float)$row['Cost'];
        $monthly_data[$month]['order_count'] += (int)$row['Order ID'];
        $monthly_data[$month]['item_count'] += (int)$row['Quantity'];
    }
    // Calculate margin and class for each month
    foreach ($monthly_data as &$m) {
        $m['profit_margin'] = $m['total_sales'] > 0 ? $m['total_profit'] / $m['total_sales'] : 0;
        if ($m['profit_margin'] >= 0.2) {
            $m['margin_class'] = 'High';
        } elseif ($m['profit_margin'] >= 0.1) {
            $m['margin_class'] = 'Medium';
        } else {
            $m['margin_class'] = 'Low';
        }
    }
    unset($m);
    // Sort by month ascending
    ksort($monthly_data);
    $data = array_values($monthly_data);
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
