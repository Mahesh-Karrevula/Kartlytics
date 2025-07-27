<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

require_once '../../../config/database.php';

class ExplainabilityController {
    private $conn;
    
    public function __construct($conn) {
        $this->conn = $conn;
    }
    
    public function getExplainabilityData($modelId) {
        try {
            // Simulate SHAP/LIME explainability data
            $explainabilityData = $this->generateExplainabilityData($modelId);
            
            return [
                'success' => true,
                'data' => [
                    'model_id' => $modelId,
                    'explainability' => $explainabilityData,
                    'last_updated' => date('Y-m-d H:i:s')
                ]
            ];
            
        } catch (Exception $e) {
            return [
                'success' => false,
                'error' => $e->getMessage()
            ];
        }
    }
    
    public function explainPrediction($modelId, $inputData) {
        try {
            // Simulate prediction explanation
            $explanation = $this->generatePredictionExplanation($modelId, $inputData);
            
            return [
                'success' => true,
                'data' => [
                    'model_id' => $modelId,
                    'input_data' => $inputData,
                    'explanation' => $explanation,
                    'generated_at' => date('Y-m-d H:i:s')
                ]
            ];
            
        } catch (Exception $e) {
            return [
                'success' => false,
                'error' => $e->getMessage()
            ];
        }
    }
    
    private function generateExplainabilityData($modelId) {
        // Read real model results
        $modelResultsPath = '../../../data/ml_results/model_results.json';
        $modelResults = json_decode(file_get_contents($modelResultsPath), true);
        
        switch ($modelId) {
            case 'sales_prediction':
                $featureImportance = $modelResults['sales_prediction']['feature_importance'] ?? [];
                return [
                    'shap_values' => $featureImportance,
                    'feature_importance' => $this->normalizeFeatureImportance($featureImportance),
                    'lime_explanation' => [
                        'local_weights' => $this->normalizeFeatureImportance($featureImportance),
                        'intercept' => 25000.0,
                        'score' => 0.85
                    ],
                    'partial_dependence' => [
                        'Month_Num' => [
                            [1, 45000], [2, 42000], [3, 38000], [4, 35000],
                            [5, 32000], [6, 30000], [7, 28000], [8, 30000],
                            [9, 35000], [10, 40000], [11, 43000], [12, 46000]
                        ],
                        'Quantity' => [
                            [1, 20000], [2, 25000], [3, 30000], [4, 35000],
                            [5, 40000], [6, 45000], [7, 50000], [8, 55000]
                        ]
                    ]
                ];
                
            case 'profit_prediction':
                $featureImportance = $modelResults['profit_prediction']['feature_importance'] ?? [];
                return [
                    'shap_values' => $featureImportance,
                    'feature_importance' => $this->normalizeFeatureImportance($featureImportance),
                    'lime_explanation' => [
                        'local_weights' => $this->normalizeFeatureImportance($featureImportance),
                        'intercept' => 50.0,
                        'score' => 0.78
                    ],
                    'partial_dependence' => [
                        'Sales' => [
                            [100, 15], [500, 75], [1000, 150], [1500, 225],
                            [2000, 300], [2500, 375], [3000, 450]
                        ],
                        'Discount' => [
                            [0, 200], [0.1, 150], [0.2, 100], [0.3, 50],
                            [0.4, 0], [0.5, -50]
                        ]
                    ]
                ];
                
            case 'customer_segmentation':
                $clusterAnalysis = $modelResults['customer_segmentation']['cluster_analysis'] ?? [];
                $clusterLabels = $modelResults['customer_segmentation']['cluster_labels'] ?? [];
                return [
                    'cluster_centers' => $this->getClusterCenters($clusterAnalysis, $clusterLabels),
                    'feature_importance' => [
                        'Total_Sales' => 0.45,
                        'Order_Count' => 0.30,
                        'Total_Profit' => 0.25
                    ],
                    'silhouette_scores' => [
                        'Low-Value Frequent' => 0.68,
                        'Low-Value Occasional' => 0.72,
                        'High-Value Frequent' => 0.85,
                        'Low-Value Occasional' => 0.71
                    ]
                ];
                
            case 'profitability_classification':
                $featureImportance = $modelResults['profitability_classification']['feature_importance'] ?? [];
                return [
                    'shap_values' => $featureImportance,
                    'feature_importance' => $this->normalizeFeatureImportance($featureImportance),
                    'lime_explanation' => [
                        'local_weights' => $this->normalizeFeatureImportance($featureImportance),
                        'intercept' => 0.5,
                        'score' => 0.94
                    ],
                    'decision_boundary' => [
                        'threshold' => 0.5,
                        'precision_recall_curve' => [
                            [0.0, 1.0], [0.1, 0.98], [0.2, 0.95], [0.3, 0.92],
                            [0.4, 0.88], [0.5, 0.85], [0.6, 0.80], [0.7, 0.75],
                            [0.8, 0.68], [0.9, 0.60], [1.0, 0.50]
                        ]
                    ]
                ];
                
            default:
                return [];
        }
    }
    
    private function generatePredictionExplanation($modelId, $inputData) {
        $baseExplanation = [
            'model_type' => $this->getModelType($modelId),
            'prediction_confidence' => rand(75, 95) / 100,
            'key_factors' => [],
            'risk_factors' => [],
            'recommendations' => []
        ];
        
        switch ($modelId) {
            case 'sales_prediction':
                $baseExplanation['key_factors'] = [
                    'Seasonal patterns show strong influence on sales',
                    'Order quantity has moderate positive impact',
                    'Month number affects sales through seasonal trends'
                ];
                $baseExplanation['risk_factors'] = [
                    'High variability in seasonal demand',
                    'External factors not captured in model'
                ];
                $baseExplanation['recommendations'] = [
                    'Consider seasonal inventory planning',
                    'Monitor external market conditions',
                    'Validate predictions with domain experts'
                ];
                break;
                
            case 'profit_prediction':
                $baseExplanation['key_factors'] = [
                    'Sales amount is the primary driver of profit',
                    'Discounts significantly reduce profit margins',
                    'Quantity has minimal impact on profit per unit'
                ];
                $baseExplanation['risk_factors'] = [
                    'High discount rates can lead to losses',
                    'Fixed costs not accounted for in model'
                ];
                $baseExplanation['recommendations'] = [
                    'Optimize discount strategies',
                    'Monitor cost structures',
                    'Consider volume-based pricing'
                ];
                break;
                
            case 'customer_segmentation':
                $baseExplanation['key_factors'] = [
                    'Total sales value is the primary segmentation factor',
                    'Order frequency indicates customer engagement',
                    'Profit contribution determines customer value'
                ];
                $baseExplanation['risk_factors'] = [
                    'Customer behavior may change over time',
                    'Segments may overlap in edge cases'
                ];
                $baseExplanation['recommendations'] = [
                    'Regularly update customer segments',
                    'Develop targeted marketing strategies',
                    'Monitor segment migration patterns'
                ];
                break;
                
            case 'profitability_classification':
                $baseExplanation['key_factors'] = [
                    'Discount rate is the strongest predictor',
                    'Sales amount influences profitability',
                    'Quantity has minimal impact on classification'
                ];
                $baseExplanation['risk_factors'] = [
                    'Model may miss nuanced profitability factors',
                    'Threshold sensitivity affects classification accuracy'
                ];
                $baseExplanation['recommendations'] = [
                    'Regularly review discount policies',
                    'Monitor classification accuracy',
                    'Consider additional profitability factors'
                ];
                break;
        }
        
        return $baseExplanation;
    }
    
    private function getModelType($modelId) {
        $types = [
            'sales_prediction' => 'regression',
            'profit_prediction' => 'regression',
            'customer_segmentation' => 'clustering',
            'profitability_classification' => 'classification'
        ];
        
        return $types[$modelId] ?? 'unknown';
    }
    
    private function normalizeFeatureImportance($featureImportance) {
        if (empty($featureImportance)) {
            return [];
        }
        
        $absValues = array_map('abs', $featureImportance);
        $sum = array_sum($absValues);
        
        if ($sum == 0) {
            return array_fill_keys(array_keys($featureImportance), 0);
        }
        
        $normalized = [];
        foreach ($featureImportance as $feature => $value) {
            $normalized[$feature] = abs($value) / $sum;
        }
        
        return $normalized;
    }
    
    private function getClusterCenters($clusterAnalysis, $clusterLabels) {
        $centers = [];
        foreach ($clusterLabels as $index => $label) {
            $centers[$label] = [
                $clusterAnalysis['Total_Sales'][$index] ?? 0,
                $clusterAnalysis['Order_Count'][$index] ?? 0,
                $clusterAnalysis['Total_Profit'][$index] ?? 0
            ];
        }
        return $centers;
    }
}

// Initialize database connection
try {
    $db = Database::getInstance();
    $conn = $db->getConnection();
} catch (Exception $e) {
    $conn = null; // Use null connection for file-based operations
}

// Handle requests
$controller = new ExplainabilityController($conn);

$method = $_SERVER['REQUEST_METHOD'];
$path = $_SERVER['REQUEST_URI'];
$pathParts = explode('/', trim($path, '/'));

switch ($method) {
    case 'GET':
        if (isset($pathParts[count($pathParts) - 1]) && $pathParts[count($pathParts) - 1] !== 'explainability.php') {
            $modelId = $pathParts[count($pathParts) - 1];
            echo json_encode($controller->getExplainabilityData($modelId));
        } else {
            echo json_encode(['success' => false, 'error' => 'Model ID required']);
        }
        break;
    case 'POST':
        $input = json_decode(file_get_contents('php://input'), true);
        if (isset($input['model_id']) && isset($input['input_data'])) {
            echo json_encode($controller->explainPrediction($input['model_id'], $input['input_data']));
        } else {
            echo json_encode(['success' => false, 'error' => 'Model ID and input data required']);
        }
        break;
    default:
        echo json_encode(['success' => false, 'error' => 'Method not allowed']);
        break;
}
?> 