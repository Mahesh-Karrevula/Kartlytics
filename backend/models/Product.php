<?php
class Product {
    public function fetchTopProducts() {
        require_once __DIR__ . '/../../config/database.php';
        $db = getDB();
        $sql = "
            SELECT 
                p.product_name,
                pc.category_name,
                psc.subcategory_name,
                SUM(oi.sales) as total_sales,
                SUM(oi.profit) as total_profit,
                COUNT(DISTINCT o.order_id) as order_count,
                SUM(oi.quantity) as total_quantity,
                ROUND((SUM(oi.profit) / SUM(oi.sales)) * 100, 2) as profit_margin
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            JOIN product_categories pc ON p.category_id = pc.category_id
            JOIN product_subcategories psc ON p.subcategory_id = psc.subcategory_id
            JOIN orders o ON oi.order_id = o.order_id
            GROUP BY p.product_id, p.product_name, pc.category_name, psc.subcategory_name
            ORDER BY total_sales DESC
            LIMIT 10
        ";
        return $db->fetchAll($sql);
    }
}
