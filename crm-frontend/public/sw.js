/**
 * CRM系统 Service Worker (PWA)
 * 
 * 功能：
 * - 离线缓存静态资源
 * - API请求缓存策略
 * - 后台同步（离线操作）
 * - 推送通知支持
 */

const CACHE_NAME = 'crm-cache-v2.3.0';
const STATIC_CACHE_NAME = 'crm-static-v2.3.0';
const DYNAMIC_CACHE_NAME = 'crm-dynamic-v2.3.0';

// 需要预缓存的静态资源
const PRECACHE_URLS = [
    '/',
    '/index.html',
    '/offline.html',
    // CSS和JS会在构建时自动注入
];

// API请求白名单（需要网络请求的）
const NETWORK_ONLY_URLS = [
    '/api/auth/',
    '/api/upload',
];

// 可缓存的API请求模式
const CACHEABLE_API_PATTERNS = [
    '/api/customer/',
    '/api/lead/',
    '/api/opportunity/',
    '/api/dashboard/stats',
];

/**
 * 安装事件：预缓存关键资源
 */
self.addEventListener('install', event => {
    console.log('[SW] 安装Service Worker');
    
    event.waitUntil(
        caches.open(STATIC_CACHE_NAME)
            .then(cache => {
                console.log('[SW] 预缓存静态资源');
                return cache.addAll(PRECACHE_URLS);
            })
            .then(() => self.skipWaiting())
    );
});

/**
 * 激活事件：清理旧缓存
 */
self.addEventListener('activate', event => {
    console.log('[SW] 激活Service Worker');
    
    const cacheWhitelist = [STATIC_CACHE_NAME, DYNAMIC_CACHE_NAME];
    
    event.waitUntil(
        caches.keys()
            .then(cacheNames => {
                return Promise.all(
                    cacheNames.map(cacheName => {
                        if (!cacheWhitelist.includes(cacheName)) {
                            console.log('[SW] 删除旧缓存:', cacheName);
                            return caches.delete(cacheName);
                        }
                    })
                );
            })
            .then(() => self.clients.claim())
    );
});

/**
 * 请求拦截：实现缓存策略
 */
self.addEventListener('fetch', event => {
    const { request } = event;
    const url = new URL(request.url);

    // 只处理GET请求
    if (request.method !== 'GET') {
        return;
    }

    // 跨域请求直接放行
    if (url.origin !== location.origin) {
        return;
    }

    // 策略1: 网络优先（API认证等）
    if (NETWORK_ONLY_URLS.some(pattern => url.pathname.startsWith(pattern))) {
        return networkFirst(event);
    }

    // 策略2: 缓存优先（静态资源）
    if (isStaticResource(url)) {
        return cacheFirst(event);
    }

    // 策略3: 网络优先，失败返回缓存（API数据）
    if (isCacheableApi(url)) {
        return networkFirstWithCacheFallback(event);
    }

    // 默认：网络优先
    return networkFirstWithCacheFallback(event);
});

/**
 * 缓存优先策略
 */
async function cacheFirst(event) {
    const cachedResponse = await caches.match(event.request);
    
    if (cachedResponse) {
        // 返回缓存的同时在后台更新
        event.waitUntil(updateCache(event.request));
        return cachedResponse;
    }
    
    try {
        const networkResponse = await fetch(event.request);
        
        if (networkResponse.ok) {
            const cache = await caches.open(DYNAMIC_CACHE_NAME);
            cache.put(event.request, networkResponse.clone());
        }
        
        return networkResponse;
    } catch (error) {
        console.log('[SW] 网络请求失败，返回离线页面');
        return caches.match('/offline.html');
    }
}

/**
 * 网络优先策略
 */
async function networkFirst(event) {
    try {
        const networkResponse = await fetch(event.request);
        
        // 成功则更新缓存
        if (networkResponse.ok) {
            const cache = await caches.open(DYNAMIC_CACHE_NAME);
            cache.put(event.request, networkResponse.clone());
        }
        
        return networkResponse;
    } catch (error) {
        // 失败则返回缓存
        const cachedResponse = await caches.match(event.request);
        return cachedResponse || new Response('离线状态', { status: 503 });
    }
}

/**
 * 网络优先 + 缓存回退策略
 */
async function networkFirstWithCacheFallback(event) {
    try {
        const networkResponse = await fetch(event.request);
        
        if (networkResponse.ok) {
            const cache = await caches.open(DYNAMIC_CACHE_NAME);
            cache.put(event.request, networkResponse.clone());
        }
        
        return networkResponse;
    } catch (error) {
        console.log('[SW] 网络不可用，尝试从缓存读取');
        const cachedResponse = await caches.match(event.request);
        return cachedResponse || new Response(JSON.stringify({
            code: 503,
            message: '网络连接已断开，正在显示缓存数据'
        }), {
            headers: { 'Content-Type': 'application/json' }
        });
    }
}

/**
 * 更新缓存（后台静默更新）
 */
async function updateCache(request) {
    try {
        const response = await fetch(request);
        if (response.ok) {
            const cache = await caches.open(DYNAMIC_CACHE_NAME);
            cache.put(request, response);
        }
    } catch (error) {
        // 静默失败
    }
}

/**
 * 判断是否为静态资源
 */
function isStaticResource(url) {
    const staticExtensions = ['.js', '.css', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff', '.woff2'];
    return staticExtensions.some(ext => url.pathname.endsWith(ext));
}

/**
 * 判断是否为可缓存的API请求
 */
function isCacheableApi(url) {
    return CACHEABLE_API_PATTERNS.some(pattern => url.pathname.includes(pattern));
}

/**
 * 后台同步（离线时排队请求）
 */
self.addEventListener('sync', event => {
    console.log('[SW] 后台同步:', event.tag);
    
    if (event.tag === 'sync-pending-requests') {
        syncPendingRequests();
    }
});

/**
 * 同步排队的请求
 */
async function syncPendingRequests() {
    try {
        // 从IndexedDB获取离线时的请求队列
        const pendingRequests = await getPendingRequests();
        
        for (const req of pendingRequests) {
            try {
                await fetch(req.url, {
                    method: req.method,
                    headers: req.headers,
                    body: JSON.stringify(req.body),
                });
                
                // 成功后从队列移除
                await removeRequestFromQueue(req.id);
            } catch (error) {
                console.error('[SW] 同步失败:', error);
            }
        }
        
        // 通知前端同步完成
        const clients = await self.clients.matchAll();
        clients.forEach(client => client.postMessage({ type: 'SYNC_COMPLETE' }));
        
    } catch (error) {
        console.error('[SW] 同步过程出错:', error);
    }
}

/**
 * 推送消息处理
 */
self.addEventListener('push', event => {
    let data = {
        title: 'CRM系统通知',
        body: '您有新的消息',
        icon: '/icons/icon-192x192.png',
        badge: '/icons/icon-72x72.png',
        tag: 'crm-notification',
    };
    
    if (event.data) {
        try {
            data = { ...data, ...event.data.json() };
        } catch (e) {}
    }
    
    const options = {
        body: data.body,
        icon: data.icon,
        badge: data.badge,
        vibrate: [100, 50, 100],
        data: data.data || {},
        actions: [
            { action: 'view', title: '查看' },
            { action: 'dismiss', title: '关闭' },
        ],
    };
    
    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});

/**
 * 点击通知处理
 */
self.addEventListener('notificationclick', event => {
    event.notification.close();
    
    if (event.action === 'view') {
        event.waitUntil(
            clients.openWindow(event.notification.data?.url || '/')
        );
    }
});

console.log('[SW] Service Worker 已加载');
