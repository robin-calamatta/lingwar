// Lingwar service worker: install-to-home-screen, offline play, and automatic updates.
const VERSION = "20261122-031242";
const SHELL_CACHE = "lingwar-shell-" + VERSION;
const RUNTIME = "lingwar-runtime-v1";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./firebase-config.js", "./icon-192.png", "./icon-512.png", "./icon-maskable-512.png"];
const SDK = ["firebase-app.js", "firebase-auth.js", "firebase-firestore.js"].map(f => "https://www.gstatic.com/firebasejs/13.4.0/" + f);
const FONTS_CSS = "https://fonts.googleapis.com/css2?family=Bungee&family=Space+Grotesk:wght@500;700&display=swap";

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const shell = await caches.open(SHELL_CACHE);
    await shell.addAll(SHELL.map(u => new Request(u, { cache: "reload" })));
    const rt = await caches.open(RUNTIME);
    // Firebase code, fonts and project settings, so the app can also start offline. Never block install on these.
    await Promise.allSettled([...SDK, FONTS_CSS, "/__/firebase/init.json"].map(async u => {
      const r = await fetch(u, u.startsWith("http") ? { mode: "cors" } : {});
      if (r.ok) await rt.put(u, r);
    }));
    self.skipWaiting();
  })());
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k !== SHELL_CACHE && k !== RUNTIME).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

const timeout = ms => new Promise((_, rej) => setTimeout(() => rej(new Error("timeout")), ms));
async function networkFirst(req, cacheName, ms) {
  const cache = await caches.open(cacheName);
  try {
    const res = await Promise.race([fetch(req), timeout(ms)]);
    if (res && res.ok) cache.put(req, res.clone());
    return res;
  } catch (err) {
    const hit = await cache.match(req, { ignoreSearch: true });
    if (hit) return hit;
    if (req.mode === "navigate") return (await caches.match("./index.html")) || (await caches.match("./")) || Response.error();
    throw err;
  }
}
async function cacheFirst(req) {
  const cache = await caches.open(RUNTIME);
  const hit = await cache.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  if (res.ok) cache.put(req, res.clone());
  return res;
}
async function staleWhileRevalidate(req) {
  const cache = await caches.open(RUNTIME);
  const hit = await cache.match(req, { ignoreSearch: true });
  const net = fetch(req).then(res => { if (res.ok) cache.put(req, res.clone()); return res; }).catch(() => hit);
  return hit || net;
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.hostname === "www.gstatic.com" && url.pathname.startsWith("/firebasejs/")) { e.respondWith(cacheFirst(req)); return; }  // versioned, never changes
  if (url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com") { e.respondWith(staleWhileRevalidate(req)); return; }
  if (url.origin !== location.origin) return;                         // database & sign-in traffic goes straight to the network
  if (url.pathname.endsWith("/version.json")) return;                 // always live: used to detect updates
  if (url.pathname.includes("/audio/") && url.pathname.endsWith(".json")) { e.respondWith(networkFirst(req, RUNTIME, 4000)); return; }
  if (url.pathname.includes("/audio/") && url.pathname.endsWith(".mp3")) { e.respondWith(cacheFirst(req)); return; }  // recordings are named by content hash
  if (url.pathname === "/__/firebase/init.json") { e.respondWith(networkFirst(req, RUNTIME, 4000)); return; }
  if (req.mode === "navigate" || url.pathname.endsWith(".html") || url.pathname.endsWith("/")) { e.respondWith(networkFirst(req, SHELL_CACHE, 4000)); return; }
  e.respondWith(staleWhileRevalidate(req));
});

self.addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({ type: "window", includeUncontrolled: true }).then(cs => cs.length ? cs[0].focus() : clients.openWindow("./")));
});
