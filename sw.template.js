'use strict';
// Offline first: what is on the phone is used straight away; the internet is only asked for what is not saved.
// The page itself is refreshed quietly in the background when there is a connection, so changes show next time.
const SHELL = 'guide-shell-__VERSION__';
const CONTENT = 'guide-content';
const FILES = ['./', 'index.html', 'style.css', 'app.js', 'data.json', 'manifest.webmanifest', 'icons/icon-180.jpg', 'icons/icon-512.jpg'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(SHELL).then((c) => c.addAll(FILES.map((f) => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k.startsWith('guide-shell-') && k !== SHELL).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

// iPhone Safari asks for audio in pieces (Range). A saved recording has to be cut to the piece asked for.
async function slice(response, range) {
  const m = /^bytes=(\d*)-(\d*)$/.exec(range);
  const blob = await response.blob();
  if (!m || (!m[1] && !m[2])) return new Response(blob, { status: 200, headers: response.headers });
  const size = blob.size;
  const start = m[1] ? Number(m[1]) : Math.max(0, size - Number(m[2]));
  const end = m[1] && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  if (start >= size || start > end) return new Response(null, { status: 416, headers: { 'Content-Range': 'bytes */' + size } });
  return new Response(blob.slice(start, end + 1), { status: 206, headers: {
    'Content-Type': response.headers.get('Content-Type') || 'audio/mpeg', 'Content-Length': String(end - start + 1),
    'Content-Range': 'bytes ' + start + '-' + end + '/' + size, 'Accept-Ranges': 'bytes' } });
}

async function answer(event) {
  const request = event.request;
  const url = new URL(request.url);
  if (/\/(audio|images)\//.test(url.pathname)) {
    const saved = await (await caches.open(CONTENT)).match(request.url);
    if (!saved) return fetch(request);                      // not downloaded: from the internet
    const range = request.headers.get('range');
    return range ? slice(saved, range) : saved;
  }
  const shell = await caches.open(SHELL);
  const saved = await shell.match(request, { ignoreSearch: true });
  const fresh = fetch(request, { cache: 'no-cache' }).then(async (r) => { if (r.ok && saved) await shell.put(request, r.clone()); return r; });
  if (!saved) return fresh;
  event.waitUntil(fresh.catch(() => {}));
  return saved;
}

self.addEventListener('fetch', (event) => {
  if (event.request.method === 'GET' && event.request.url.startsWith(self.registration.scope)) event.respondWith(answer(event));
});
