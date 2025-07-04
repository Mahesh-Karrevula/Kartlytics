<?php
/**
 * Database Configuration Example
 * 
 * Copy this file to database.php and update with your actual database credentials
 * 
 * Role B: Backend API Development
 */

// =====================================================
// DATABASE CONFIGURATION
// =====================================================

// Database connection settings
define('DB_HOST', 'localhost');           // Database host
define('DB_NAME', 'ecommerce_analytics'); // Database name
define('DB_USER', 'root');                // Database username
define('DB_PASS', '');                    // Database password
define('DB_CHARSET', 'utf8mb4');          // Character set
define('DB_PORT', 3306);                  // Database port

// =====================================================
// CONNECTION CLASS
// =====================================================

class Database {
    private static $instance = null;
    private $connection;
    
    private function __construct() {
        try {
            $dsn = "mysql:host=" . DB_HOST . ";dbname=" . DB_NAME . ";charset=" . DB_CHARSET . ";port=" . DB_PORT;
            $this->connection = new PDO($dsn, DB_USER, DB_PASS, [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_EMULATE_PREPARES => false,
            ]);
            
            // Set timezone
            $this->connection->exec("SET time_zone = '+00:00'");
            
        } catch (PDOException $e) {
            error_log("Database connection failed: " . $e->getMessage());
            throw new Exception("Database connection failed");
        }
    }
    
    public static function getInstance() {
        if (self::$instance === null) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    public function getConnection() {
        return $this->connection;
    }
    
    public function query($sql, $params = []) {
        try {
            $stmt = $this->connection->prepare($sql);
            $stmt->execute($params);
            return $stmt;
        } catch (PDOException $e) {
            error_log("Query failed: " . $e->getMessage());
            throw new Exception("Database query failed");
        }
    }
    
    public function fetchAll($sql, $params = []) {
        $stmt = $this->query($sql, $params);
        return $stmt->fetchAll();
    }
    
    public function fetchOne($sql, $params = []) {
        $stmt = $this->query($sql, $params);
        return $stmt->fetch();
    }
    
    public function insert($table, $data) {
        $columns = implode(', ', array_keys($data));
        $placeholders = ':' . implode(', :', array_keys($data));
        
        $sql = "INSERT INTO {$table} ({$columns}) VALUES ({$placeholders})";
        $this->query($sql, $data);
        
        return $this->connection->lastInsertId();
    }
    
    public function update($table, $data, $where, $whereParams = []) {
        $setClause = [];
        foreach (array_keys($data) as $column) {
            $setClause[] = "{$column} = :{$column}";
        }
        $setClause = implode(', ', $setClause);
        
        $sql = "UPDATE {$table} SET {$setClause} WHERE {$where}";
        $params = array_merge($data, $whereParams);
        
        $stmt = $this->query($sql, $params);
        return $stmt->rowCount();
    }
    
    public function delete($table, $where, $params = []) {
        $sql = "DELETE FROM {$table} WHERE {$where}";
        $stmt = $this->query($sql, $params);
        return $stmt->rowCount();
    }
}

// =====================================================
// HELPER FUNCTIONS
// =====================================================

/**
 * Get database connection
 */
function getDB() {
    return Database::getInstance();
}

/**
 * Execute a query and return all results
 */
function dbQuery($sql, $params = []) {
    $db = getDB();
    return $db->fetchAll($sql, $params);
}

/**
 * Execute a query and return single result
 */
function dbQueryOne($sql, $params = []) {
    $db = getDB();
    return $db->fetchOne($sql, $params);
}

/**
 * Insert data into table
 */
function dbInsert($table, $data) {
    $db = getDB();
    return $db->insert($table, $data);
}

/**
 * Update data in table
 */
function dbUpdate($table, $data, $where, $whereParams = []) {
    $db = getDB();
    return $db->update($table, $data, $where, $whereParams);
}

/**
 * Delete data from table
 */
function dbDelete($table, $where, $params = []) {
    $db = getDB();
    return $db->delete($table, $where, $params);
}

// =====================================================
// ERROR HANDLING
// =====================================================

/**
 * Handle database errors
 */
function handleDBError($e) {
    error_log("Database Error: " . $e->getMessage());
    
    // In production, don't expose database details
    if (defined('DEBUG_MODE') && DEBUG_MODE) {
        return [
            'error' => true,
            'message' => $e->getMessage(),
            'code' => $e->getCode()
        ];
    } else {
        return [
            'error' => true,
            'message' => 'Database operation failed',
            'code' => 500
        ];
    }
}

// =====================================================
// VALIDATION FUNCTIONS
// =====================================================

/**
 * Validate database connection
 */
function validateDBConnection() {
    try {
        $db = getDB();
        $db->query("SELECT 1");
        return true;
    } catch (Exception $e) {
        return false;
    }
}

/**
 * Sanitize input for database queries
 */
function sanitizeInput($input) {
    if (is_array($input)) {
        return array_map('sanitizeInput', $input);
    }
    return htmlspecialchars(trim($input), ENT_QUOTES, 'UTF-8');
}

/**
 * Validate required fields
 */
function validateRequiredFields($data, $required) {
    $missing = [];
    foreach ($required as $field) {
        if (!isset($data[$field]) || empty($data[$field])) {
            $missing[] = $field;
        }
    }
    return $missing;
}

// =====================================================
// USAGE EXAMPLE
// =====================================================

/*
// Example usage in API files:

require_once '../config/database.php';

try {
    // Get all customers
    $customers = dbQuery("SELECT * FROM customers LIMIT 10");
    
    // Get single customer
    $customer = dbQueryOne("SELECT * FROM customers WHERE customer_id = ?", ['CG-12520']);
    
    // Insert new customer
    $customerData = [
        'customer_id' => 'NEW-001',
        'customer_name' => 'John Doe',
        'segment_id' => 1,
        'city_id' => 1
    ];
    $newId = dbInsert('customers', $customerData);
    
    // Update customer
    $updateData = ['customer_name' => 'Jane Doe'];
    $affected = dbUpdate('customers', $updateData, 'customer_id = ?', ['NEW-001']);
    
    // Delete customer
    $deleted = dbDelete('customers', 'customer_id = ?', ['NEW-001']);
    
} catch (Exception $e) {
    $error = handleDBError($e);
    // Handle error appropriately
}
*/

// =====================================================
// CONFIGURATION VALIDATION
// =====================================================

// Validate configuration on load
if (!defined('DB_HOST') || !defined('DB_NAME') || !defined('DB_USER')) {
    die("Database configuration is incomplete. Please check your database.php file.");
}

// Test connection if in debug mode
if (defined('DEBUG_MODE') && DEBUG_MODE) {
    if (!validateDBConnection()) {
        error_log("Warning: Database connection test failed");
    }
} 