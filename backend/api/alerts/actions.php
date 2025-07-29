<?php
/**
 * Alert Actions API Endpoint
 * Handles alert actions: acknowledge, dismiss, resolve
 */

// Set CORS headers
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Handle preflight requests
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

// Only allow POST
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method not allowed']);
    exit();
}

require_once __DIR__ . '/../../middleware/AuthMiddleware.php';
require_once __DIR__ . '/../../../config/database.php';
AuthMiddleware::check();

try {
    $input = json_decode(file_get_contents('php://input'), true);
    
    if (!$input) {
        throw new Exception('Invalid JSON input');
    }
    
    $alertId = $input['alert_id'] ?? null;
    $action = $input['action'] ?? null;
    $userId = $input['user_id'] ?? 'system'; // Default to system if not provided
    
    if (!$alertId || !$action) {
        throw new Exception('Missing required parameters: alert_id and action');
    }
    
    $db = getDB();
    
    // Validate action
    $validActions = ['acknowledge', 'dismiss', 'resolve'];
    if (!in_array($action, $validActions)) {
        throw new Exception('Invalid action. Must be one of: ' . implode(', ', $validActions));
    }
    
    // Check if alert exists
    $checkSQL = "SELECT id, status FROM alerts WHERE id = ?";
    $alert = $db->fetchOne($checkSQL, [$alertId]);
    
    if (!$alert) {
        throw new Exception('Alert not found');
    }
    
    // Update alert based on action
    $updateSQL = "";
    $params = [];
    
    switch ($action) {
        case 'acknowledge':
            $updateSQL = "UPDATE alerts SET 
                status = 'Acknowledged',
                acknowledged_at = NOW(),
                acknowledged_by = ?,
                updated_at = NOW()
                WHERE id = ?";
            $params = [$userId, $alertId];
            break;
            
        case 'dismiss':
            $updateSQL = "UPDATE alerts SET 
                status = 'Dismissed',
                dismissed_at = NOW(),
                dismissed_by = ?,
                updated_at = NOW()
                WHERE id = ?";
            $params = [$userId, $alertId];
            break;
            
        case 'resolve':
            $updateSQL = "UPDATE alerts SET 
                status = 'Resolved',
                resolved_at = NOW(),
                resolved_by = ?,
                updated_at = NOW()
                WHERE id = ?";
            $params = [$userId, $alertId];
            break;
    }
    
    $result = $db->query($updateSQL, $params);
    
    if (!$result) {
        throw new Exception('Failed to update alert');
    }
    
    // Get updated alert
    $getAlertSQL = "SELECT * FROM alerts WHERE id = ?";
    $updatedAlert = $db->fetchOne($getAlertSQL, [$alertId]);
    
    // Log the action
    $logSQL = "INSERT INTO alert_logs (alert_id, action, user_id, timestamp) VALUES (?, ?, ?, NOW())";
    $db->query($logSQL, [$alertId, $action, $userId]);
    
    echo json_encode([
        'success' => true,
        'data' => [
            'alert' => $updatedAlert,
            'action' => $action,
            'message' => "Alert successfully {$action}d"
        ],
        'metadata' => [
            'timestamp' => date('Y-m-d H:i:s'),
            'user_id' => $userId
        ]
    ]);
    
} catch (Exception $e) {
    http_response_code(400);
    error_log('Alert Actions API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => $e->getMessage()
    ]);
}
?> 