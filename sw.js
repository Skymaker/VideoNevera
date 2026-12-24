// Guarda una copia de la app para que abra sin conexión. Con red manda siempre la versión publicada.
const COPIA = 'videonevera-1';
const ARCHIVOS = ['./', 'manifest.webmanifest', 'iconos/icono-192.png', 'iconos/icono-512.png', 'iconos/apple-touch-icon.png'];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(COPIA).then(c => c.addAll(ARCHIVOS)));
});
self.addEventListener('activate', e => e.waitUntil((async () => {
  // Otras páginas del mismo dominio comparten este almacén: solo se tocan las copias propias
  for (const n of await caches.keys()) if (n.startsWith('videonevera-') && n !== COPIA) await caches.delete(n);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  const { request } = e;
  if (request.method !== 'GET' || !request.url.startsWith(self.registration.scope)) return;
  e.respondWith((async () => {
    const copia = await caches.open(COPIA);
    try {
      const r = await fetch(request);
      if (r.ok && r.status === 200) e.waitUntil(copia.put(request, r.clone()).catch(() => {}));
      return r;
    } catch (fallo) {
      const guardada = await copia.match(request, { ignoreSearch: true }) || request.mode === 'navigate' && await copia.match('./');
      if (guardada) return guardada;
      throw fallo;
    }
  })());
});
