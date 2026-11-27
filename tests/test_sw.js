// node tests/test_sw.js - runs sw.js against stand-ins for the phone's storage and network.
const fs = require('fs');
const path = require('path');
const assert = require('assert');
const repo = path.join(__dirname, '..');
const BASE = 'https://x.github.io/rome-guide/';

let online = true, fetched = [];
const net = async (req) => {
  const url = new URL(typeof req === 'string' ? req : req.url, BASE).href;
  if (!online) throw new TypeError('offline');
  fetched.push(url);
  return new Response('net:' + url, { status: 200 });
};
const stores = new Map();
const key = (r) => new URL(typeof r === 'string' ? r : r.url, BASE).href;
function cache(name) {
  if (!stores.has(name)) stores.set(name, new Map());
  const m = stores.get(name);
  return {
    async put(r, res) { m.set(key(r), res); },
    async match(r, o) { const k = key(r); let v = m.get(k); if (!v && o && o.ignoreSearch) v = m.get(k.split('?')[0]); return v && v.clone(); },
    async addAll(list) { for (const r of list) await this.put(r, await net(r)); },
  };
}
const handlers = {};
const self = { addEventListener: (n, f) => { handlers[n] = f; }, skipWaiting: async () => {}, clients: { claim: async () => {} }, registration: { scope: BASE } };
const caches = { open: async (n) => cache(n), keys: async () => [...stores.keys()], delete: async (n) => stores.delete(n) };
class Req extends Request { constructor(u, o) { super(new URL(u, BASE).href, o); } }
new Function('self', 'caches', 'fetch', 'Request', fs.readFileSync(path.join(repo, 'sw.js'), 'utf8'))(self, caches, net, Req);

const life = async (name) => { let p; handlers[name]({ waitUntil: (x) => { p = x; } }); await p; };
const get = async (url, headers) => {
  let p;
  handlers.fetch({ request: new Request(new URL(url, BASE).href, { headers }), respondWith: (x) => { p = x; }, waitUntil: () => {} });
  return p;
};
let passed = 0;
const ok = (name, cond) => { assert.ok(cond, name); console.log('PASS ' + name); passed++; };

(async () => {
  await life('install');
  await life('activate');
  const data = JSON.parse(fs.readFileSync(path.join(repo, 'data.json'), 'utf8'));
  // what the Download button stores
  const content = cache('guide-content');
  const audio = data.places[0].sections[0].audio.en;
  const bytes = fs.readFileSync(path.join(repo, audio.split('?')[0]));
  for (const f of data.files) await content.put(f.url, new Response(fs.readFileSync(path.join(repo, f.url.split('?')[0])), { headers: { 'Content-Type': 'audio/mpeg' } }));
  online = false;
  ok('offline: the page opens', (await get('./')).status === 200);
  ok('offline: the list of places loads', (await get('data.json')).status === 200);
  ok('offline: a photo comes from the phone', (await get(data.places[0].image)).status === 200);
  const whole = await get(audio);
  ok('offline: a whole recording comes from the phone', whole.status === 200 && (await whole.arrayBuffer()).byteLength === bytes.length);
  const first = await get(audio, { range: 'bytes=0-1' });
  ok('offline: iPhone first probe gets 206 with 2 bytes', first.status === 206 && first.headers.get('content-range') === `bytes 0-1/${bytes.length}` && (await first.arrayBuffer()).byteLength === 2);
  const mid = await get(audio, { range: 'bytes=100-199' });
  ok('offline: a middle piece is the right bytes', Buffer.from(await mid.arrayBuffer()).equals(bytes.subarray(100, 200)));
  const tail = await get(audio, { range: 'bytes=200-' });
  ok('offline: an open-ended piece runs to the end', (await tail.arrayBuffer()).byteLength === bytes.length - 200);
  ok('offline: an impossible piece is refused', (await get(audio, { range: `bytes=${bytes.length}-` })).status === 416);
  online = true; fetched = [];
  await get(audio);
  ok('online: a saved recording is not fetched again', fetched.length === 0);
  await get('audio/new/thing.en.mp3?v=1');
  ok('online: something not saved comes from the internet', fetched.length === 1);
  ok('both cities have places', data.cities.length === 2 && data.cities.every((c) => data.places.some((p) => p.city === c.id)) && data.places.every((p) => data.cities.some((c) => c.id === p.city)));
  for (const p of data.places) for (const s of p.sections) for (const u of [s.image, s.audio.en, s.audio.es]) assert.ok(fs.existsSync(path.join(repo, u.split('?')[0])), u);
  ok('every photo and recording named by the page exists', true);
  console.log(passed + ' checks passed');
})().catch((e) => { console.error('FAIL', e.message); process.exit(1); });
