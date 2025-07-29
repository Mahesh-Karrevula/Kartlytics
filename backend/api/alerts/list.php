<?php
/**
 * Alerts API Endpoint
 * Returns comprehensive alert data with filtering and management capabilities
 */

// Set CORS headers
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Handle preflight requests
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

require_once __DIR__ . '/../../middleware/AuthMiddleware.php';
require_once __DIR__ . '/../../../config/database.php';
AuthMiddleware::check();

try {
    $db = getDB();
    
    // Get query parameters for filtering
    $severity = $_GET['severity'] ?? null;
    $category = $_GET['category'] ?? null;
    $status = $_GET['status'] ?? null;
    $limit = min((int)($_GET['limit'] ?? 50), 100); // Max 100 alerts
    $offset = (int)($_GET['offset'] ?? 0);
    
    // Check if alerts table exists
    $tableExists = $db->query("SHOW TABLES LIKE 'alerts'")->rowCount() > 0;
    
    if (!$tableExists) {
        // Return empty data if table doesn't exist
        echo json_encode([
            'success' => true,
            'data' => [
                'alerts' => [],
                'statistics' => [
                    'total' => 0,
                    'high_count' => 0,
                    'medium_count' => 0,
                    'low_count' => 0,
                    'resolved_count' => 0,
                    'active_count' => 0
                ],
                'categories' => [],
                'activity' => [],
                'pagination' => [
                    'limit' => $limit,
                    'offset' => $offset,
                    'total' => 0
                ]
            ],
            'metadata' => [
                'generated_at' => date('Y-m-d H:i:s'),
                'filters_applied' => [
                    'severity' => $severity,
                    'category' => $category,
                    'status' => $status
                ],
                'note' => 'No alerts table found. Alerts will appear here once the system detects anomalies.'
            ]
        ]);
        exit();
    }
    
    // Build the base query
    $sql = "SELECT * FROM alerts WHERE 1=1";
    $params = [];
    
    if ($severity) {
        $sql .= " AND severity = ?";
        $params[] = $severity;
    }
    
    if ($category) {
        $sql .= " AND category = ?";
        $params[] = $category;
    }
    
    if ($status) {
        $sql .= " AND status = ?";
        $params[] = $status;
    }
    
    $sql .= " ORDER BY created_at DESC LIMIT ? OFFSET ?";
    $params[] = $limit;
    $params[] = $offset;
    
    // Execute the query
    $alerts = $db->fetchAll($sql, $params);
    
    // Get alert statistics
    $statsSQL = "SELECT 
        COUNT(*) as total,
        SUM(CASE WHEN severity = 'High' THEN 1 ELSE 0 END) as high_count,
        SUM(CASE WHEN severity = 'Medium' THEN 1 ELSE 0 END) as medium_count,
        SUM(CASE WHEN severity = 'Low' THEN 1 ELSE 0 END) as low_count,
        SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) as resolved_count,
        SUM(CASE WHEN status = 'Active' THEN 1 ELSE 0 END) as active_count
        FROM alerts";
    
    $stats = $db->fetchOne($statsSQL);
    
    // Get alerts by category
    $categorySQL = "SELECT category, COUNT(*) as count FROM alerts GROUP BY category";
    $categories = $db->fetchAll($categorySQL);
    
    // Get recent alert activity
    $activitySQL = "SELECT 
        DATE(created_at) as date,
        COUNT(*) as count,
        severity
        FROM alerts 
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
        GROUP BY DATE(created_at), severity
        ORDER BY date DESC";
    
    $activity = $db->fetchAll($activitySQL);
    
    echo json_encode([
        'success' => true,
        'data' => [
            'alerts' => $alerts,
            'statistics' => $stats,
            'categories' => $categories,
            'activity' => $activity,
            'pagination' => [
                'limit' => $limit,
                'offset' => $offset,
                'total' => $stats['total']
            ]
        ],
        'metadata' => [
            'generated_at' => date('Y-m-d H:i:s'),
            'filters_applied' => [
                'severity' => $severity,
                'category' => $category,
                'status' => $status
            ]
        ]
    ]);
    
} catch (Exception $e) {
    http_response_code(500);
    error_log('Alerts API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error',
        'message' => DEBUG_MODE ? $e->getMessage() : 'Failed to load alerts'
    ]);
}
?> 