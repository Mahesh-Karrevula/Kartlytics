<?php
require_once '../../backend/models/Product.php';

$model = new Product();
$topProducts = $model->fetchTopProducts();
if (is_array($topProducts)) {
    echo "PASS: fetchTopProducts returns an array\n";
} else {
    echo "FAIL: fetchTopProducts does not return an array\n";
} 