<?php
// Simple test for ML data loading
echo "Testing ML Data Loading...\n\n";

// Test 1: Check if model results file exists and can be read
echo "1. Testing Model Results File\n";
$modelResultsPath = 'data/ml_results/model_results.json';
if (file_exists($modelResultsPath)) {
    echo "✅ Model results file exists\n";
    $modelResults = json_decode(file_get_contents($modelResultsPath), true);
    if ($modelResults) {
        echo "✅ Model results file is valid JSON\n";
        echo "   Available models: " . implode(', ', array_keys($modelResults)) . "\n";
        
        // Show some real metrics
        if (isset($modelResults['sales_prediction'])) {
            echo "   Sales Prediction R²: " . ($modelResults['sales_prediction']['r2'] * 100) . "%\n";
            echo "   Sales Prediction MSE: " . number_format($modelResults['sales_prediction']['mse'], 2) . "\n";
        }
        
        if (isset($modelResults['profitability_classification'])) {
            echo "   Classification Accuracy: " . ($modelResults['profitability_classification']['accuracy'] * 100) . "%\n";
        }
    } else {
        echo "❌ Model results file is not valid JSON\n";
    }
} else {
    echo "❌ Model results file not found\n";
}

// Test 2: Check customer segments file
echo "\n2. Testing Customer Segments File\n";
$customerSegmentsPath = 'data/ml_results/customer_segments.csv';
if (file_exists($customerSegmentsPath)) {
    echo "✅ Customer segments file exists\n";
    $lines = file($customerSegmentsPath);
    echo "   Total customers: " . (count($lines) - 1) . "\n";
    
    if (count($lines) > 1) {
        $headers = str_getcsv($lines[0]);
        $sampleLine = str_getcsv($lines[1]);
        echo "   Sample customer: " . $sampleLine[0] . " (Sales: $" . number_format($sampleLine[1], 2) . ")\n";
    }
} else {
    echo "❌ Customer segments file not found\n";
}

// Test 3: Check future predictions
echo "\n3. Testing Future Predictions\n";
$futureSalesPath = 'data/ml_results/future_sales_predictions.json';
if (file_exists($futureSalesPath)) {
    echo "✅ Future sales predictions file exists\n";
    $futureSales = json_decode(file_get_contents($futureSalesPath), true);
    if ($futureSales && isset($futureSales['predictions'])) {
        echo "   Number of predictions: " . count($futureSales['predictions']) . "\n";
        echo "   Sample prediction: $" . number_format($futureSales['predictions'][0], 2) . "\n";
    }
} else {
    echo "❌ Future sales predictions file not found\n";
}

echo "\n✅ ML Data testing completed!\n";
?> 