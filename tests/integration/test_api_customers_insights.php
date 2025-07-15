<?php
// Integration test for /api/customers/insights.php

function call_api($headers = []) {
    $url = 'http://localhost/Internship_project/backend/api/customers/insights.php';
    $opts = [
        'http' => [
            'method' => 'GET',
            'header' => ''
        ]
    ];
    foreach ($headers as $k => $v) {
        $opts['http']['header'] .= "$k: $v\r\n";
    }
    $context = stream_context_create($opts);
    $response = file_get_contents($url, false, $context);
    return json_decode($response, true);
}

$apiKey = getenv('API_KEY') ?: 'testkey';

// Test: Success with correct API key
$result = call_api(['X-API-KEY' => $apiKey]);
if ($result['success'] && isset($result['data']['total_customers'])) {
    echo "PASS: /api/customers/insights.php returns customer data\n";
} else {
    echo "FAIL: /api/customers/insights.php did not return expected data\n";
}

// Test: Auth failure
$result = call_api(['X-API-KEY' => 'wrongkey']);
if (!$result['success'] && isset($result['error'])) {
    echo "PASS: /api/customers/insights.php rejects bad API key\n";
} else {
    echo "FAIL: /api/customers/insights.php did not reject bad API key\n";
} 