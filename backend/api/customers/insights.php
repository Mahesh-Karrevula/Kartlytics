<?php
/**
 * Customer Insights API Endpoint
 * Returns comprehensive customer analytics for the dashboard
 */

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}
if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once __DIR__ . '/../../../utils/csv_utils.php';

try {
    // Read customer features data
    $csv_path = __DIR__ . '/../../../data/processed/customer_features.csv';
    $rows = readCSV($csv_path);
    
    // Read ML segmentation data if available
    $ml_segments_path = __DIR__ . '/../../../data/ml_results/customer_segments.csv';
    $ml_segments = [];
    if (file_exists($ml_segments_path)) {
        $ml_segments = readCSV($ml_segments_path);
        $ml_segments_map = [];
        foreach ($ml_segments as $row) {
            $ml_segments_map[$row['Customer ID']] = $row['Cluster'];
        }
    }

    // Total customers
    $total_customers = count($rows);

    // Calculate RFM metrics and segments
    $rfm_data = [];
    $recency_values = [];
    $frequency_values = [];
    $monetary_values = [];
    
    foreach ($rows as $row) {
        $recency = (int)$row['Recency'];
        $frequency = (int)$row['Order_Count'];
        $monetary = (float)$row['Total_Sales'];
        
        $recency_values[] = $recency;
        $frequency_values[] = $frequency;
        $monetary_values[] = $monetary;
        
        $rfm_data[] = [
            'customer_id' => $row['Customer ID'],
            'recency' => $recency,
            'frequency' => $frequency,
            'monetary' => $monetary,
            'total_profit' => (float)$row['Total_Profit'],
            'clv' => (float)$row['CLV'],
            'segment' => $row['Segment'],
            'region' => $row['Region'],
            'margin_class' => $row['Margin_Class'],
            'cluster' => isset($ml_segments_map[$row['Customer ID']]) ? $ml_segments_map[$row['Customer ID']] : null
        ];
    }

    // Calculate RFM quintiles
    sort($recency_values);
    sort($frequency_values);
    sort($monetary_values);
    
    $recency_quintiles = array_chunk($recency_values, ceil(count($recency_values) / 5));
    $frequency_quintiles = array_chunk($frequency_values, ceil(count($frequency_values) / 5));
    $monetary_quintiles = array_chunk($monetary_values, ceil(count($monetary_values) / 5));

    // Assign RFM scores and segments
    foreach ($rfm_data as &$customer) {
        // Recency score (lower is better)
        $recency_score = 1;
        for ($i = 0; $i < 5; $i++) {
            if (in_array($customer['recency'], $recency_quintiles[$i])) {
                $recency_score = 5 - $i;
                break;
            }
        }
        
        // Frequency score
        $frequency_score = 1;
        for ($i = 0; $i < 5; $i++) {
            if (in_array($customer['frequency'], $frequency_quintiles[$i])) {
                $frequency_score = $i + 1;
                break;
            }
        }
        
        // Monetary score
        $monetary_score = 1;
        for ($i = 0; $i < 5; $i++) {
            if (in_array($customer['monetary'], $monetary_quintiles[$i])) {
                $monetary_score = $i + 1;
                break;
            }
        }
        
        $customer['rfm_score'] = $recency_score . $frequency_score . $monetary_score;
        $customer['rfm_total'] = $recency_score + $frequency_score + $monetary_score;
        
        // Assign RFM segment
        if ($customer['rfm_total'] >= 13) {
            $customer['rfm_segment'] = 'Champions';
        } elseif ($customer['rfm_total'] >= 11) {
            $customer['rfm_segment'] = 'Loyal Customers';
        } elseif ($customer['rfm_total'] >= 9) {
            $customer['rfm_segment'] = 'At Risk';
        } elseif ($customer['rfm_total'] >= 7) {
            $customer['rfm_segment'] = 'Can\'t Lose';
        } else {
            $customer['rfm_segment'] = 'Lost';
        }
    }

    // Calculate churn risk (customers with high recency and low frequency)
    $churn_risk_customers = array_filter($rfm_data, function($c) {
        return $c['recency'] > 100 && $c['frequency'] < 5;
    });
    
    $churn_risk_count = count($churn_risk_customers);
    $churn_risk_percentage = round(($churn_risk_count / $total_customers) * 100, 1);

    // Top customers by sales
    usort($rfm_data, function($a, $b) { return $b['monetary'] <=> $a['monetary']; });
    $top_customers = array_slice($rfm_data, 0, 10);

    // Customer lifetime value analysis
    $clv_by_segment = [];
    $segment_clv = [];
    foreach ($rfm_data as $customer) {
        $segment = $customer['segment'];
        if (!isset($segment_clv[$segment])) {
            $segment_clv[$segment] = [];
        }
        $segment_clv[$segment][] = $customer['clv'];
    }
    
    foreach ($segment_clv as $segment => $clv_values) {
        $clv_by_segment[] = [
            'segment' => $segment,
            'avg_clv' => round(array_sum($clv_values) / count($clv_values), 2),
            'count' => count($clv_values)
        ];
    }

    // ML cluster analysis
    $cluster_analysis = [];
    $cluster_data = [];
    foreach ($rfm_data as $customer) {
        if ($customer['cluster'] !== null) {
            $cluster = $customer['cluster'];
            if (!isset($cluster_data[$cluster])) {
                $cluster_data[$cluster] = [];
            }
            $cluster_data[$cluster][] = $customer;
        }
    }
    
    foreach ($cluster_data as $cluster => $customers) {
        $avg_sales = array_sum(array_column($customers, 'monetary')) / count($customers);
        $avg_profit = array_sum(array_column($customers, 'total_profit')) / count($customers);
        $avg_recency = array_sum(array_column($customers, 'recency')) / count($customers);
        
        $cluster_analysis[] = [
            'cluster' => $cluster,
            'count' => count($customers),
            'avg_sales' => round($avg_sales, 2),
            'avg_profit' => round($avg_profit, 2),
            'avg_recency' => round($avg_recency, 0),
            'percentage' => round((count($customers) / $total_customers) * 100, 1)
        ];
    }

    // Regional distribution
    $regions = [];
    foreach ($rfm_data as $customer) {
        $region = $customer['region'];
        if (!isset($regions[$region])) {
            $regions[$region] = 0;
        }
        $regions[$region]++;
    }
    
    $region_data = [];
    foreach ($regions as $region => $count) {
        $region_data[] = [
            'region' => $region,
            'customer_count' => $count,
            'percentage' => round(($count / $total_customers) * 100, 1)
        ];
    }

    // RFM segment distribution
    $rfm_segments = [];
    foreach ($rfm_data as $customer) {
        $segment = $customer['rfm_segment'];
        if (!isset($rfm_segments[$segment])) {
            $rfm_segments[$segment] = 0;
        }
        $rfm_segments[$segment]++;
    }
    
    $rfm_segment_data = [];
    foreach ($rfm_segments as $segment => $count) {
        $rfm_segment_data[] = [
            'segment' => $segment,
            'count' => $count,
            'percentage' => round(($count / $total_customers) * 100, 1)
        ];
    }

    // Profitability analysis
    $profitable_customers = array_filter($rfm_data, function($c) { return $c['total_profit'] > 0; });
    $profitable_percentage = round((count($profitable_customers) / $total_customers) * 100, 1);

    // New vs Returning (simulate based on recency)
    $new_customers = array_filter($rfm_data, function($c) { return $c['recency'] <= 30; });
    $returning_customers = array_filter($rfm_data, function($c) { return $c['recency'] > 30; });

    // Profit by customer segment
    $profit_by_segment = [];
    foreach ($rfm_data as $customer) {
        $segment = $customer['segment'];
        if (!isset($profit_by_segment[$segment])) {
            $profit_by_segment[$segment] = 0;
        }
        $profit_by_segment[$segment] += $customer['total_profit'];
    }
    $profit_by_segment_arr = [];
    foreach ($profit_by_segment as $segment => $total_profit) {
        $profit_by_segment_arr[] = [
            'segment' => $segment,
            'total_profit' => round($total_profit, 2)
        ];
    }

    echo json_encode([
        'success' => true,
        'data' => [
            'total_customers' => $total_customers,
            'churn_risk' => [
                'count' => $churn_risk_count,
                'percentage' => $churn_risk_percentage
            ],
            'profitable_customers' => [
                'count' => count($profitable_customers),
                'percentage' => $profitable_percentage
            ],
            'new_vs_returning' => [
                'new' => count($new_customers),
                'returning' => count($returning_customers)
            ],
            'top_customers' => array_slice($top_customers, 0, 10),
            'churn_risk_customers' => array_slice($churn_risk_customers, 0, 10),
            'clv_by_segment' => $clv_by_segment,
            'cluster_analysis' => $cluster_analysis,
            'regions' => $region_data,
            'rfm_segments' => $rfm_segment_data,
            'rfm_data' => array_slice($rfm_data, 0, 50), // Limit for performance
            'profit_by_segment' => $profit_by_segment_arr
        ]
    ]);
} catch (Exception $e) {
    http_response_code(500);
    error_log('Customer Insights API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Internal server error: ' . $e->getMessage()
    ]);
} 