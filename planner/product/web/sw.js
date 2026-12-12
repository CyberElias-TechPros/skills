/* The shell, offline. Plans are the server's: they are never cached here, because a plan belongs to
   an account and a phone in a pocket should not hand somebody else's plan to the next person. */
const CACHE = "planner-shell-v11";
const SHELL = ["/", "/app.js", "/styles.css", "/icon.svg", "/manifest.webmanifest"];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);

  // The API is live or it is nothing. A cached plan would be a lie with a timestamp.
  if (url.pathname.startsWith("/api/")) {
    event.respondWith(fetch(request).catch(() => new Response(
      JSON.stringify({ error: "offline — the planner needs a connection to compute a plan" }),
      { status: 503, headers: { "Content-Type": "application/json" } },
    )));
    return;
  }

  event.respondWith(
    fetch(request)
      .then((response) => {
        if (response.ok && url.origin === location.origin) {
          const copy = response.clone();
          caches.open(CACHE).then((cache) => cache.put(request, copy)).catch(() => {});
        }
        return response;
      })
      .catch(async () => (await caches.match(request)) || (await caches.match("/")) || new Response(
        "<!doctype html><meta charset=utf-8><title>Offline</title><p style=\"font-family:system-ui;padding:2rem\">" +
        "You are offline. The planner needs a connection to compute a plan; open this page again when you have one.</p>",
        { headers: { "Content-Type": "text/html; charset=utf-8" } },
      )),
  );
});
