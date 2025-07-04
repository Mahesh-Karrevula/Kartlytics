-- =====================================================
-- Data Migration Script for Superstore Dataset
-- =====================================================
-- This script provides sample INSERT statements to populate
-- the database with data based on the superstore.csv structure
-- =====================================================

USE ecommerce_analytics;

-- =====================================================
-- 1. POPULATE DIMENSION TABLES WITH SAMPLE DATA
-- =====================================================

-- Insert Ship Modes (from superstore data)
INSERT INTO ship_modes (ship_mode_name) VALUES 
('Second Class'),
('Standard Class'),
('First Class'),
('Same Day')
ON DUPLICATE KEY UPDATE ship_mode_name = VALUES(ship_mode_name);

-- Insert Customer Segments (from superstore data)
INSERT INTO customer_segments (segment_name) VALUES 
('Consumer'),
('Corporate'),
('Home Office')
ON DUPLICATE KEY UPDATE segment_name = VALUES(segment_name);

-- Insert Countries (from superstore data)
INSERT INTO countries (country_name) VALUES 
('United States')
ON DUPLICATE KEY UPDATE country_name = VALUES(country_name);

-- Insert Regions (from superstore data)
INSERT INTO regions (region_name) VALUES 
('South'),
('West'),
('Central'),
('East')
ON DUPLICATE KEY UPDATE region_name = VALUES(region_name);

-- Insert States (sample data from superstore)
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
('North Carolina', 1, 1)
ON DUPLICATE KEY UPDATE 
    region_id = VALUES(region_id),
    country_id = VALUES(country_id);

-- Insert Cities (sample data from superstore)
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
('Charlotte', 10, '28205')
ON DUPLICATE KEY UPDATE 
    state_id = VALUES(state_id),
    postal_code = VALUES(postal_code);

-- Insert Product Categories (from superstore data)
INSERT INTO product_categories (category_name) VALUES 
('Furniture'),
('Office Supplies'),
('Technology')
ON DUPLICATE KEY UPDATE category_name = VALUES(category_name);

-- Insert Product Sub-Categories (from superstore data)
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
('Accessories', 3)
ON DUPLICATE KEY UPDATE category_id = VALUES(category_id);

-- =====================================================
-- 2. SAMPLE DATA INSERTION FOR FACT TABLES
-- =====================================================

-- Insert Sample Customers (based on superstore data structure)
INSERT INTO customers (customer_id, customer_name, segment_id, city_id) VALUES 
('CG-12520', 'Claire Gute', 1, 1),  -- Consumer, Henderson
('DV-13045', 'Darrin Van Huff', 2, 2),  -- Corporate, Los Angeles
('SO-20335', 'Sean O\'Donnell', 1, 3),  -- Consumer, Fort Lauderdale
('BH-11710', 'Brosina Hoffman', 1, 2),  -- Consumer, Los Angeles
('AA-10315', 'Andrew Allen', 2, 4)  -- Corporate, New York
ON DUPLICATE KEY UPDATE 
    customer_name = VALUES(customer_name),
    segment_id = VALUES(segment_id),
    city_id = VALUES(city_id);

-- Insert Sample Products (based on superstore data structure)
INSERT INTO products (product_id, product_name, subcategory_id) VALUES 
('FUR-BO-10001798', 'Bush Somerset Collection Bookcase', 1),
('FUR-CH-10000454', 'Hon Deluxe Fabric Upholstered Stacking Chairs, Rounded Back', 2),
('OFF-LA-10000240', 'Self-Adhesive Address Labels for Typewriters by Universal', 5),
('FUR-TA-10000577', 'Bretford CR4500 Series Slim Rectangular Table', 3),
('OFF-ST-10000760', 'Eldon Fold \'N Roll Cart System', 6)
ON DUPLICATE KEY UPDATE 
    product_name = VALUES(product_name),
    subcategory_id = VALUES(subcategory_id);

-- Insert Sample Orders (based on superstore data structure)
INSERT INTO orders (order_id, customer_id, order_date, ship_date, ship_mode_id) VALUES 
('CA-2016-152156', 'CG-12520', '2016-11-08', '2016-11-11', 1),
('CA-2016-138688', 'DV-13045', '2016-06-12', '2016-06-16', 1),
('US-2015-108966', 'SO-20335', '2015-10-11', '2015-10-18', 2),
('CA-2014-115812', 'BH-11710', '2014-06-09', '2014-06-14', 2)
ON DUPLICATE KEY UPDATE 
    customer_id = VALUES(customer_id),
    order_date = VALUES(order_date),
    ship_date = VALUES(ship_date),
    ship_mode_id = VALUES(ship_mode_id);

-- Insert Sample Order Items (based on superstore data structure)
INSERT INTO order_items (order_id, product_id, sales, quantity, discount, profit) VALUES 
('CA-2016-152156', 'FUR-BO-10001798', 261.96, 2, 0.00, 41.91),
('CA-2016-152156', 'FUR-CH-10000454', 731.94, 3, 0.00, 219.58),
('CA-2016-138688', 'OFF-LA-10000240', 14.62, 2, 0.00, 6.87),
('US-2015-108966', 'FUR-TA-10000577', 957.58, 5, 0.45, -383.03),
('US-2015-108966', 'OFF-ST-10000760', 22.37, 2, 0.20, 2.52);

-- =====================================================
-- 3. SAMPLE ANALYTICS DATA
-- =====================================================

-- Insert Sample Sales Analytics Summary
INSERT INTO sales_analytics_summary (date_key, category_id, region_id, segment_id, total_sales, total_quantity, total_profit, avg_discount, order_count, customer_count) VALUES 
('2016-11-08', 1, 1, 1, 993.90, 5, 261.49, 0.00, 1, 1),
('2016-06-12', 2, 2, 2, 14.62, 2, 6.87, 0.00, 1, 1),
('2015-10-11', 1, 1, 1, 979.95, 7, -380.51, 0.33, 1, 1)
ON DUPLICATE KEY UPDATE 
    total_sales = total_sales + VALUES(total_sales),
    total_quantity = total_quantity + VALUES(total_quantity),
    total_profit = total_profit + VALUES(total_profit),
    order_count = order_count + VALUES(order_count),
    updated_at = CURRENT_TIMESTAMP;

-- Insert Sample ML Predictions
INSERT INTO ml_predictions (prediction_date, category_id, region_id, predicted_sales, confidence_score, model_version) VALUES 
('2024-01-15', 1, 1, 1250.00, 0.85, 'v1.0'),
('2024-01-15', 2, 2, 850.00, 0.78, 'v1.0'),
('2024-01-15', 3, 3, 1100.00, 0.92, 'v1.0');

-- =====================================================
-- 4. VERIFICATION QUERIES
-- =====================================================

-- Verify data insertion
SELECT 'Dimension Tables' as table_type, COUNT(*) as record_count FROM ship_modes
UNION ALL
SELECT 'Customer Segments', COUNT(*) FROM customer_segments
UNION ALL
SELECT 'Countries', COUNT(*) FROM countries
UNION ALL
SELECT 'Regions', COUNT(*) FROM regions
UNION ALL
SELECT 'States', COUNT(*) FROM states
UNION ALL
SELECT 'Cities', COUNT(*) FROM cities
UNION ALL
SELECT 'Product Categories', COUNT(*) FROM product_categories
UNION ALL
SELECT 'Product Subcategories', COUNT(*) FROM product_subcategories;

SELECT 'Fact Tables' as table_type, COUNT(*) as record_count FROM customers
UNION ALL
SELECT 'Products', COUNT(*) FROM products
UNION ALL
SELECT 'Orders', COUNT(*) FROM orders
UNION ALL
SELECT 'Order Items', COUNT(*) FROM order_items;

SELECT 'Analytics Tables' as table_type, COUNT(*) as record_count FROM sales_analytics_summary
UNION ALL
SELECT 'ML Predictions', COUNT(*) FROM ml_predictions;

-- =====================================================
-- 5. SAMPLE ANALYTICS QUERIES TO TEST THE SCHEMA
-- =====================================================

-- Test Query 1: Monthly Sales Analysis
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

-- Test Query 2: Top Products by Sales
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

-- Test Query 3: Profit by Category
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

-- Test Query 4: Orders by Region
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

-- Test Query 5: Customer Segment Analysis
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

-- =====================================================
-- 6. VIEW TESTING
-- =====================================================

-- Test the created views
SELECT * FROM v_monthly_sales LIMIT 5;
SELECT * FROM v_product_performance LIMIT 5;
SELECT * FROM v_customer_analytics LIMIT 5;

-- =====================================================
-- MIGRATION COMPLETE
-- =====================================================
-- The database is now populated with sample data
-- You can run the analytics queries to test the schema
-- For production, replace sample data with actual superstore.csv data
-- using a proper ETL process or data import tool 