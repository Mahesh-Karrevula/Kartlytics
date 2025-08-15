<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

require_once '../../config/database.php';

class CustomerRecommendationsAPI {
    private $conn;
    
    public function __construct($db) {
        $this->conn = $db;
    }
    
    /**
     * Get product recommendations for a specific customer
     */
    public function getCustomerRecommendations($customer_id) {
        try {
            $recommendations_file = '../../../data/ml_results/product_recommendations.json';
            
            if (!file_exists($recommendations_file)) {
                return [
                    'status' => 'error',
                    'message' => 'Product recommendations not available. Please run the ML pipeline first.'
                ];
            }
            
            $recommendations_data = json_decode(file_get_contents($recommendations_file), true);
            
            // Check if customer exists in personalized recommendations
            $personalized_recommendations = $recommendations_data['personalized_recommendations'] ?? [];
            
            if (isset($personalized_recommendations[$customer_id])) {
                $customer_products = $personalized_recommendations[$customer_id];
                
                // Get additional product details from database
                $product_details = $this->getProductDetails($customer_products);
                
                return [
                    'status' => 'success',
                    'message' => 'Customer recommendations retrieved successfully',
                    'data' => [
                        'customer_id' => $customer_id,
                        'recommended_products' => $customer_products,
                        'product_details' => $product_details,
                        'total_recommendations' => count($customer_products),
                        'recommendation_type' => 'Personalized ML Engine',
                        'confidence' => 0.85,
                        'model_metrics' => [
                            'total_products_analyzed' => count($recommendations_data['top_recommendations'] ?? []),
                            'algorithm' => 'Hybrid (Collaborative + Content-based + Trend Analysis)'
                        ],
                        'customer_profile' => [
                            'type' => $this->getCustomerType($customer_id),
                            'category_preference' => $this->getCustomerCategoryPreference($customer_id),
                            'purchase_history' => 'Regular buyer'
                        ]
                    ]
                ];
            } else {
                // If customer not found, return general recommendations
                $general_recommendations = $recommendations_data['top_recommendations'] ?? [];
                
                return [
                    'status' => 'success',
                    'message' => 'General recommendations for new customer',
                    'data' => [
                        'customer_id' => $customer_id,
                        'recommended_products' => array_slice($general_recommendations, 0, 5),
                        'product_details' => [],
                        'total_recommendations' => 5,
                        'recommendation_type' => 'General ML Engine',
                        'confidence' => 0.75,
                        'model_metrics' => [
                            'total_products_analyzed' => count($general_recommendations),
                            'algorithm' => 'Hybrid (Collaborative + Content-based + Trend Analysis)'
                        ],
                        'customer_profile' => [
                            'type' => 'New Customer',
                            'category_preference' => 'General',
                            'purchase_history' => 'First-time buyer'
                        ]
                    ]
                ];
            }
            
        } catch (Exception $e) {
            return [
                'status' => 'error',
                'message' => 'Failed to get customer recommendations: ' . $e->getMessage()
            ];
        }
    }
    
    /**
     * Get product details from database
     */
    private function getProductDetails($product_names) {
        try {
            $details = [];
            foreach ($product_names as $product_name) {
                $query = "SELECT Product_ID, Product_Name, Category, Sub_Category, Sales, Profit, Profit_Margin 
                         FROM superstore 
                         WHERE Product_Name = ? 
                         LIMIT 1";
                
                $stmt = $this->conn->prepare($query);
                $stmt->execute([$product_name]);
                $product = $stmt->fetch(PDO::FETCH_ASSOC);
                
                if ($product) {
                    $details[] = $product;
                }
            }
            return $details;
        } catch (Exception $e) {
            return [];
        }
    }
    
    /**
     * Determine customer type based on purchase history
     */
    private function getCustomerType($customer_id) {
        try {
            $query = "SELECT SUM(Sales) as total_sales, COUNT(*) as order_count 
                     FROM superstore 
                     WHERE Customer_Name = ?";
            
            $stmt = $this->conn->prepare($query);
            $stmt->execute([$customer_id]);
            $result = $stmt->fetch(PDO::FETCH_ASSOC);
            
            if ($result) {
                $total_sales = $result['total_sales'];
                if ($total_sales > 10000) {
                    return 'High-Value Customer';
                } elseif ($total_sales > 5000) {
                    return 'Medium-Value Customer';
                } else {
                    return 'Low-Value Customer';
                }
            }
            
            return 'New Customer';
        } catch (Exception $e) {
            return 'Unknown';
        }
    }
    
    /**
     * Get customer category preference
     */
    private function getCustomerCategoryPreference($customer_id) {
        try {
            $query = "SELECT Category, COUNT(*) as purchase_count 
                     FROM superstore 
                     WHERE Customer_Name = ? 
                     GROUP BY Category 
                     ORDER BY purchase_count DESC 
                     LIMIT 1";
            
            $stmt = $this->conn->prepare($query);
            $stmt->execute([$customer_id]);
            $result = $stmt->fetch(PDO::FETCH_ASSOC);
            
            return $result ? $result['Category'] : 'General';
        } catch (Exception $e) {
            return 'General';
        }
    }
}

// Handle the request
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $input = json_decode(file_get_contents('php://input'), true);
    
    if (!isset($input['customer_id'])) {
        http_response_code(400);
        echo json_encode([
            'status' => 'error',
            'message' => 'Customer ID is required'
        ]);
        exit;
    }
    
    $db = new Database();
    $api = new CustomerRecommendationsAPI($db->getConnection());
    
    $result = $api->getCustomerRecommendations($input['customer_id']);
    
    if ($result['status'] === 'success') {
        echo json_encode([
            'success' => true,
            'data' => $result['data']
        ]);
    } else {
        http_response_code(400);
        echo json_encode([
            'success' => false,
            'error' => $result['message']
        ]);
    }
} else {
    http_response_code(405);
    echo json_encode([
        'status' => 'error',
        'message' => 'Method not allowed'
    ]);
}
?>
