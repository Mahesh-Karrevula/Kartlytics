-- ==============================================================================
-- OLIST REAL-WORLD E-COMMERCE ANALYTICS & PREDICTIVE PLATFORM SCHEMA (V3)
-- Supports Historical Olist Layer ('olist') + Pattern-Driven Live Layer ('synthetic')
-- Database: MySQL 8.0+ / MariaDB
-- ==============================================================================

CREATE DATABASE IF NOT EXISTS ecommerce_analytics CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecommerce_analytics;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS system_alerts;
DROP TABLE IF EXISTS inventory_logs;
DROP TABLE IF EXISTS product_associations;
DROP TABLE IF EXISTS customer_rfm;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS sellers;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS categories;

SET FOREIGN_KEY_CHECKS = 1;

-- 1. CATEGORIES TABLE
CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(120) NOT NULL UNIQUE,
    portuguese_name VARCHAR(120),
    slug VARCHAR(140) NOT NULL UNIQUE,
    icon VARCHAR(64) DEFAULT 'Package',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. CUSTOMERS TABLE (Keyed by Olist customer_unique_id for true repeat-purchase RFM)
CREATE TABLE customers (
    customer_id VARCHAR(64) PRIMARY KEY,
    city VARCHAR(120) NOT NULL,
    state VARCHAR(32) NOT NULL,
    zip_code_prefix VARCHAR(16),
    latitude DECIMAL(10, 6),
    longitude DECIMAL(10, 6),
    registered_at DATETIME NOT NULL,
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_cust_state (state),
    INDEX idx_cust_source (source),
    INDEX idx_cust_reg (registered_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. SELLERS TABLE
CREATE TABLE sellers (
    seller_id VARCHAR(64) PRIMARY KEY,
    city VARCHAR(120) NOT NULL,
    state VARCHAR(32) NOT NULL,
    zip_code_prefix VARCHAR(16),
    latitude DECIMAL(10, 6),
    longitude DECIMAL(10, 6),
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_seller_state (state),
    INDEX idx_seller_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. PRODUCTS & INVENTORY TABLE
CREATE TABLE products (
    product_id VARCHAR(64) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    category_id INT NOT NULL,
    sku VARCHAR(64) UNIQUE,
    price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    cost_price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    weight_g INT DEFAULT 0,
    length_cm INT DEFAULT 0,
    height_cm INT DEFAULT 0,
    width_cm INT DEFAULT 0,
    photos_qty INT DEFAULT 1,
    rating DECIMAL(3, 2) DEFAULT 4.00,
    review_count INT DEFAULT 0,
    stock_quantity INT NOT NULL DEFAULT 100,
    reorder_point INT NOT NULL DEFAULT 20,
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE CASCADE,
    INDEX idx_prod_category (category_id),
    INDEX idx_prod_stock (stock_quantity),
    INDEX idx_prod_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. ORDERS TABLE (Shifted timestamps + source flag)
CREATE TABLE orders (
    order_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(64) NOT NULL,
    order_date DATETIME NOT NULL,
    approved_at DATETIME NULL,
    delivered_carrier_date DATETIME NULL,
    delivered_customer_date DATETIME NULL,
    estimated_delivery_date DATETIME NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'delivered',
    total_amount DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    freight_total DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    total_profit DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    item_count INT NOT NULL DEFAULT 1,
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    INDEX idx_orders_customer (customer_id),
    INDEX idx_orders_date (order_date),
    INDEX idx_orders_status (status),
    INDEX idx_orders_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. ORDER ITEMS TABLE
CREATE TABLE order_items (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL,
    order_item_id INT NOT NULL DEFAULT 1,
    product_id VARCHAR(64) NOT NULL,
    seller_id VARCHAR(64) NOT NULL,
    shipping_limit_date DATETIME NULL,
    price DECIMAL(10, 2) NOT NULL,
    freight_value DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    cost_price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    profit DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (seller_id) REFERENCES sellers(seller_id) ON DELETE CASCADE,
    INDEX idx_oi_order (order_id),
    INDEX idx_oi_product (product_id),
    INDEX idx_oi_seller (seller_id),
    INDEX idx_oi_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. PAYMENTS TABLE
CREATE TABLE payments (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL,
    payment_sequential INT NOT NULL DEFAULT 1,
    payment_type VARCHAR(32) NOT NULL,
    payment_installments INT NOT NULL DEFAULT 1,
    payment_value DECIMAL(12, 2) NOT NULL,
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    INDEX idx_pay_order (order_id),
    INDEX idx_pay_type (payment_type),
    INDEX idx_pay_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. REVIEWS TABLE
CREATE TABLE reviews (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    review_id VARCHAR(64) NOT NULL,
    order_id VARCHAR(64) NOT NULL,
    review_score TINYINT NOT NULL,
    review_comment_title VARCHAR(255),
    review_comment_message TEXT,
    review_creation_date DATETIME NULL,
    review_answer_timestamp DATETIME NULL,
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    INDEX idx_rev_order (order_id),
    INDEX idx_rev_score (review_score),
    INDEX idx_rev_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9. CUSTOMER RFM & PREDICTIVE CHURN TABLE (Trained on Olist history)
CREATE TABLE customer_rfm (
    customer_id VARCHAR(64) PRIMARY KEY,
    recency_days INT NOT NULL,
    frequency INT NOT NULL,
    monetary_total DECIMAL(12, 2) NOT NULL,
    avg_order_value DECIMAL(10, 2) NOT NULL,
    r_score INT NOT NULL,
    f_score INT NOT NULL,
    m_score INT NOT NULL,
    rfm_segment VARCHAR(50) NOT NULL,
    churn_probability DECIMAL(5, 4) NOT NULL DEFAULT 0.0000,
    predicted_clv DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    risk_level ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Low',
    recommended_action VARCHAR(255),
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    INDEX idx_rfm_segment (rfm_segment),
    INDEX idx_churn_prob (churn_probability),
    INDEX idx_risk_level (risk_level),
    INDEX idx_rfm_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10. MARKET BASKET & PRODUCT ASSOCIATIONS (Mined strictly from Olist history)
CREATE TABLE product_associations (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    product_a_id VARCHAR(64) NOT NULL,
    product_b_id VARCHAR(64) NOT NULL,
    support DECIMAL(8, 6) NOT NULL,
    confidence DECIMAL(8, 5) NOT NULL,
    lift DECIMAL(10, 4) NOT NULL,
    co_occurrences INT NOT NULL DEFAULT 1,
    source ENUM('olist', 'synthetic') NOT NULL DEFAULT 'olist',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (product_a_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (product_b_id) REFERENCES products(product_id) ON DELETE CASCADE,
    UNIQUE KEY unique_prod_pair (product_a_id, product_b_id),
    INDEX idx_assoc_lift (lift)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 11. INVENTORY AUDIT LOGS
CREATE TABLE inventory_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    product_id VARCHAR(64) NOT NULL,
    change_amount INT NOT NULL,
    new_stock_level INT NOT NULL,
    reason ENUM('Order Fulfilled', 'Restock', 'Damaged', 'Returned', 'Manual Adjustment') NOT NULL,
    reference_id VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    INDEX idx_inv_product (product_id),
    INDEX idx_inv_date (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 12. SYSTEM REAL-TIME ALERTS
CREATE TABLE system_alerts (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    alert_type ENUM('Stockout Risk', 'Revenue Anomaly', 'Churn Spike', 'Conversion Drop', 'Payment Failure') NOT NULL,
    severity ENUM('Info', 'Warning', 'Critical') NOT NULL,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    entity_type VARCHAR(50),
    entity_id VARCHAR(100),
    status ENUM('Active', 'Acknowledged', 'Resolved') DEFAULT 'Active',
    next_step VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_alert_status (status),
    INDEX idx_alert_type (alert_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
