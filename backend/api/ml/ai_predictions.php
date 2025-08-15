<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

require_once __DIR__ . '/../../../config/database.php';

class AIPredictionsAPI {
    private $conn;
    
    public function __construct($db) {
        $this->conn = $db;
    }
    
    /**
     * Get AI/ML predictions summary
     */
    public function getAISummary() {
        try {
            $results_file = __DIR__ . '/../../../data/ml_results/advanced_ml_results.json';
            $insights_file = __DIR__ . '/../../../data/ml_results/ai_insights_report.json';
            
            $response = [
                'status' => 'success',
                'message' => 'AI/ML Summary retrieved successfully',
                'data' => []
            ];
            
            // Load advanced ML results
            if (file_exists($results_file)) {
                $results = json_decode(file_get_contents($results_file), true);
                $response['data']['advanced_results'] = [
                    'models_trained' => $results['models_trained'] ?? [],
                    'total_anomalies' => $results['total_anomalies_detected'] ?? 0,
                    'recommendations_generated' => $results['recommendations_generated'] ?? 0,
                    'clv_categories' => $results['clv_categories'] ?? [],
                    'pipeline_timestamp' => $results['pipeline_timestamp'] ?? null
                ];
            }
            
            // Load AI insights
            if (file_exists($insights_file)) {
                $insights = json_decode(file_get_contents($insights_file), true);
                $response['data']['ai_insights'] = $insights;
            }
            
            return $response;
            
        } catch (Exception $e) {
            return [
                'status' => 'error',
                'message' => 'Failed to retrieve AI summary: ' . $e->getMessage()
            ];
        }
    }
    
    /**
     * Get product recommendations for a customer
     */
    public function getRecommendations($customer_id) {
        try {
            $results_file = __DIR__ . '/../../../data/ml_results/advanced_ml_results.json';
            
            if (!file_exists($results_file)) {
                return [
                    'status' => 'error',
                    'message' => 'AI models not trained yet. Please run the ML pipeline first.'
                ];
            }
            
            $results = json_decode(file_get_contents($results_file), true);
            $recommendations = $results['advanced_models']['recommendations'] ?? [];
            
            if (isset($recommendations[$customer_id])) {
                $recommended_products = $recommendations[$customer_id];
                
                // Get product details for recommendations
                $product_ids = implode(',', array_map('intval', $recommended_products));
                $query = "SELECT Product_ID, Product_Name, Category, Sub_Category, Sales, Profit 
                         FROM superstore WHERE Product_ID IN ($product_ids)";
                
                $stmt = $this->conn->prepare($query);
                $stmt->execute();
                $products = $stmt->fetchAll(PDO::FETCH_ASSOC);
                
                return [
                    'status' => 'success',
                    'message' => 'Recommendations retrieved successfully',
                    'data' => [
                        'customer_id' => $customer_id,
                        'recommendations' => $products,
                        'total_recommendations' => count($products)
                    ]
                ];
            } else {
                return [
                    'status' => 'error',
                    'message' => 'No recommendations found for this customer'
                ];
            }
            
        } catch (Exception $e) {
            return [
                'status' => 'error',
                'message' => 'Failed to get recommendations: ' . $e->getMessage()
            ];
        }
    }
    
    /**
     * Get anomaly detection results
     */
    public function getAnomalies($limit = 50) {
        try {
            $results_file = __DIR__ . '/../../../data/ml_results/advanced_ml_results.json';
            
            if (!file_exists($results_file)) {
                return [
                    'status' => 'error',
                    'message' => 'AI models not trained yet. Please run the ML pipeline first.'
                ];
            }
            
            $results = json_decode(file_get_contents($results_file), true);
            $anomalies = $results['advanced_models']['anomaly_detection']['anomalous_transactions'] ?? [];
            
            // Limit results
            $anomalies = array_slice($anomalies, 0, $limit);
            
            return [
                'status' => 'success',
                'message' => 'Anomalies retrieved successfully',
                'data' => [
                    'anomalies' => $anomalies,
                    'total_anomalies' => count($anomalies),
                    'anomaly_percentage' => $results['advanced_models']['anomaly_detection']['anomaly_percentage'] ?? 0
                ]
            ];
            
        } catch (Exception $e) {
            return [
                'status' => 'error',
                'message' => 'Failed to get anomalies: ' . $e->getMessage()
            ];
        }
    }
    
    /**
     * Get customer lifetime value predictions
     */
    public function getCLVPredictions($limit = 100) {
        try {
            $results_file = __DIR__ . '/../../../data/ml_results/advanced_ml_results.json';
            
            if (!file_exists($results_file)) {
                return [
                    'status' => 'error',
                    'message' => 'AI models not trained yet. Please run the ML pipeline first.'
                ];
            }
            
            $results = json_decode(file_get_contents($results_file), true);
            $clv_data = $results['advanced_models']['clv_prediction']['customer_clv_data'] ?? [];
            
            // Limit results
            $clv_data = array_slice($clv_data, 0, $limit);
            
            // Group by CLV category
            $clv_summary = [];
            foreach ($clv_data as $customer) {
                $category = $customer['clv_category'] ?? 'Unknown';
                if (!isset($clv_summary[$category])) {
                    $clv_summary[$category] = [
                        'count' => 0,
                        'avg_clv' => 0,
                        'total_clv' => 0
                    ];
                }
                $clv_summary[$category]['count']++;
                $clv_summary[$category]['total_clv'] += $customer['predicted_clv'] ?? 0;
            }
            
            // Calculate averages
            foreach ($clv_summary as $category => &$data) {
                $data['avg_clv'] = $data['total_clv'] / $data['count'];
            }
            
            return [
                'status' => 'success',
                'message' => 'CLV predictions retrieved successfully',
                'data' => [
                    'customers' => $clv_data,
                    'summary' => $clv_summary,
                    'total_customers' => count($clv_data),
                    'model_score' => $results['advanced_models']['clv_prediction']['best_model_score'] ?? 0
                ]
            ];
            
        } catch (Exception $e) {
            return [
                'status' => 'error',
                'message' => 'Failed to get CLV predictions: ' . $e->getMessage()
            ];
        }
    }
    
    /**
     * Get market basket analysis results
     */
    public function getMarketBasketAnalysis($limit = 20) {
        try {
            $results_file = __DIR__ . '/../../../data/ml_results/advanced_ml_results.json';
            
            if (!file_exists($results_file)) {
                return [
                    'status' => 'error',
                    'message' => 'AI models not trained yet. Please run the ML pipeline first.'
                ];
            }
            
            $results = json_decode(file_get_contents($results_file), true);
            $market_basket = $results['advanced_models']['market_basket_analysis'] ?? [];
            
            $top_rules = array_slice($market_basket['top_rules'] ?? [], 0, $limit);
            
            return [
                'status' => 'success',
                'message' => 'Market basket analysis retrieved successfully',
                'data' => [
                    'association_rules' => $top_rules,
                    'total_rules' => $market_basket['total_rules'] ?? 0,
                    'frequent_itemsets' => array_slice($market_basket['frequent_itemsets'] ?? [], 0, 10)
                ]
            ];
            
        } catch (Exception $e) {
            return [
                'status' => 'error',
                'message' => 'Failed to get market basket analysis: ' . $e->getMessage()
            ];
        }
    }
    
    /**
     * Get deep learning model performance
     */
    public function getDeepLearningPerformance() {
        try {
            $results_file = __DIR__ . '/../../../data/ml_results/advanced_ml_results.json';
            
            if (!file_exists($results_file)) {
                return [
                    'status' => 'error',
                    'message' => 'AI models not trained yet. Please run the ML pipeline first.'
                ];
            }
            
            $results = json_decode(file_get_contents($results_file), true);
            $deep_learning = $results['advanced_models']['deep_learning_sales'] ?? [];
            
            return [
                'status' => 'success',
                'message' => 'Deep learning performance retrieved successfully',
                'data' => [
                    'model_performance' => $deep_learning,
                    'metrics' => [
                        'mse' => $deep_learning['mse'] ?? 0,
                        'mae' => $deep_learning['mae'] ?? 0,
                        'r2' => $deep_learning['r2'] ?? 0
                    ]
                ]
            ];
            
        } catch (Exception $e) {
            return [
                'status' => 'error',
                'message' => 'Failed to get deep learning performance: ' . $e->getMessage()
            ];
        }
    }
    
    /**
     * Get AI capabilities summary
     */
    public function getAICapabilities() {
        try {
            $insights_file = __DIR__ . '/../../../data/ml_results/ai_insights_report.json';
            
            if (!file_exists($insights_file)) {
                return [
                    'status' => 'error',
                    'message' => 'AI insights not generated yet. Please run the ML pipeline first.'
                ];
            }
            
            $insights = json_decode(file_get_contents($insights_file), true);
            
            return [
                'status' => 'success',
                'message' => 'AI capabilities retrieved successfully',
                'data' => [
                    'capabilities' => $insights['ai_capabilities_demonstrated'] ?? [],
                    'business_recommendations' => $insights['business_recommendations'] ?? [],
                    'summary' => $insights['ai_insights_summary'] ?? []
                ]
            ];
            
        } catch (Exception $e) {
            return [
                'status' => 'error',
                'message' => 'Failed to get AI capabilities: ' . $e->getMessage()
            ];
        }
    }
}

// Initialize API
$db = getDB()->getConnection();
$api = new AIPredictionsAPI($db);

// Handle requests
$method = $_SERVER['REQUEST_METHOD'];
$action = $_GET['action'] ?? '';

if ($method === 'OPTIONS') {
    http_response_code(200);
    exit();
}

try {
    switch ($action) {
        case 'summary':
            $response = $api->getAISummary();
            break;
            
        case 'recommendations':
            $customer_id = $_GET['customer_id'] ?? '';
            if (empty($customer_id)) {
                $response = ['status' => 'error', 'message' => 'Customer ID is required'];
            } else {
                $response = $api->getRecommendations($customer_id);
            }
            break;
            
        case 'anomalies':
            $limit = intval($_GET['limit'] ?? 50);
            $response = $api->getAnomalies($limit);
            break;
            
        case 'clv':
            $limit = intval($_GET['limit'] ?? 100);
            $response = $api->getCLVPredictions($limit);
            break;
            
        case 'market_basket':
            $limit = intval($_GET['limit'] ?? 20);
            $response = $api->getMarketBasketAnalysis($limit);
            break;
            
        case 'deep_learning':
            $response = $api->getDeepLearningPerformance();
            break;
            
        case 'capabilities':
            $response = $api->getAICapabilities();
            break;
            
        default:
            $response = [
                'status' => 'error',
                'message' => 'Invalid action. Available actions: summary, recommendations, anomalies, clv, market_basket, deep_learning, capabilities'
            ];
    }
    
    echo json_encode($response, JSON_PRETTY_PRINT);
    
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'status' => 'error',
        'message' => 'Internal server error: ' . $e->getMessage()
    ], JSON_PRETTY_PRINT);
}
?>
