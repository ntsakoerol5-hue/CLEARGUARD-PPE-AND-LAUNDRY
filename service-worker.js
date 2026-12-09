const CACHE_NAME = "nqobile-lusito-pwa-v12";
const APP_SHELL = [
  "./",
  "./index.html",
  "./offline.html",
  "./manifest.webmanifest",
  "./assets/nls-pwa-icon.svg",
  "./assets/nls-product-sprite.webp",
  "./assets/nqobile-app-icon-192.png",
  "./assets/nqobile-app-icon-512.png",
  "./assets/nqobile-app-icon-maskable-512.png"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => Promise.all(APP_SHELL.map(async path => {
        try { await cache.add(path); } catch (error) {
          // A missing optional shell asset must not prevent installation.
          console.warn("NLS: unable to cache", path, error);
        }
      })))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(
      keys.filter(key => key.startsWith("nqobile-lusito-") && key !== CACHE_NAME)
          .map(key => caches.delete(key))
    )).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const request = event.request;
  const url = new URL(request.url);

  // Never intercept form submissions, payments, admin/API or third-party traffic.
  if (request.method !== "GET" || url.origin !== self.location.origin ||
      /\/api(?:\/|$)/i.test(url.pathname) ||
      /admin|checkout|payment/i.test(url.pathname)) return;

  if (request.mode === "navigate") {
    event.respondWith(
      fetch(request).then(response => {
        if (response && response.ok) {
          const copy = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(request, copy));
        }
        return response;
      }).catch(async () => (await caches.match(request)) ||
                              (await caches.match("./offline.html")))
    );
    return;
  }

  event.respondWith(
    caches.match(request).then(cached => cached || fetch(request).then(response => {
      if (response && response.ok && response.type === "basic") {
        const copy = response.clone();
        caches.open(CACHE_NAME).then(cache => cache.put(request, copy));
      }
      return response;
    }))
  );
});
