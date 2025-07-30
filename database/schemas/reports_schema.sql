-- Reports Database Schema
-- Tables for managing report generation, scheduling, and logging

-- Report logs table to track generated reports
CREATE TABLE IF NOT EXISTS report_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    report_type VARCHAR(50) NOT NULL,
    format VARCHAR(10) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INT DEFAULT 0,
    download_url VARCHAR(500),
    preview_url VARCHAR(500),
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id INT DEFAULT 1,
    options JSON,
    INDEX idx_report_type (report_type),
    INDEX idx_generated_at (generated_at),
    INDEX idx_format (format)
);

-- Scheduled reports table
CREATE TABLE IF NOT EXISTS scheduled_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    template_id VARCHAR(50) NOT NULL,
    frequency ENUM('daily', 'weekly', 'monthly', 'quarterly') NOT NULL,
    time TIME NOT NULL,
    day_of_week VARCHAR(20) NULL,
    day_of_month INT NULL,
    email_recipients JSON NOT NULL,
    format VARCHAR(10) NOT NULL DEFAULT 'pdf',
    next_run TIMESTAMP NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_template_id (template_id),
    INDEX idx_next_run (next_run),
    INDEX idx_is_active (is_active)
);

-- Report templates table (for future extensibility)
CREATE TABLE IF NOT EXISTS report_templates (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    category VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Insert default report templates
INSERT IGNORE INTO report_templates (id, name, description, category) VALUES
('weekly_sales', 'Weekly Sales Report', 'Comprehensive weekly sales analysis with trends and insights', 'sales'),
('monthly_customer_insights', 'Monthly Customer Insights', 'Customer behavior analysis and segmentation insights', 'customers'),
('profit_summary', 'Profit Summary', 'Detailed profit analysis with margins and trends', 'finance'),
('ml_summary', 'ML Summary', 'Machine learning predictions and model performance', 'analytics');

-- Sample data for report_logs (optional - for testing)
INSERT INTO report_logs (report_type, format, file_name, file_path, file_size, download_url, generated_at) VALUES
('weekly_sales', 'pdf', 'weekly_sales_report_2024_01.pdf', '/reports/weekly_sales_report_2024_01.pdf', 2048576, '/downloads/weekly_sales_report_2024_01.pdf', DATE_SUB(NOW(), INTERVAL 2 DAY)),
('monthly_customer_insights', 'excel', 'customer_insights_2024_01.xlsx', '/reports/customer_insights_2024_01.xlsx', 1536000, '/downloads/customer_insights_2024_01.xlsx', DATE_SUB(NOW(), INTERVAL 5 DAY)),
('profit_summary', 'csv', 'profit_summary_2024_01.csv', '/reports/profit_summary_2024_01.csv', 512000, '/downloads/profit_summary_2024_01.csv', DATE_SUB(NOW(), INTERVAL 1 WEEK)),
('ml_summary', 'pdf', 'ml_summary_2024_01.pdf', '/reports/ml_summary_2024_01.pdf', 3072000, '/downloads/ml_summary_2024_01.pdf', DATE_SUB(NOW(), INTERVAL 10 DAY));

-- Sample data for scheduled_reports (optional - for testing)
INSERT INTO scheduled_reports (template_id, frequency, time, day_of_week, email_recipients, format, next_run) VALUES
('weekly_sales', 'weekly', '09:00:00', 'monday', '["admin@example.com", "sales@example.com"]', 'pdf', DATE_ADD(NOW(), INTERVAL 1 DAY)),
('monthly_customer_insights', 'monthly', '10:00:00', NULL, '["admin@example.com", "marketing@example.com"]', 'excel', DATE_ADD(NOW(), INTERVAL 15 DAY)),
('profit_summary', 'quarterly', '11:00:00', NULL, '["admin@example.com", "finance@example.com"]', 'pdf', DATE_ADD(NOW(), INTERVAL 3 MONTH)); 