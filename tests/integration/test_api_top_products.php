<?php
$url = 'http://localhost/Internship_project/backend/api/products/top.php';
$options = [
    'http' => [
        'header' => "X-API-KEY: testkey\r\n"
    ]
];
$context = stream_context_create($options);
$response = file_get_contents($url, false, $context);
if ($response) {
    $data = json_decode($response, true);
    if ($data && isset($data['success']) && $data['success']) {
        echo "PASS: API returned success\n";
    } else {
        echo "FAIL: API did not return success\n";
    }
} else {
    echo "FAIL: No response from API\n";
} 