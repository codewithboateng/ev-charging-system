/* {% load static %} */
const CACHE_VERSION = "v1";
const STATIC_CACHE = `static-${CACHE_VERSION}`;
const STATIC_ASSETS = [
    "{% static 'manifest.webmanifest' %}",
    "{% static 'icons/icon-192.png' %}",
    "{% static 'icons/icon-512.png' %}",
    "{% static 'admin/css/dashboard.css' %}",
    "{% static 'admin/js/dashboard.js' %}",
];

self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(STATIC_CACHE).then((cache) => cache.addAll(STATIC_ASSETS))
    );
    self.skipWaiting();
});

self.addEventListener("activate", (event) => {
    event.waitUntil(
        caches
            .keys()
            .then((keys) =>
                Promise.all(
                    keys.filter((k) => k !== STATIC_CACHE).map((k) => caches.delete(k))
                )
            )
    );
    self.clients.claim();
});

self.addEventListener("fetch", (event) => {
    const req = event.request;
    const url = new URL(req.url);

    // Only handle same-origin
    if (url.origin !== location.origin) return;

    // Static files: cache-first
    if (
        req.destination === "style" ||
        req.destination === "script" ||
        req.url.includes("/static/")
    ) {
        event.respondWith(
            caches.match(req).then(
                (cached) =>
                    cached ||
                    fetch(req).then((res) => {
                        const resClone = res.clone();
                        caches.open(STATIC_CACHE).then((cache) => cache.put(req, resClone));
                        return res;
                    })
            )
        );
        return;
    }

    // Pages/API: network-first with cache fallback
    event.respondWith(
        fetch(req)
            .then((res) => {
                const resClone = res.clone();
                caches.open(STATIC_CACHE).then((cache) => cache.put(req, resClone));
                return res;
            })
            .catch(() => caches.match(req))
    );
});
