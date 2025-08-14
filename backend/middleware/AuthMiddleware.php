<?php
class AuthMiddleware {
    private static function getApiKey() {
        $envKey = getenv('API_KEY');
        return $envKey !== false ? $envKey : 'testkey';
    }

    public static function check() {
        if ($_SERVER['SERVER_NAME'] === 'localhost') {
            return;
        }

        $headers = getallheaders();
        $apiKey = self::getApiKey();

        if (!isset($headers['X-API-KEY']) || $headers['X-API-KEY'] !== $apiKey) {
            http_response_code(401);
            echo json_encode(['success' => false, 'error' => 'Unauthorized']);
            exit();
        }
    }
}
