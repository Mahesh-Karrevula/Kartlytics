<?php
// Test script for ML API endpoints
echo "Testing ML API Endpoints...\n\n";

// Test 1: Models endpoint
echo "1. Testing /backend/api/ml/models.php\n";
$modelsUrl = 'http://localhost:8000/backend/api/ml/models.php';
$modelsResponse = file_get_contents($modelsUrl);
$modelsData = json_decode($modelsResponse, true);

if ($modelsData && isset($modelsData['success']) && $modelsData['success']) {
    echo "✅ Models endpoint working\n";
    echo "   Total models: " . $modelsData['data']['total_models'] . "\n";
    echo "   Active models: " . $modelsData['data']['active_models'] . "\n";
} else {
    echo "❌ Models endpoint failed\n";
    echo "   Response: " . $modelsResponse . "\n";
}

// Test 2: Model details endpoint
echo "\n2. Testing /backend/api/ml/models.php/sales_prediction\n";
$modelDetailsUrl = 'http://localhost:8000/backend/api/ml/models.php/sales_prediction';
$modelDetailsResponse = file_get_contents($modelDetailsUrl);
$modelDetailsData = json_decode($modelDetailsResponse, true);

if ($modelDetailsData && isset($modelDetailsData['success']) && $modelDetailsData['success']) {
    echo "✅ Model details endpoint working\n";
    echo "   Model ID: " . $modelDetailsData['data']['model_id'] . "\n";
} else {
    echo "❌ Model details endpoint failed\n";
    echo "   Response: " . $modelDetailsResponse . "\n";
}

// Test 3: Explainability endpoint
echo "\n3. Testing /backend/api/ml/explainability.php/sales_prediction\n";
$explainabilityUrl = 'http://localhost:8000/backend/api/ml/explainability.php/sales_prediction';
$explainabilityResponse = file_get_contents($explainabilityUrl);
$explainabilityData = json_decode($explainabilityResponse, true);

if ($explainabilityData && isset($explainabilityData['success']) && $explainabilityData['success']) {
    echo "✅ Explainability endpoint working\n";
    echo "   Model ID: " . $explainabilityData['data']['model_id'] . "\n";
    echo "   SHAP values available: " . (isset($explainabilityData['data']['explainability']['shap_values']) ? 'Yes' : 'No') . "\n";
} else {
    echo "❌ Explainability endpoint failed\n";
    echo "   Response: " . $explainabilityResponse . "\n";
}

echo "\n✅ ML API testing completed!\n";
?> 