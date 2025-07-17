<?php
/**
 * Main Entry Point - Advanced E-Commerce Analytics Platform
 * Redirects to the frontend dashboard
 */

// Check if database connection is working
require_once 'config/database.php';

try {
    $db = getDB();
    $db->query("SELECT 1");
    $dbStatus = "✅ Connected";
} catch (Exception $e) {
    $dbStatus = "❌ Error: " . $e->getMessage();
}
?>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Advanced E-Commerce Analytics Platform</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        body {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .welcome-card {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            backdrop-filter: blur(10px);
        }
        .feature-icon {
            font-size: 2.5rem;
            margin-bottom: 1rem;
        }
        .btn-custom {
            background: linear-gradient(45deg, #667eea, #764ba2);
            border: none;
            border-radius: 25px;
            padding: 12px 30px;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        .btn-custom:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        }
    </style>
</head>
<body>
    <div class="container-fluid min-vh-100 d-flex align-items-center justify-content-center">
        <div class="row justify-content-center">
            <div class="col-lg-8">
                <div class="welcome-card p-5 text-center">
                    <div class="mb-4">
                        <i class="fas fa-chart-line text-primary feature-icon"></i>
                        <h1 class="display-4 fw-bold text-primary mb-3">Advanced E-Commerce Analytics</h1>
                        <p class="lead text-muted">Comprehensive analytics platform for business intelligence and predictive insights</p>
                    </div>

                    <div class="row mb-4">
                        <div class="col-md-3 mb-3">
                            <i class="fas fa-database text-info feature-icon"></i>
                            <h5>Database Status</h5>
                            <p class="small"><?php echo $dbStatus; ?></p>
                        </div>
                        <div class="col-md-3 mb-3">
                            <i class="fas fa-chart-bar text-success feature-icon"></i>
                            <h5>Analytics</h5>
                            <p class="small">Real-time insights</p>
                        </div>
                        <div class="col-md-3 mb-3">
                            <i class="fas fa-brain text-warning feature-icon"></i>
                            <h5>ML Models</h5>
                            <p class="small">Predictive analytics</p>
                        </div>
                        <div class="col-md-3 mb-3">
                            <i class="fas fa-users text-danger feature-icon"></i>
                            <h5>Team Ready</h5>
                            <p class="small">Role-based access</p>
                        </div>
                    </div>

                    <div class="d-grid gap-3 d-md-flex justify-content-md-center">
                        <a href="frontend/index.html" class="btn btn-custom btn-lg text-white">
                            <i class="fas fa-tachometer-alt me-2"></i>Launch Dashboard
                        </a>
                    </div>

                    <div class="mt-4">
                        <small class="text-muted">
                            <i class="fas fa-info-circle me-1"></i>
                            Built with PHP, MySQL, Bootstrap & Machine Learning
                        </small>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html> 