/* Service worker: the app is the catalogue. Everything it needs is cached on install,
   and the data bundle is refreshed network-first so a new build is picked up without
   a reinstall. No third-party requests are ever cached. */
const SHELL = 'sd-shell-v2';
const ASSETS = [
  './', './index.html', './styles.css', './app.js', './core.js', './i18n.js', './lang.js',
  './manifest.webmanifest', './icons/icon.svg', './icons/icon-192.png',
  './icons/icon-512.png', './icons/maskable-512.png', './data/catalogue.json',
  // The pages a reader may want offline too: a policy that vanishes without a network is not a policy.
  './privacy/', './terms/', './refunds/', './accessibility/', './licences/',
];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(SHELL).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== SHELL).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

// The page offers a reload when a new shell is waiting; this is the handshake behind that button.
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return; // links to GitHub are not ours to cache

  if (url.pathname.endsWith('/data/catalogue.json')) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          const copy = response.clone();
          caches.open(SHELL).then((cache) => cache.put(request, copy));
          return response;
        })
        .catch(() => caches.match(request)),
    );
    return;
  }

  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request).catch(() => caches.match('./index.html')),
    );
    return;
  }

  event.respondWith(
    caches.match(request).then((cached) => cached || fetch(request).then((response) => {
      const copy = response.clone();
      caches.open(SHELL).then((cache) => cache.put(request, copy));
      return response;
    }).catch(() => cached)),
  );
});
