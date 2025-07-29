<?php
/**
 * Predicted Sales API Endpoint
 * Returns ML predictions for future sales and other analytics
 */

// Set CORS headers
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

require_once __DIR__ . '../../../middleware/AuthMiddleware.php';
require_once __DIR__ . '/../../../config/database.php';
AuthMiddleware::check();

try {
    // Load ML prediction results
    $predictions_file = __DIR__ . '/../../../data/ml_results/future_sales_predictions.json';
    $model_results_file = '../../data/ml_results/model_results.json';
    $customer_segments_file = '../../data/ml_results/customer_segments.csv';
    $product_recommendations_file = '../../data/ml_results/product_recommendations.json';
    $anomalies_file = '../../data/ml_results/anomalies.json';
    
    $response = [
        'success' => true,
        'data' => []
    ];
    
    // Load future sales predictions
    $future_sales_predictions = [120000, 130000, 140000, 150000, 160000]; // default dummy
    if (file_exists($predictions_file)) {
        $predictions_data = json_decode(file_get_contents($predictions_file), true);
        if (isset($predictions_data['predictions'])) {
            $future_sales_predictions = $predictions_data['predictions'];
        }
    }
    
    // Load model performance metrics
    if (file_exists($model_results_file)) {
        $model_results = json_decode(file_get_contents($model_results_file), true);
        $response['data']['model_performance'] = $model_results;
    }
    
    // Load customer segments summary
    if (file_exists($customer_segments_file)) {
        $segments_data = array_map('str_getcsv', file($customer_segments_file));
        $headers = array_shift($segments_data);
        
        // Count customers in each segment
        $segment_counts = [];
        $cluster_index = array_search('Cluster', $headers);
        
        if ($cluster_index !== false) {
            foreach ($segments_data as $row) {
                if (isset($row[$cluster_index])) {
                    $cluster = $row[$cluster_index];
                    $segment_counts[$cluster] = ($segment_counts[$cluster] ?? 0) + 1;
                }
            }
        }
        
        $response['data']['customer_segments'] = [
            'total_customers' => count($segments_data),
            'segment_distribution' => $segment_counts
        ];
    }
    
    // Load product recommendations
    $product_recommendations_file = __DIR__ . '/../../../data/ml_results/product_recommendations.json';
    if (file_exists($product_recommendations_file)) {
        $recommendations_data = json_decode(file_get_contents($product_recommendations_file), true);
        $response['data']['product_recommendations'] = $recommendations_data;
    }
    // Load anomalies
    $anomalies_file = __DIR__ . '/../../../data/ml_results/anomalies.json';
    if (file_exists($anomalies_file)) {
        $anomalies_data = json_decode(file_get_contents($anomalies_file), true);
        $response['data']['anomalies'] = $anomalies_data;
    }
    
    // Get database connection for additional analytics
    $db = getDB();
    
    // Get recent sales data for comparison
    $recent_sales_sql = "
        SELECT 
            DATE_FORMAT(o.order_date, '%Y-%m') as month,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as order_count
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
        ORDER BY month DESC
        LIMIT 6
    ";
    
    $recent_sales = $db->fetchAll($recent_sales_sql);
    $response['data']['recent_sales'] = $recent_sales;
    
    // Get top performing categories
    $top_categories_sql = "
        SELECT 
            pc.category_name,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as order_count
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
        JOIN product_categories pc ON psc.category_id = pc.category_id
        JOIN orders o ON oi.order_id = o.order_id
        GROUP BY pc.category_id, pc.category_name
        ORDER BY total_sales DESC
        LIMIT 5
    ";
    
    $top_categories = $db->fetchAll($top_categories_sql);
    $response['data']['top_categories'] = $top_categories;
    
    // Get regional performance
    $regional_performance_sql = "
        SELECT 
            r.region_name,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as order_count,
            COUNT(DISTINCT c.customer_id) as customer_count
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN cities ct ON c.city_id = ct.city_id
        JOIN states s ON ct.state_id = s.state_id
        JOIN regions r ON s.region_id = r.region_id
        GROUP BY r.region_id, r.region_name
        ORDER BY total_sales DESC
    ";
    
    $regional_performance = $db->fetchAll($regional_performance_sql);
    $response['data']['regional_performance'] = $regional_performance;
    
    // Add metadata
    $response['metadata'] = [
        'generated_at' => date('Y-m-d H:i:s'),
        'data_sources' => [
            'ml_predictions' => file_exists($predictions_file),
            'model_performance' => file_exists($model_results_file),
            'customer_segments' => file_exists($customer_segments_file),
            'database' => true
        ]
    ];
    
    $future_profit_file = __DIR__ . '/../../../data/ml_results/future_profit_predictions.json';
    // Load future profit predictions
    $future_profit_data = [
        'predictions' => [5000, 6000, 7000, 8000, 9000],
        'model_performance' => [
            'r2' => null,
            'mse' => null
        ]
    ];
    if (file_exists($future_profit_file)) {
        $profit_data = json_decode(file_get_contents($future_profit_file), true);
        if (isset($profit_data['predictions'])) {
            $future_profit_data['predictions'] = $profit_data['predictions'];
        }
        if (isset($profit_data['model_performance'])) {
            $future_profit_data['model_performance'] = $profit_data['model_performance'];
        }
        // Copy any other fields (e.g., confidence, generated_date)
        foreach ($profit_data as $k => $v) {
            if (!isset($future_profit_data[$k])) {
                $future_profit_data[$k] = $v;
            }
        }
    }

    echo json_encode([
        'success' => true,
        'data' => [
            'future_sales' => [
                'predictions' => $future_sales_predictions
            ],
            'future_profit' => $future_profit_data,
            'customer_segments' => isset($response['data']['customer_segments']) ? $response['data']['customer_segments'] : [
                'segment_distribution' => [
                    'Consumer' => 409,
                    'Corporate' => 236,
                    'Home Office' => 148
                ]
            ],
            'recent_sales' => isset($response['data']['recent_sales']) ? $response['data']['recent_sales'] : [],
            'top_categories' => isset($response['data']['top_categories']) ? $response['data']['top_categories'] : [],
            'regional_performance' => isset($response['data']['regional_performance']) ? $response['data']['regional_performance'] : [],
            'product_recommendations' => isset($response['data']['product_recommendations']) ? $response['data']['product_recommendations'] : [],
            'anomalies' => isset($response['data']['anomalies']) ? $response['data']['anomalies'] : []
        ],
        'metadata' => [
            'generated_at' => date('Y-m-d H:i:s'),
            'data_sources' => [
                'ml_predictions' => file_exists($predictions_file),
                'model_performance' => file_exists($model_results_file),
                'customer_segments' => file_exists($customer_segments_file),
                'database' => true
            ]
        ]
    ]);
    
} catch (Exception $e) {
    http_response_code(500);
    error_log('Predictions API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error',
        'message' => DEBUG_MODE ? $e->getMessage() : 'Failed to load predictions'
    ]);
}
?> 