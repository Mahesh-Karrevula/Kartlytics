<?php
/**
 * Traffic Sources API Endpoint
 * Returns mock traffic source data for dashboard pie chart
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

// TODO: Replace with real data if available
$mockData = [
    'Web' => 62,
    'Mobile' => 28,
    'Ads' => 10
];

echo json_encode([
    'success' => true,
    'data' => $mockData
]); 