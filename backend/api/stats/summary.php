<?php
/**
 * Dashboard Statistics Summary API
 * 
 * Endpoint: /api/stats/summary
 * Method: GET
 * 
 * Role B: Backend API Development
 */

// =====================================================
// HEADERS & CONFIGURATION
// =====================================================

// Set CORS for production (replace with your domain)
// Example: header('Access-Control-Allow-Origin: https://mycompany.com');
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

// =====================================================
// INCLUDES
// =====================================================

require_once '../../../utils/csv_utils.php';


// =====================================================
// MAIN LOGIC
// =====================================================

try {
    // Read summary stats from processed file
    $summary_path = __DIR__ . '/../../../data/processed/summary_stats.json';
    $monthly_path = __DIR__ . '/../../../data/processed/monthly_sales.csv';
    $customer_path = __DIR__ . '/../../../data/processed/customer_features.csv';
    $summary = json_decode(file_get_contents($summary_path), true);
    $monthly = readCSV($monthly_path);
    $customers = readCSV($customer_path);

    // Top category by sales
    $category_sales = [];
    foreach ($monthly as $row) {
        $cat = $row['Category'];
        if (!isset($category_sales[$cat])) $category_sales[$cat] = 0;
        $category_sales[$cat] += (float)$row['Sales'];
    }
    arsort($category_sales);
    $top_category = key($category_sales);
    $top_category_sales = current($category_sales);

    // Segment distribution
    $segments = [];
    foreach ($customers as $row) {
        $seg = $row['Segment'];
        if (!isset($segments[$seg])) $segments[$seg] = 0;
        $segments[$seg]++;
    }
    $segment_data = [];
    foreach ($segments as $seg => $count) {
        $segment_data[] = ['segment' => $seg, 'customer_count' => $count];
    }

    // Regional performance
    $region_sales = [];
    foreach ($monthly as $row) {
        $reg = $row['Region'];
        if (!isset($region_sales[$reg])) $region_sales[$reg] = 0;
        $region_sales[$reg] += (float)$row['Sales'];
    }
    arsort($region_sales);
    $regional_performance = [];
    foreach ($region_sales as $reg => $sales) {
        $regional_performance[] = ['region' => $reg, 'total_sales' => $sales];
    }

    // Compose response
    $stats = [
        'total_sales' => $summary['total_sales'],
        'total_profit' => $summary['total_profit'],
        'total_orders' => $summary['total_orders'],
        'total_customers' => $summary['total_customers'],
        'profit_margin' => $summary['total_sales'] > 0 ? round($summary['total_profit'] / $summary['total_sales'] * 100, 2) : 0,
        'avg_profit_per_order' => ($summary['total_orders'] > 0) ? round($summary['total_profit'] / $summary['total_orders'], 2) : 0,
        'top_category' => $top_category,
        'top_category_sales' => $top_category_sales,
        'customer_segments' => $segment_data,
        'regional_performance' => $regional_performance,
        'last_updated' => date('Y-m-d H:i:s'),
        'data_source' => 'processed_files',
        // Add avg_order_value and conversion_rate
        'avg_order_value' => ($summary['total_orders'] > 0) ? round($summary['total_sales'] / $summary['total_orders'], 2) : 0,
        'conversion_rate' => 2.5 // Placeholder, update if you have real data
    ];
    echo json_encode([
        'success' => true,
        'data' => $stats,
        'timestamp' => date('Y-m-d H:i:s'),
        'message' => 'Dashboard statistics retrieved successfully'
    ]);
    
} catch (Exception $e) {
    $errorCode = $e->getCode() ?: 500;
    http_response_code($errorCode);
    // Use generic error message for client, log details server-side
    error_log('Stats Summary API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error',
        'code' => $errorCode,
        'timestamp' => date('Y-m-d H:i:s')
    ]);
}

// =====================================================
// FUNCTIONS
// =====================================================

/**
 * Get dashboard summary statistics
 */
function getDashboardStats() {
    $stats = [];
    
    // Get total sales
    $salesQuery = "
        SELECT 
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as total_orders,
            COUNT(DISTINCT o.customer_id) as total_customers
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
    ";
    
    $salesData = dbQueryOne($salesQuery);
    
    if ($salesData) {
        $stats['total_sales'] = (float) $salesData['total_sales'];
        $stats['total_profit'] = (float) $salesData['total_profit'];
        $stats['total_orders'] = (int) $salesData['total_orders'];
        $stats['total_customers'] = (int) $salesData['total_customers'];
        
        // Calculate profit margin
        if ($stats['total_sales'] > 0) {
            $stats['profit_margin'] = round(($stats['total_profit'] / $stats['total_sales']) * 100, 2);
        } else {
            $stats['profit_margin'] = 0;
        }
        // Add mock conversion rate (in percent)
        $stats['conversion_rate'] = 2.5;
    } else {
        // Default values if no data
        $stats = [
            'total_sales' => 0,
            'total_profit' => 0,
            'total_orders' => 0,
            'total_customers' => 0,
            'profit_margin' => 0,
            'conversion_rate' => 2.5
        ];
    }
    
    // Get additional metrics
    $stats['avg_order_value'] = $stats['total_orders'] > 0 ? 
        round($stats['total_sales'] / $stats['total_orders'], 2) : 0;
    
    $stats['avg_profit_per_order'] = $stats['total_orders'] > 0 ? 
        round($stats['total_profit'] / $stats['total_orders'], 2) : 0;
    
    // Get recent activity (last 30 days)
    $recentQuery = "
        SELECT 
            COUNT(DISTINCT o.order_id) as recent_orders,
            SUM(oi.sales) as recent_sales
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
    ";
    
    $recentData = dbQueryOne($recentQuery);
    if ($recentData) {
        $stats['recent_orders'] = (int) $recentData['recent_orders'];
        $stats['recent_sales'] = (float) $recentData['recent_sales'];
    } else {
        $stats['recent_orders'] = 0;
        $stats['recent_sales'] = 0;
    }
    
    // Get top performing category
    $topCategoryQuery = "
        SELECT 
            pc.category_name,
            SUM(oi.sales) as category_sales
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
        JOIN product_categories pc ON psc.category_id = pc.category_id
        GROUP BY pc.category_id, pc.category_name
        ORDER BY category_sales DESC
        LIMIT 1
    ";
    
    $topCategory = dbQueryOne($topCategoryQuery);
    if ($topCategory) {
        $stats['top_category'] = $topCategory['category_name'];
        $stats['top_category_sales'] = (float) $topCategory['category_sales'];
    } else {
        $stats['top_category'] = 'N/A';
        $stats['top_category_sales'] = 0;
    }
    
    // Get customer segment distribution
    $segmentQuery = "
        SELECT 
            cs.segment_name,
            COUNT(DISTINCT c.customer_id) as customer_count
        FROM customers c
        JOIN customer_segments cs ON c.segment_id = cs.segment_id
        GROUP BY cs.segment_id, cs.segment_name
        ORDER BY customer_count DESC
    ";
    
    $segments = dbQuery($segmentQuery);
    $stats['customer_segments'] = $segments;
    
    // Get regional performance
    $regionQuery = "
        SELECT 
            r.region_name,
            SUM(oi.sales) as region_sales,
            COUNT(DISTINCT o.order_id) as region_orders
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN cities ci ON c.city_id = ci.city_id
        JOIN states s ON ci.state_id = s.state_id
        JOIN regions r ON s.region_id = r.region_id
        GROUP BY r.region_id, r.region_name
        ORDER BY region_sales DESC
    ";
    
    $regions = dbQuery($regionQuery);
    $stats['regional_performance'] = $regions;
    
    // Add metadata
    $stats['last_updated'] = date('Y-m-d H:i:s');
    $stats['data_source'] = 'ecommerce_analytics';
    
    return $stats;
}

/**
 * Get monthly sales trend
 */
function getMonthlySalesTrend($months = 12) {
    $query = "
        SELECT 
            DATE_FORMAT(o.order_date, '%Y-%m') as month,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as total_orders,
            COUNT(DISTINCT o.customer_id) as unique_customers
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_date >= DATE_SUB(CURDATE(), INTERVAL ? MONTH)
        GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
        ORDER BY month DESC
        LIMIT ?
    ";
    
    return dbQuery($query, [$months, $months]);
}

/**
 * Get sales by category
 */
function getSalesByCategory() {
    $query = "
        SELECT 
            pc.category_name,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            COUNT(DISTINCT o.order_id) as total_orders,
            ROUND((SUM(oi.profit) / SUM(oi.sales)) * 100, 2) as profit_margin_percent
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
        JOIN product_categories pc ON psc.category_id = pc.category_id
        JOIN orders o ON oi.order_id = o.order_id
        GROUP BY pc.category_id, pc.category_name
        ORDER BY total_sales DESC
    ";
    
    return dbQuery($query);
}

/**
 * Get top products
 */
function getTopProducts($limit = 10) {
    $query = "
        SELECT 
            p.product_name,
            pc.category_name,
            psc.subcategory_name,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            SUM(oi.quantity) as total_quantity,
            COUNT(DISTINCT o.order_id) as order_count
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
        JOIN product_categories pc ON psc.category_id = pc.category_id
        JOIN orders o ON oi.order_id = o.order_id
        GROUP BY p.product_id, p.product_name, pc.category_name, psc.subcategory_name
        ORDER BY total_sales DESC
        LIMIT ?
    ";
    
    return dbQuery($query, [$limit]);
}

/**
 * Get sales by region
 */
function getSalesByRegion() {
    $query = "
        SELECT 
            r.region_name,
            COUNT(DISTINCT o.order_id) as total_orders,
            COUNT(DISTINCT o.customer_id) as unique_customers,
            SUM(oi.sales) as total_sales,
            SUM(oi.profit) as total_profit,
            ROUND(AVG(oi.sales), 2) as avg_order_value
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN cities ci ON c.city_id = ci.city_id
        JOIN states s ON ci.state_id = s.state_id
        JOIN regions r ON s.region_id = r.region_id
        GROUP BY r.region_id, r.region_name
        ORDER BY total_sales DESC
    ";
    
    return dbQuery($query);
}

// =====================================================
// UTILITY FUNCTIONS
// =====================================================

/**
 * Format currency
 */
function formatCurrency($amount) {
    return number_format($amount, 2, '.', ',');
}

/**
 * Format percentage
 */
function formatPercentage($value) {
    return number_format($value, 2) . '%';
}

/**
 * Validate date format
 */
function validateDate($date, $format = 'Y-m-d') {
    $d = DateTime::createFromFormat($format, $date);
    return $d && $d->format($format) === $date;
}

/**
 * Sanitize and validate input parameters
 */
function sanitizeParams($params) {
    $sanitized = [];
    
    foreach ($params as $key => $value) {
        $sanitized[$key] = htmlspecialchars(trim($value), ENT_QUOTES, 'UTF-8');
    }
    
    return $sanitized;
}

// =====================================================
// ERROR HANDLING
// =====================================================

/**
 * Log error for debugging
 */
function logError($message, $context = []) {
    $logEntry = [
        'timestamp' => date('Y-m-d H:i:s'),
        'message' => $message,
        'context' => $context,
        'url' => $_SERVER['REQUEST_URI'] ?? 'unknown',
        'method' => $_SERVER['REQUEST_METHOD'] ?? 'unknown',
        'ip' => $_SERVER['REMOTE_ADDR'] ?? 'unknown'
    ];
    
    error_log(json_encode($logEntry));
}

/**
 * Send error response
 */
function sendErrorResponse($message, $code = 500) {
    http_response_code($code);
    echo json_encode([
        'success' => false,
        'error' => $message,
        'code' => $code,
        'timestamp' => date('Y-m-d H:i:s')
    ]);
    exit();
} 