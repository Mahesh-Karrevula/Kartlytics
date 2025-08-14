<?php

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once __DIR__ . '/../../../config/database.php';

try {
    
    $input = json_decode(file_get_contents('php:
    
    if (!$input || !isset($input['model_id']) || !isset($input['features'])) {
        throw new Exception('Missing required parameters: model_id and features');
    }
    
    $modelId = $input['model_id'];
    $features = $input['features'];

    $prediction = makePrediction($modelId, $features);
    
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

function makePrediction($modelId, $features) {
    
    $modelResultsPath = __DIR__ . '/../../../data/ml_results/model_results.json';
    if (!file_exists($modelResultsPath)) {
        throw new Exception('Model results file not found');
    }
    
    $modelResults = json_decode(file_get_contents($modelResultsPath), true);
    
    if (!isset($modelResults[$modelId])) {
        throw new Exception('Model not found: ' . $modelId);
    }
    
    $model = $modelResults[$modelId];

    switch ($modelId) {
        case 'sales_prediction':
            return predictSales($model, $features);
            
        case 'profit_prediction':
            return predictProfit($model, $features);
            
        case 'customer_segmentation':
            return predictCustomerSegment($model, $features);
            
        case 'profitability_classification':
            return predictProfitability($model, $features);
            
        default:
            throw new Exception('Unknown model: ' . $modelId);
    }
}

function predictSales($model, $features) {
    
    $prediction = 0;
    $totalWeight = 0;
    
    foreach ($model['feature_importance'] as $feature => $importance) {
        if (isset($features[$feature])) {
            $value = $features[$feature];

            if ($feature === 'Month_Num') {
                $value = $value / 12; 
            } elseif ($feature === 'Quantity') {
                $value = $value / 100; 
            } elseif ($feature === 'Order ID') {
                
                $value = crc32($value) % 1000 / 1000;
            }

            $importance = (float)$importance;
            $prediction += $value * $importance;
            $totalWeight += abs($importance);
        }
    }

    $basePrediction = $prediction * ($model['r2'] ?? 0.5) * 50000;

    $variation = sqrt($model['mse'] ?? 1000000) * (rand(-10, 10) / 100);
    
    return [
        'prediction' => max(0, $basePrediction + $variation),
        'confidence' => $model['r2'] ?? 0.5,
        'metrics' => [
            'r2' => $model['r2'] ?? 0,
            'mse' => $model['mse'] ?? 0
        ]
    ];
}

function predictProfit($model, $features) {
    
    $prediction = 0;
    $totalWeight = 0;
    
    foreach ($model['feature_importance'] as $feature => $importance) {
        if (isset($features[$feature])) {
            $value = $features[$feature];

            if ($feature === 'Sales') {
                $value = $value / 1000; 
            } elseif ($feature === 'Discount') {
                $value = $value / 100; 
            } elseif ($feature === 'Quantity') {
                $value = $value / 10; 
            }

            $importance = (float)$importance;
            $prediction += $value * $importance;
            $totalWeight += abs($importance);
        }
    }

    $basePrediction = $prediction * ($model['r2'] ?? 0.5) * 1000;

    $variation = sqrt($model['mse'] ?? 100) * (rand(-5, 5) / 100);
    
    return [
        'prediction' => max(0, $basePrediction + $variation),
        'confidence' => $model['r2'] ?? 0.5,
        'metrics' => [
            'r2' => $model['r2'] ?? 0,
            'mse' => $model['mse'] ?? 0,
            'mae' => $model['mae'] ?? 0
        ]
    ];
}

function predictCustomerSegment($model, $features) {
    
    $clusterCenters = $model['cluster_centers'] ?? [
        [0.5, 1.5, -0.2],   
        [-0.7, -0.9, -0.4], 
        [2.6, 0.9, 2.2],    
        [0.0, 0.1, 0.1]     
    ];

    $normalizedFeatures = [
        ($features['Total_Sales'] ?? 1000) / 1000,
        ($features['Order_Count'] ?? 1) / 10,
        ($features['Total_Profit'] ?? 100) / 100
    ];

    $minDistance = PHP_FLOAT_MAX;
    $closestCluster = 0;
    
    foreach ($clusterCenters as $i => $center) {
        $distance = 0;
        for ($j = 0; $j < count($normalizedFeatures); $j++) {
            $distance += pow($normalizedFeatures[$j] - $center[$j], 2);
        }
        $distance = sqrt($distance);
        
        if ($distance < $minDistance) {
            $minDistance = $distance;
            $closestCluster = $i;
        }
    }
    
    $segmentNames = ['Low-Value Frequent', 'Low-Value Occasional', 'High-Value Frequent', 'Low-Value Occasional'];
    
    return [
        'prediction' => $closestCluster,
        'segment_name' => $segmentNames[$closestCluster] ?? 'Unknown',
        'confidence' => max(0.1, 1 - $minDistance), 
        'metrics' => [
            'n_clusters' => $model['n_clusters'] ?? 4,
            'distance_to_center' => $minDistance
        ]
    ];
}

function predictProfitability($model, $features) {
    
    $prediction = 0;
    $totalWeight = 0;
    
    foreach ($model['feature_importance'] as $feature => $importance) {
        if (isset($features[$feature])) {
            $value = $features[$feature];

            if ($feature === 'Sales') {
                $value = $value / 1000;
            } elseif ($feature === 'Discount') {
                $value = $value / 100;
            } elseif ($feature === 'Quantity') {
                $value = $value / 10;
            }

            $importance = (float)$importance;
            $prediction += $value * $importance;
            $totalWeight += abs($importance);
        }
    }

    $probability = 1 / (1 + exp(-$prediction / $totalWeight));
    
    return [
        'prediction' => $probability,
        'is_profitable' => $probability > 0.5,
        'confidence' => $model['accuracy'] ?? 0.5,
        'metrics' => [
            'accuracy' => $model['accuracy'] ?? 0,
            'precision' => $model['classification_report']['1']['precision'] ?? 0,
            'recall' => $model['classification_report']['1']['recall'] ?? 0
        ]
    ];
}
?>
