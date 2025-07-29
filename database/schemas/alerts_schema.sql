-- Alerts Table Schema
-- This table stores business alerts and anomalies detected by the system

CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    type VARCHAR(100) NOT NULL COMMENT 'Type of alert (e.g., Sales Anomaly, Inventory Alert)',
    category VARCHAR(100) NOT NULL COMMENT 'Category of alert (e.g., Sales, Revenue, Inventory, Customer)',
    severity ENUM('Low', 'Medium', 'High') NOT NULL COMMENT 'Alert severity level',
    message TEXT NOT NULL COMMENT 'Short alert message',
    description TEXT COMMENT 'Detailed description of the alert',
    status ENUM('Active', 'Acknowledged', 'Resolved', 'Dismissed') DEFAULT 'Active' COMMENT 'Current status of the alert',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'When the alert was created',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'When the alert was last updated',
    acknowledged_at TIMESTAMP NULL COMMENT 'When the alert was acknowledged',
    resolved_at TIMESTAMP NULL COMMENT 'When the alert was resolved',
    dismissed_at TIMESTAMP NULL COMMENT 'When the alert was dismissed',
    acknowledged_by VARCHAR(100) NULL COMMENT 'User who acknowledged the alert',
    resolved_by VARCHAR(100) NULL COMMENT 'User who resolved the alert',
    dismissed_by VARCHAR(100) NULL COMMENT 'User who dismissed the alert',
    INDEX idx_severity (severity),
    INDEX idx_category (category),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Business alerts and anomalies table';

-- Alert Logs Table Schema
-- This table tracks all actions performed on alerts

CREATE TABLE IF NOT EXISTS alert_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    alert_id INT NOT NULL COMMENT 'Reference to the alert',
    action VARCHAR(50) NOT NULL COMMENT 'Action performed (acknowledge, dismiss, resolve)',
    user_id VARCHAR(100) NOT NULL COMMENT 'User who performed the action',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'When the action was performed',
    notes TEXT COMMENT 'Additional notes about the action',
    FOREIGN KEY (alert_id) REFERENCES alerts(id) ON DELETE CASCADE,
    INDEX idx_alert_id (alert_id),
    INDEX idx_action (action),
    INDEX idx_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Audit log for alert actions';

-- Alert Settings Table Schema
-- This table stores user preferences for alert notifications

CREATE TABLE IF NOT EXISTS alert_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL COMMENT 'User identifier',
    email_notifications BOOLEAN DEFAULT TRUE COMMENT 'Enable email notifications',
    browser_notifications BOOLEAN DEFAULT TRUE COMMENT 'Enable browser notifications',
    sms_notifications BOOLEAN DEFAULT FALSE COMMENT 'Enable SMS notifications for high priority',
    sales_drop_threshold DECIMAL(5,2) DEFAULT 15.00 COMMENT 'Sales drop threshold percentage',
    inventory_alert_level INT DEFAULT 10 COMMENT 'Inventory alert level',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY unique_user (user_id),
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='User alert notification preferences'; 