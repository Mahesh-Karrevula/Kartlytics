// Service Worker for E-Commerce Analytics Platform
const CACHE_NAME = 'ecommerce-analytics-v1.0.0';
const urlsToCache = [
    '/',
    '/frontend/index.html',
    '/frontend/css/dashboard.css',
    '/frontend/js/dashboard.js',
    '/backend/api/sales/monthly.php',
    '/backend/api/sales/by-category.php',
    '/backend/api/sales/by-region.php',
    '/backend/api/products/top.php',
    '/backend/api/stats/summary.php',
    '/backend/api/predictions/predicted-sales.php'
];

// Install event
self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => {
                console.log('Opened cache');
                return cache.addAll(urlsToCache);
            })
    );
});

// Fetch event
self.addEventListener('fetch', event => {
    event.respondWith(
        caches.match(event.request)
            .then(response => {
                // Return cached version or fetch from network
                if (response) {
                    return response;
                }
                return fetch(event.request);
            }
            )
    );
});

// Activate event
self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => {
                    if (cacheName !== CACHE_NAME) {
                        console.log('Deleting old cache:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
});

// Background sync for offline data
self.addEventListener('sync', event => {
    if (event.tag === 'background-sync') {
        event.waitUntil(doBackgroundSync());
    }
});

function doBackgroundSync() {
    // Sync data when connection is restored
    return fetch('/backend/api/stats/summary.php')
        .then(response => response.json())
        .then(data => {
            console.log('Background sync completed:', data);
        })
        .catch(error => {
            console.log('Background sync failed:', error);
        });
} 