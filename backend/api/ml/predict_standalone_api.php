<?php

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once __DIR__ . '/predict_standalone.php';

try {
    
    $input = json_decode(file_get_contents('php:
    
    if (!$input || !isset($input['model_id']) || !isset($input['features'])) {
        throw new Exception('Missing required parameters: model_id and features');
    }
    
    $modelId = $input['model_id'];
    $features = $input['features'];

    $prediction = makePredictionStandalone($modelId, $features);
    
    echo json_encode([
        'success' => true,
        'data' => [
            'model_id' => $modelId,
            'input_features' => $features,
            'prediction' => $prediction['prediction'],
            'confidence' => $prediction['confidence'],
            'model_metrics' => $prediction['metrics']
        ]
    ]);
    
} catch (Exception $e) {
    http_response_code(500);
    error_log('ML Prediction API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error',
        'message' => $e->getMessage()
    ]);
}
?>
