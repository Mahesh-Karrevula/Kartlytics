<?php
// Simple API router for PHP built-in server
$request_uri = $_SERVER['REQUEST_URI'];

// Debug logging
error_log("API Router: Request URI = " . $request_uri);

// Check if this is an API request
if (strpos($request_uri, '/api/') === 0) {
    // Remove /api/ prefix
    $api_path = substr($request_uri, 5);
    
    // Remove query string
    $api_path = strtok($api_path, '?');
    
    // Construct the full path to the backend API file
    $backend_path = __DIR__ . '/backend/api/' . $api_path . '.php';
    
    error_log("API Router: API Path = " . $api_path);
    error_log("API Router: Backend Path = " . $backend_path);
    error_log("API Router: File exists = " . (file_exists($backend_path) ? 'YES' : 'NO'));
    
    // Check if the file exists
    if (file_exists($backend_path)) {
        // Include the API file
        include $backend_path;
        exit;
    } else {
        // Return 404 for API files that don't exist
        http_response_code(404);
        echo json_encode(['success' => false, 'error' => 'API endpoint not found', 'path' => $backend_path]);
        exit;
    }
}

// For non-API requests, continue with normal processing
return false;
?>
