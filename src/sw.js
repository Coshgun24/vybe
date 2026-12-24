// İnternet olmayanda da açılsın: səhifə əvvəl şəbəkədən, alınmasa yaddaşdan
const C = 'vybe-__VERSION__', F = ['/', '/logo.webp', '/zxing.min.js', '/manifest.webmanifest', '/icon-192.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(C).then(c => c.addAll(F)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== C && x !== 'vybe-data').map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/video/')) return;
  if (e.request.mode === 'navigate') e.respondWith(fetch(e.request).catch(() => caches.match('/')));
  else e.respondWith(caches.match(e.request).then(r => r || fetch(e.request)));
});
