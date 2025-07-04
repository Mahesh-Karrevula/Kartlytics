-- =====================================================
-- Advanced E-Commerce Analytics Platform Database Schema
-- =====================================================
-- Project: Advanced E-Commerce Analytics Platform
-- Database: MySQL
-- Purpose: Analytics platform for e-commerce tracking and analysis
-- =====================================================

-- Drop database if exists and create new one
DROP DATABASE IF EXISTS ecommerce_analytics;
CREATE DATABASE ecommerce_analytics;
USE ecommerce_analytics;

-- =====================================================
-- 1. DIMENSION TABLES (Lookup Tables)
-- =====================================================

-- Ship Modes Dimension Table
CREATE TABLE ship_modes (
    ship_mode_id INT AUTO_INCREMENT PRIMARY KEY,
    ship_mode_name VARCHAR(50) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_ship_mode_name (ship_mode_name)
);

-- Customer Segments Dimension Table
CREATE TABLE customer_segments (
    segment_id INT AUTO_INCREMENT PRIMARY KEY,
    segment_name VARCHAR(50) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_segment_name (segment_name)
);

-- Countries Dimension Table
CREATE TABLE countries (
    country_id INT AUTO_INCREMENT PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_country_name (country_name)
);

-- Regions Dimension Table
CREATE TABLE regions (
    region_id INT AUTO_INCREMENT PRIMARY KEY,
    region_name VARCHAR(50) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_region_name (region_name)
);

-- States Dimension Table
CREATE TABLE states (
    state_id INT AUTO_INCREMENT PRIMARY KEY,
    state_name VARCHAR(100) NOT NULL,
    region_id INT NOT NULL,
    country_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (region_id) REFERENCES regions(region_id) ON DELETE RESTRICT,
    FOREIGN KEY (country_id) REFERENCES countries(country_id) ON DELETE RESTRICT,
    UNIQUE KEY unique_state_region (state_name, region_id),
    INDEX idx_state_name (state_name),
    INDEX idx_region_id (region_id)
);

-- Cities Dimension Table
CREATE TABLE cities (
    city_id INT AUTO_INCREMENT PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL,
    state_id INT NOT NULL,
    postal_code VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (state_id) REFERENCES states(state_id) ON DELETE RESTRICT,
    UNIQUE KEY unique_city_state (city_name, state_id),
    INDEX idx_city_name (city_name),
    INDEX idx_state_id (state_id),
    INDEX idx_postal_code (postal_code)
);

-- Product Categories Dimension Table
CREATE TABLE product_categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category_name (category_name)
);

-- Product Sub-Categories Dimension Table
CREATE TABLE product_subcategories (
    subcategory_id INT AUTO_INCREMENT PRIMARY KEY,
    subcategory_name VARCHAR(100) NOT NULL,
    category_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES product_categories(category_id) ON DELETE RESTRICT,
    UNIQUE KEY unique_subcategory_category (subcategory_name, category_id),
    INDEX idx_subcategory_name (subcategory_name),
    INDEX idx_category_id (category_id)
);

-- =====================================================
-- 2. FACT TABLES (Main Data Tables)
-- =====================================================

-- Customers Table
CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_name VARCHAR(255) NOT NULL,
    segment_id INT NOT NULL,
    city_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (segment_id) REFERENCES customer_segments(segment_id) ON DELETE RESTRICT,
    FOREIGN KEY (city_id) REFERENCES cities(city_id) ON DELETE RESTRICT,
    INDEX idx_customer_name (customer_name),
    INDEX idx_segment_id (segment_id),
    INDEX idx_city_id (city_id)
);

-- Products Table
CREATE TABLE products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(500) NOT NULL,
    subcategory_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (subcategory_id) REFERENCES product_subcategories(subcategory_id) ON DELETE RESTRICT,
    INDEX idx_product_name (product_name),
    INDEX idx_subcategory_id (subcategory_id)
);

-- Orders Table
CREATE TABLE orders (
    order_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL,
    order_date DATE NOT NULL,
    ship_date DATE NOT NULL,
    ship_mode_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT,
    FOREIGN KEY (ship_mode_id) REFERENCES ship_modes(ship_mode_id) ON DELETE RESTRICT,
    INDEX idx_customer_id (customer_id),
    INDEX idx_order_date (order_date),
    INDEX idx_ship_date (ship_date),
    INDEX idx_ship_mode_id (ship_mode_id),
    INDEX idx_order_ship_date (order_date, ship_date)
);

-- Order Items Table (Fact Table - Normalized from Orders)
CREATE TABLE order_items (
    order_item_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    sales DECIMAL(10,2) NOT NULL,
    quantity INT NOT NULL,
    discount DECIMAL(5,4) NOT NULL DEFAULT 0.0000,
    profit DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT,
    INDEX idx_order_id (order_id),
    INDEX idx_product_id (product_id),
    INDEX idx_sales (sales),
    INDEX idx_profit (profit),
    INDEX idx_discount (discount),
    INDEX idx_order_product (order_id, product_id)
);

-- =====================================================
-- 3. ANALYTICS TABLES (For ML and Reporting)
-- =====================================================

-- Sales Analytics Summary Table (Materialized View-like)
CREATE TABLE sales_analytics_summary (
    summary_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    date_key DATE NOT NULL,
    category_id INT,
    region_id INT,
    segment_id INT,
    total_sales DECIMAL(15,2) NOT NULL DEFAULT 0,
    total_quantity INT NOT NULL DEFAULT 0,
    total_profit DECIMAL(15,2) NOT NULL DEFAULT 0,
    avg_discount DECIMAL(5,4) NOT NULL DEFAULT 0,
    order_count INT NOT NULL DEFAULT 0,
    customer_count INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES product_categories(category_id) ON DELETE SET NULL,
    FOREIGN KEY (region_id) REFERENCES regions(region_id) ON DELETE SET NULL,
    FOREIGN KEY (segment_id) REFERENCES customer_segments(segment_id) ON DELETE SET NULL,
    UNIQUE KEY unique_summary (date_key, category_id, region_id, segment_id),
    INDEX idx_date_key (date_key),
    INDEX idx_category_id (category_id),
    INDEX idx_region_id (region_id),
    INDEX idx_segment_id (segment_id)
);

-- ML Predictions Table
CREATE TABLE ml_predictions (
    prediction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    prediction_date DATE NOT NULL,
    category_id INT,
    region_id INT,
    predicted_sales DECIMAL(15,2) NOT NULL,
    confidence_score DECIMAL(5,4) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES product_categories(category_id) ON DELETE SET NULL,
    FOREIGN KEY (region_id) REFERENCES regions(region_id) ON DELETE SET NULL,
    INDEX idx_prediction_date (prediction_date),
    INDEX idx_category_id (category_id),
    INDEX idx_region_id (region_id)
);

-- =====================================================
-- 4. INSERT SAMPLE DATA INTO DIMENSION TABLES
-- =====================================================

-- Insert Ship Modes
INSERT INTO ship_modes (ship_mode_name) VALUES 
('Second Class'),
('Standard Class'),
('First Class'),
('Same Day');

-- Insert Customer Segments
INSERT INTO customer_segments (segment_name) VALUES 
('Consumer'),
('Corporate'),
('Home Office');

-- Insert Countries
INSERT INTO countries (country_name) VALUES 
('United States');

-- Insert Regions
INSERT INTO regions (region_name) VALUES 
('South'),
('West'),
('Central'),
('East');

-- Insert States (sample data)
INSERT INTO states (state_name, region_id, country_id) VALUES 
('Kentucky', 1, 1),
('California', 2, 1),
('Florida', 1, 1),
('New York', 4, 1),
('Texas', 1, 1),
('Illinois', 3, 1),
('Ohio', 3, 1),
('Pennsylvania', 4, 1),
('Michigan', 3, 1),
('North Carolina', 1, 1);

-- Insert Cities (sample data)
INSERT INTO cities (city_name, state_id, postal_code) VALUES 
('Henderson', 1, '42420'),
('Los Angeles', 2, '90036'),
('Fort Lauderdale', 3, '33311'),
('New York', 4, '10024'),
('Houston', 5, '77095'),
('Chicago', 6, '60623'),
('Columbus', 7, '43229'),
('Philadelphia', 8, '19134'),
('Detroit', 9, '48227'),
('Charlotte', 10, '28205');

-- Insert Product Categories
INSERT INTO product_categories (category_name) VALUES 
('Furniture'),
('Office Supplies'),
('Technology');

-- Insert Product Sub-Categories
INSERT INTO product_subcategories (subcategory_name, category_id) VALUES 
('Bookcases', 1),
('Chairs', 1),
('Tables', 1),
('Furnishings', 1),
('Labels', 2),
('Storage', 2),
('Art', 2),
('Binders', 2),
('Phones', 3),
('Accessories', 3);

-- =====================================================
-- 5. SAMPLE ANALYTICS QUERIES
-- =====================================================

-- Query 1: Monthly Sales Analysis
/*
SELECT 
    DATE_FORMAT(o.order_date, '%Y-%m') as month,
    SUM(oi.sales) as total_sales,
    SUM(oi.profit) as total_profit,
    COUNT(DISTINCT o.order_id) as total_orders,
    COUNT(DISTINCT o.customer_id) as unique_customers
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY month DESC;
*/

-- Query 2: Top 5 Products by Sales
/*
SELECT 
    p.product_name,
    pc.category_name,
    psc.subcategory_name,
    SUM(oi.sales) as total_sales,
    SUM(oi.profit) as total_profit,
    SUM(oi.quantity) as total_quantity
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
JOIN product_categories pc ON psc.category_id = pc.category_id
GROUP BY p.product_id, p.product_name, pc.category_name, psc.subcategory_name
ORDER BY total_sales DESC
LIMIT 5;
*/

-- Query 3: Profit by Category
/*
SELECT 
    pc.category_name,
    SUM(oi.sales) as total_sales,
    SUM(oi.profit) as total_profit,
    ROUND((SUM(oi.profit) / SUM(oi.sales)) * 100, 2) as profit_margin_percent
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
JOIN product_categories pc ON psc.category_id = pc.category_id
GROUP BY pc.category_id, pc.category_name
ORDER BY total_profit DESC;
*/

-- Query 4: Orders by Region
/*
SELECT 
    r.region_name,
    COUNT(DISTINCT o.order_id) as total_orders,
    COUNT(DISTINCT o.customer_id) as unique_customers,
    SUM(oi.sales) as total_sales,
    SUM(oi.profit) as total_profit
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN customers c ON o.customer_id = c.customer_id
JOIN cities ci ON c.city_id = ci.city_id
JOIN states s ON ci.state_id = s.state_id
JOIN regions r ON s.region_id = r.region_id
GROUP BY r.region_id, r.region_name
ORDER BY total_sales DESC;
*/

-- Query 5: Customer Segment Analysis
/*
SELECT 
    cs.segment_name,
    COUNT(DISTINCT c.customer_id) as customer_count,
    COUNT(DISTINCT o.order_id) as total_orders,
    SUM(oi.sales) as total_sales,
    SUM(oi.profit) as total_profit,
    ROUND(AVG(oi.sales), 2) as avg_order_value
FROM customers c
JOIN customer_segments cs ON c.segment_id = cs.segment_id
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY cs.segment_id, cs.segment_name
ORDER BY total_sales DESC;
*/

-- =====================================================
-- 6. PERFORMANCE OPTIMIZATION INDEXES
-- =====================================================

-- Composite indexes for better query performance
CREATE INDEX idx_orders_customer_date ON orders(customer_id, order_date);
CREATE INDEX idx_order_items_sales_profit ON order_items(sales, profit);
CREATE INDEX idx_orders_date_ship_mode ON orders(order_date, ship_mode_id);
CREATE INDEX idx_customers_segment_city ON customers(segment_id, city_id);
CREATE INDEX idx_products_category_subcategory ON products(subcategory_id);

-- =====================================================
-- 7. TRIGGERS FOR AUDIT TRAIL
-- =====================================================

DELIMITER //

-- Trigger to update sales_analytics_summary when order_items change
CREATE TRIGGER update_sales_summary_insert
AFTER INSERT ON order_items
FOR EACH ROW
BEGIN
    -- This would update the sales_analytics_summary table
    -- Implementation depends on specific business logic
    -- For now, we'll just log the change
    INSERT INTO sales_analytics_summary (
        date_key, 
        total_sales, 
        total_quantity, 
        total_profit, 
        order_count
    ) 
    SELECT 
        o.order_date,
        NEW.sales,
        NEW.quantity,
        NEW.profit,
        1
    FROM orders o 
    WHERE o.order_id = NEW.order_id
    ON DUPLICATE KEY UPDATE
        total_sales = total_sales + NEW.sales,
        total_quantity = total_quantity + NEW.quantity,
        total_profit = total_profit + NEW.profit,
        order_count = order_count + 1,
        updated_at = CURRENT_TIMESTAMP;
END//

DELIMITER ;

-- =====================================================
-- 8. VIEWS FOR COMMON ANALYTICS
-- =====================================================

-- Monthly Sales View
CREATE VIEW v_monthly_sales AS
SELECT 
    DATE_FORMAT(o.order_date, '%Y-%m') as month,
    SUM(oi.sales) as total_sales,
    SUM(oi.profit) as total_profit,
    COUNT(DISTINCT o.order_id) as total_orders,
    COUNT(DISTINCT o.customer_id) as unique_customers,
    ROUND((SUM(oi.profit) / SUM(oi.sales)) * 100, 2) as profit_margin_percent
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m');

-- Product Performance View
CREATE VIEW v_product_performance AS
SELECT 
    p.product_id,
    p.product_name,
    pc.category_name,
    psc.subcategory_name,
    SUM(oi.sales) as total_sales,
    SUM(oi.profit) as total_profit,
    SUM(oi.quantity) as total_quantity,
    COUNT(DISTINCT o.order_id) as order_count,
    ROUND((SUM(oi.profit) / SUM(oi.sales)) * 100, 2) as profit_margin_percent
FROM products p
JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
JOIN product_categories pc ON psc.category_id = pc.category_id
LEFT JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN orders o ON oi.order_id = o.order_id
GROUP BY p.product_id, p.product_name, pc.category_name, psc.subcategory_name;

-- Customer Analytics View
CREATE VIEW v_customer_analytics AS
SELECT 
    c.customer_id,
    c.customer_name,
    cs.segment_name,
    ci.city_name,
    s.state_name,
    r.region_name,
    COUNT(DISTINCT o.order_id) as total_orders,
    SUM(oi.sales) as total_sales,
    SUM(oi.profit) as total_profit,
    ROUND(AVG(oi.sales), 2) as avg_order_value,
    MAX(o.order_date) as last_order_date
FROM customers c
JOIN customer_segments cs ON c.segment_id = cs.segment_id
JOIN cities ci ON c.city_id = ci.city_id
JOIN states s ON ci.state_id = s.state_id
JOIN regions r ON s.region_id = r.region_id
LEFT JOIN orders o ON c.customer_id = o.customer_id
LEFT JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.customer_id, c.customer_name, cs.segment_name, ci.city_name, s.state_name, r.region_name;

-- =====================================================
-- SCHEMA DESIGN EXPLANATION
-- =====================================================

/*
DESIGN DECISIONS:

1. NORMALIZATION (3NF):
   - Separated orders and order_items to eliminate redundancy
   - Created dimension tables for lookup data (ship_modes, segments, etc.)
   - Used foreign keys to maintain referential integrity

2. SCALABILITY:
   - Added composite indexes for common query patterns
   - Created materialized view-like tables for analytics
   - Used appropriate data types and sizes

3. ANALYTICS READY:
   - Sales analytics summary table for pre-calculated metrics
   - ML predictions table for machine learning integration
   - Views for common analytical queries

4. AUDIT TRAIL:
   - Added created_at and updated_at timestamps
   - Triggers for maintaining summary tables
   - Proper indexing for performance

5. PERFORMANCE:
   - Strategic indexing on frequently queried columns
   - Composite indexes for multi-column queries
   - Separate fact and dimension tables

6. FLEXIBILITY:
   - Support for future ML integration
   - Extensible schema for additional analytics
   - Support for real-time dashboards
*/ 