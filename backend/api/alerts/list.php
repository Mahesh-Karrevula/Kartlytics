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

// Instead, load anomalies from the ML output file
$anomalies_file = __DIR__ . '/../../../data/ml_results/anomalies.json';
$alerts = [];
if (file_exists($anomalies_file)) {
    $anomalies_data = json_decode(file_get_contents($anomalies_file), true);
    // Map anomalies to alert format if needed
    if (isset($anomalies_data['anomalies'])) {
        foreach ($anomalies_data['anomalies'] as $anomaly) {
            $alerts[] = [
                'type' => $anomaly['type'] ?? 'Anomaly',
                'category' => $anomaly['category'] ?? 'General',
                'severity' => $anomaly['severity'] ?? 'Medium',
                'message' => $anomaly['message'] ?? ($anomaly['description'] ?? 'Anomaly detected'),
                'description' => $anomaly['description'] ?? '',
                'status' => 'Active',
                'created_at' => $anomaly['timestamp'] ?? date('Y-m-d H:i:s'),
                'updated_at' => $anomaly['timestamp'] ?? date('Y-m-d H:i:s'),
            ];
        }
    }
}

// Return the alerts in the expected API format
$response = [
    'success' => true,
    'data' => [
        'alerts' => $alerts,
        'statistics' => [
            'total' => count($alerts),
            'high_count' => count(array_filter($alerts, fn($a) => $a['severity'] === 'High')),
            'medium_count' => count(array_filter($alerts, fn($a) => $a['severity'] === 'Medium')),
            'low_count' => count(array_filter($alerts, fn($a) => $a['severity'] === 'Low')),
            'resolved_count' => 0,
            'active_count' => count($alerts),
        ],
        'categories' => array_values(array_map(function($cat) use ($alerts) {
            return [
                'category' => $cat,
                'count' => count(array_filter($alerts, fn($a) => $a['category'] === $cat)),
            ];
        }, array_unique(array_column($alerts, 'category')))),
        'activity' => [],
        'pagination' => [
            'limit' => count($alerts),
            'offset' => 0,
            'total' => count($alerts),
        ]
    ],
    'metadata' => [
        'generated_at' => date('Y-m-d H:i:s'),
        'filters_applied' => [],
        'note' => 'Alerts are now loaded from ML anomalies.json, not the database.'
    ]
];
echo json_encode($response);
exit;

?> 