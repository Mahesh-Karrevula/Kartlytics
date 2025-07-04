<?php
/**
 * Advanced E-Commerce Analytics Platform - Startup Check
 * This script checks system requirements and provides setup information
 */

echo "<!DOCTYPE html>
<html lang='en'>
<head>
    <meta charset='UTF-8'>
    <meta name='viewport' content='width=device-width, initial-scale=1.0'>
    <title>System Check - Advanced E-Commerce Analytics</title>
    <link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
    <style>
        body { background: #f8f9fa; }
        .check-card { background: white; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .status-ok { color: #28a745; }
        .status-error { color: #dc3545; }
        .status-warning { color: #ffc107; }
    </style>
</head>
<body>
    <div class='container mt-5'>
        <div class='row justify-content-center'>
            <div class='col-lg-8'>
                <div class='check-card p-4'>
                    <h2 class='text-center mb-4'>🔍 System Check</h2>";

// Check PHP version
$phpVersion = phpversion();
$phpOk = version_compare($phpVersion, '7.4.0', '>=');
echo "<div class='mb-3'>
    <strong>PHP Version:</strong> 
    <span class='" . ($phpOk ? 'status-ok' : 'status-error') . "'>
        {$phpVersion} " . ($phpOk ? '✅' : '❌') . "
    </span>
</div>";

// Check required extensions
$requiredExtensions = ['pdo', 'pdo_mysql', 'json', 'curl'];
echo "<div class='mb-3'>
    <strong>Required Extensions:</strong><br>";
foreach ($requiredExtensions as $ext) {
    $loaded = extension_loaded($ext);
    echo "<span class='" . ($loaded ? 'status-ok' : 'status-error') . "'>
        {$ext}: " . ($loaded ? '✅' : '❌') . "
    </span><br>";
}
echo "</div>";

// Check database connection
echo "<div class='mb-3'>
    <strong>Database Connection:</strong> ";
try {
    require_once 'config/database.php';
    $db = getDB();
    $db->query("SELECT 1");
    echo "<span class='status-ok'>✅ Connected</span>";
} catch (Exception $e) {
    echo "<span class='status-error'>❌ Error: " . htmlspecialchars($e->getMessage()) . "</span>";
}
echo "</div>";

// Check if database has data
echo "<div class='mb-3'>
    <strong>Database Tables:</strong> ";
try {
    $tables = $db->fetchAll("SHOW TABLES");
    echo "<span class='status-ok'>✅ Found " . count($tables) . " tables</span>";
} catch (Exception $e) {
    echo "<span class='status-error'>❌ Error checking tables</span>";
}
echo "</div>";

// Check file permissions
$writableDirs = ['config', 'data', 'logs'];
echo "<div class='mb-3'>
    <strong>Directory Permissions:</strong><br>";
foreach ($writableDirs as $dir) {
    if (is_dir($dir)) {
        $writable = is_writable($dir);
        echo "<span class='" . ($writable ? 'status-ok' : 'status-warning') . "'>
            {$dir}: " . ($writable ? '✅' : '⚠️') . "
        </span><br>";
    }
}
echo "</div>";

// Provide next steps
echo "<div class='alert alert-info mt-4'>
    <h5>🚀 Next Steps:</h5>
    <ol>
        <li>If all checks pass, visit: <a href='index.php' class='alert-link'>Main Dashboard</a></li>
        <li>Or go directly to: <a href='frontend/' class='alert-link'>Frontend Dashboard</a></li>
        <li>Test API: <a href='backend/api/stats/summary.php' class='alert-link'>API Endpoint</a></li>
        <li>Check database: <a href='test_connection.php' class='alert-link'>Database Test</a></li>
    </ol>
</div>";

echo "<div class='alert alert-success mt-3'>
    <h5>📊 Project URLs:</h5>
    <ul class='mb-0'>
        <li><strong>Main Entry:</strong> <code>http://localhost/AdvancedEcomAnalytics/</code></li>
        <li><strong>Dashboard:</strong> <code>http://localhost/AdvancedEcomAnalytics/frontend/</code></li>
        <li><strong>API Base:</strong> <code>http://localhost/AdvancedEcomAnalytics/backend/api/</code></li>
    </ul>
</div>";

echo "</div></div></div>
    <script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>
</body>
</html>";
?> 