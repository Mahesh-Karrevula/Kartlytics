<?php
// Direct test script for ML API endpoints
echo "Testing ML API Endpoints Directly...\n\n";

// Test 1: Models endpoint
echo "1. Testing Models API\n";
$_SERVER['REQUEST_URI'] = '/backend/api/ml/models.php';
$_SERVER['REQUEST_METHOD'] = 'GET';

ob_start();
include 'backend/api/ml/models.php';
$modelsResponse = ob_get_clean();
$modelsData = json_decode($modelsResponse, true);

if ($modelsData && isset($modelsData['success']) && $modelsData['success']) {
    echo "✅ Models endpoint working\n";
    echo "   Total models: " . $modelsData['data']['total_models'] . "\n";
    echo "   Active models: " . $modelsData['data']['active_models'] . "\n";
    
    // Show model details
    foreach ($modelsData['data']['models'] as $model) {
        echo "   - " . $model['name'] . " (R²: " . ($model['metrics']['r2'] * 100) . "%)" . "\n";
    }
} else {
    echo "❌ Models endpoint failed\n";
    echo "   Response: " . $modelsResponse . "\n";
}

// Test 2: Model details endpoint
echo "\n2. Testing Model Details API\n";
$_SERVER['REQUEST_URI'] = '/backend/api/ml/models.php/sales_prediction';
$_SERVER['REQUEST_METHOD'] = 'GET';

ob_start();
include 'backend/api/ml/models.php';
$modelDetailsResponse = ob_get_clean();
$modelDetailsData = json_decode($modelDetailsResponse, true);

if ($modelDetailsData && isset($modelDetailsData['success']) && $modelDetailsData['success']) {
    echo "✅ Model details endpoint working\n";
    echo "   Model ID: " . $modelDetailsData['data']['model_id'] . "\n";
    echo "   Sample output: " . $modelDetailsData['data']['sample_data']['output'] . "\n";
} else {
    echo "❌ Model details endpoint failed\n";
    echo "   Response: " . $modelDetailsResponse . "\n";
}

// Test 3: Explainability endpoint
echo "\n3. Testing Explainability API\n";
$_SERVER['REQUEST_URI'] = '/backend/api/ml/explainability.php/sales_prediction';
$_SERVER['REQUEST_METHOD'] = 'GET';

ob_start();
include 'backend/api/ml/explainability.php';
$explainabilityResponse = ob_get_clean();
$explainabilityData = json_decode($explainabilityResponse, true);

if ($explainabilityData && isset($explainabilityData['success']) && $explainabilityData['success']) {
    echo "✅ Explainability endpoint working\n";
    echo "   Model ID: " . $explainabilityData['data']['model_id'] . "\n";
    echo "   SHAP values available: " . (isset($explainabilityData['data']['explainability']['shap_values']) ? 'Yes' : 'No') . "\n";
    
    if (isset($explainabilityData['data']['explainability']['shap_values'])) {
        foreach ($explainabilityData['data']['explainability']['shap_values'] as $feature => $value) {
            echo "     - $feature: $value\n";
        }
    }
} else {
    echo "❌ Explainability endpoint failed\n";
    echo "   Response: " . $explainabilityResponse . "\n";
}

echo "\n✅ ML API testing completed!\n";
?> 