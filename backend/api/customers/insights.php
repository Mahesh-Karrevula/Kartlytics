<?php
/**
 * Customer Insights API Endpoint
 * Returns customer analytics for the dashboard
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

require_once __DIR__ . '/../../../utils/csv_utils.php';
// Remove database and AuthMiddleware usage for this endpoint

try {
    // Read all-time, processed data from CSV
    $csv_path = __DIR__ . '/../../../data/processed/customer_features.csv';
    $rows = readCSV($csv_path);

    // Total customers
    $total_customers = count($rows);

    // Segment distribution
    $segments = [];
    foreach ($rows as $row) {
        $seg = $row['Segment'];
        if (!isset($segments[$seg])) {
            $segments[$seg] = 0;
        }
        $segments[$seg]++;
    }
    $segment_data = [];
    foreach ($segments as $seg => $count) {
        $segment_data[] = ['segment' => $seg, 'count' => $count];
    }

    // Top customers by sales
    usort($rows, function($a, $b) { return (float)$b['Total_Sales'] <=> (float)$a['Total_Sales']; });
    $top_customers = array_slice($rows, 0, 10);
    $top_customers_out = [];
    foreach ($top_customers as $row) {
        $top_customers_out[] = [
            'customer_id' => $row['Customer ID'],
            'total_sales' => (float)$row['Total_Sales'],
            'total_profit' => (float)$row['Total_Profit'],
            'recency' => isset($row['Recency']) ? (int)$row['Recency'] : null,
            'margin_class' => isset($row['Margin_Class']) ? $row['Margin_Class'] : null,
            'clv' => isset($row['CLV']) ? (float)$row['CLV'] : null,
            'order_count' => isset($row['Order_Count']) ? (int)$row['Order_Count'] : null
        ];
    }

    // Regional distribution
    $regions = [];
    foreach ($rows as $row) {
        $reg = $row['Region'];
        if (!isset($regions[$reg])) {
            $regions[$reg] = 0;
        }
        $regions[$reg]++;
    }
    $region_data = [];
    foreach ($regions as $reg => $count) {
        $region_data[] = ['region' => $reg, 'customer_count' => $count];
    }

    echo json_encode([
        'success' => true,
        'data' => [
            'total_customers' => $total_customers,
            'segments' => $segment_data,
            'top_customers' => $top_customers_out,
            'regions' => $region_data
        ]
    ]);
} catch (Exception $e) {
    http_response_code(500);
    error_log('Customer Insights API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error'
    ]);
} 