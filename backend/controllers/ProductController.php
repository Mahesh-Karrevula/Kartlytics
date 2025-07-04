<?php
class ProductController {
    public function getTopProducts() {
        require_once __DIR__ . '/../models/Product.php';
        $model = new Product();
        return $model->fetchTopProducts();
    }
} 