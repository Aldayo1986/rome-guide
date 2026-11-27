'use strict';
const CACHE = 'guide-content';
const T = {
  en: { home:'Where to?', play:'▶  Listen', pause:'❚❚  Pause', words:'Read the words', save:'Download for offline', saved:'Saved on this phone ✓ Works without internet', update:'Download the update', saving:'Downloading', fail:'Download failed. Check the connection and try again.', size:'MB', credits:'Photo credits', noaudio:'This recording is not saved and there is no internet.', nodata:'Open this once with internet.' },
  es: { home:'¿Adónde vamos?', play:'▶  Escuchar', pause:'❚❚  Pausa', words:'Leer el texto', save:'Descargar para usar sin internet', saved:'Guardado en el teléfono ✓ Funciona sin internet', update:'Descargar la actualización', saving:'Descargando', fail:'La descarga ha fallado. Revisa la conexión y prueba otra vez.', size:'MB', credits:'Créditos de las fotos', noaudio:'Esta grabación no está guardada y no hay internet.', nodata:'Abre esto una vez con internet.' }
};
const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
let lang = store.get('lang') || ((navigator.language || '').startsWith('es') ? 'es' : 'en');
let data = null;
const $ = (id) => document.getElementById(id);
const player = $('player');
function el(tag, props, ...kids) { const n = Object.assign(document.createElement(tag), props || {}); n.append(...kids); return n; }

function render() {
  const t = T[lang], view = $('view');
  player.pause(); player.removeAttribute('src');
  document.documentElement.lang = lang;
  document.querySelectorAll('#langs button').forEach((b) => b.classList.toggle('on', b.dataset.lang === lang));
  view.textContent = '';
  const route = location.hash.slice(2);
  const place = data.places.find((p) => p.id === route);
  const city = data.cities.find((c) => 'city/' + c.id === route);
  $('back').hidden = !route;
  $('back').href = place ? '#/city/' + place.city : '#/';
  $('title').textContent = place ? place.name[lang] : city ? city.name[lang] : route === 'credits' ? t.credits : t.home;
  window.scrollTo(0, 0);
  if (place) return renderPlace(place, view, t);
  if (route === 'credits') return view.append(...data.credits.map((c) => el('p', { className: 'credits' }, c.file.replace(/^File:/, '') + ' — ' + c.author + ' — ' + c.license + ' — ', el('a', { href: c.page, textContent: 'Wikimedia Commons' }))));
  const tile = (href, item) => el('a', { className: 'tile', href }, el('img', { src: item.image, alt: '' }), el('span', { textContent: item.name[lang] }));
  if (city) return view.append(el('div', { className: 'tiles' }, ...data.places.filter((p) => p.city === city.id).map((p) => tile('#/' + p.id, p))));
  view.append(el('div', { className: 'tiles cities' }, ...data.cities.map((c) => tile('#/city/' + c.id, c))));
  const box = el('div', { className: 'offline' });
  view.append(box, el('p', { className: 'foot' }, el('a', { href: '#/credits', textContent: t.credits })));
  offlineBox(box);
}

function renderPlace(place, view, t) {
  const buttons = [];
  const reset = () => buttons.forEach((b) => { b.textContent = t.play; });
  player.onended = reset;
  for (const s of place.sections) {
    const button = el('button', { className: 'play', textContent: t.play });
    const note = el('p');
    buttons.push(button);
    button.onclick = () => {               // sound only ever starts from this tap
      const src = s.audio[lang];
      if (player.getAttribute('src') === src && !player.paused) { player.pause(); button.textContent = t.play; return; }
      reset(); note.textContent = '';
      if (player.getAttribute('src') !== src) player.src = src;
      button.textContent = t.pause;
      player.play().catch((e) => { if (e.name !== 'AbortError') { button.textContent = t.play; note.textContent = t.noaudio; } });
    };
    view.append(el('section', { className: 'card' }, el('img', { src: s.image, alt: '', loading: 'lazy' }),
      el('div', {}, el('h2', { textContent: s.title[lang] }), button, note, el('details', {}, el('summary', { textContent: t.words }), el('p', { textContent: s.text[lang] })))));
  }
}

async function missing() {
  const cache = await caches.open(CACHE);
  const out = [];
  for (const f of data.files) if (!(await cache.match(f.url))) out.push(f);
  return out;
}

async function download(progress) {
  const cache = await caches.open(CACHE);
  const todo = await missing();
  let done = data.files.length - todo.length;
  for (const f of todo) {
    const r = await fetch(f.url, { cache: 'reload' });
    if (!r.ok) throw new Error(r.status + ' ' + f.url);
    await cache.put(f.url, r);
    progress(++done, data.files.length);
  }
  // drop recordings and photos that were replaced by newer ones
  const keep = new Set(data.files.map((f) => new URL(f.url, location.href).href));
  for (const req of await cache.keys()) if (!keep.has(req.url)) await cache.delete(req);
}

async function offlineBox(box) {
  const t = T[lang];
  if (!('caches' in window) || !('serviceWorker' in navigator)) return;
  const todo = await missing();
  box.textContent = '';
  if (!todo.length) return box.append(el('p', { className: 'ok', textContent: t.saved }));
  const mb = (todo.reduce((a, f) => a + f.size, 0) / 1e6).toFixed(1);
  const had = todo.length < data.files.length;
  const button = el('button', { textContent: (had ? t.update : t.save) + ' (' + mb + ' ' + t.size + ')' });
  button.onclick = async () => {
    button.disabled = true;
    try {
      if (navigator.storage && navigator.storage.persist) await navigator.storage.persist();
      await navigator.serviceWorker.ready;
      await download((n, all) => { button.textContent = t.saving + ' ' + n + ' / ' + all; });
      offlineBox(box);
    } catch (e) { button.disabled = false; button.textContent = t.fail; }
  };
  box.append(button);
}

document.querySelectorAll('#langs button').forEach((b) => { b.onclick = () => { lang = b.dataset.lang; store.set('lang', lang); render(); }; });
window.addEventListener('hashchange', () => data && render());
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js');
fetch('data.json').then((r) => r.json()).then((d) => { data = d; render(); }).catch(() => { $('view').textContent = T[lang].nodata; });
