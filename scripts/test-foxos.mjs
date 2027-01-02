// FoxOS scene test.
//
// Builds prism-foxos the way a deploy does, renders every scene in a real
// browser and checks what a file-level check cannot see:
//
//   1. no page errors, nothing the set ships answers 404, and every sound a
//      scene or the chat skin names exists
//   2. nothing that moves forever animates anything but transform and
//      opacity, and nothing uses a filter or a backdrop-filter (the rules
//      that keep the set at 60 fps)
//   3. ?still leaves nothing invisible
//   4. the standby scenes keep OBS's chat column and Spotify slot clear of
//      their own content, and a very long follower name fits its card
//   5. Starting Soon: the clock shows the countdown, ticks through the last
//      ten seconds and ends on "Here we go!", with its sounds
//   6. notifications queue, and text from chat stays text
//   7. chat: the skin's sounds play for live messages, never for history,
//      not once per message when chat is busy, and not at all with ?mute
//
//   npm i -D playwright && npx playwright install chromium
//   node scripts/test-foxos.mjs
//
// Skips cleanly (exit 0) when playwright is absent, so it never blocks anyone.
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

let chromium;
try { ({ chromium } = await import('playwright')); }
catch { console.log('· FoxOS scene test skipped (playwright not installed)'); process.exit(0); }

const REPO = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const MIME = { '.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript', '.json': 'application/json',
               '.woff2': 'font/woff2', '.webp': 'image/webp', '.ogg': 'audio/ogg' };
const SCENES = ['starting-soon', 'be-right-back', 'stream-ending', 'tech-difficulties',
                'webcam-frame', 'wallpaper', 'chat-preview', 'thank-you', 'gameplay'];
const STANDBY = SCENES.slice(0, 4);
const ZONES = { 'chat column': [40, 240, 740, 1040], 'Spotify slot': [776, 944, 1188, 1056] };
const LONG = 'xX_TheVeryLongFollowerName_Xx';
const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/58BAwAI/AL+hc2rNAAAAABJRU5ErkJggg==', 'base64');

let pass = 0, fail = 0;
const ok = (c, why, more) => { if (c) pass++; else fail++; console.log((c ? '  ok   ' : '  FAIL ') + why + (!c && more ? ': ' + more : '')); };

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'prism-foxos-'));
const ROOT = path.join(tmp, 'prism-foxos');
execFileSync('python3', [path.join(REPO, 'scripts/build-obs-set.py'), '--set', 'prism-foxos', '--out', ROOT], { stdio: 'ignore' });

const CHAT = { 'chat.html': 'chat/prism-chat.html', 'prism-chat.js': 'core/prism-chat.js', 'prism-chat-base.css': 'core/prism-chat-base.css' };
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  let f;
  if (u.startsWith('/static/chat/')) f = path.join(REPO, CHAT[u.slice(13)] || 'none');
  else if (u.startsWith('/overlays/PRISM/')) f = path.join(REPO, u.slice(16));
  else f = path.join(ROOT, u.replace(/^\/overlays\/active\//, ''));
  if (!(f.startsWith(ROOT) || f.startsWith(REPO)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('nf'); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'text/plain' });
  res.end(fs.readFileSync(f));
});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${srv.address().port}`;
const browser = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {});

async function open(url, { api, clock, wait = 1800 } = {}) {
  const page = await browser.newPage({ viewport: url.includes('webcam') ? { width: 750, height: 500 } : { width: 1920, height: 1080 } });
  const errors = [], missing = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('response', r => { if (r.status() === 404 && r.url().startsWith(BASE) && !r.url().includes('/api/')) missing.push(r.url().slice(BASE.length)); });
  await page.route('**/*', route => {
    const u = route.request().url();
    if (u.includes('/api/')) return (api && api(u, route)) || route.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
    if (u.endsWith('prism-followers.json')) return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ followers: [LONG] }) });
    if (u.startsWith(BASE) || u.startsWith('data:')) return route.continue();
    if (u.includes('followcount')) return route.fulfill({ status: 200, body: '174' });
    if (u.includes('/game')) return route.fulfill({ status: 200, body: 'VRChat' });
    if (u.includes('decapi.me')) return route.fulfill({ status: 200, body: 'https://example.test/avatar.png' });
    return route.fulfill({ status: 200, contentType: 'image/png', body: PNG });
  });
  await page.addInitScript(() => {
    window.__heard = [];
    document.addEventListener('foxos:sound', e => window.__heard.push(e.detail.name));
    const A = window.Audio; window.Audio = function (src) { window.__heard.push(src.split('/').pop()); const a = new A(); a.play = () => Promise.resolve(); return a; };
  });
  if (clock) await page.clock.install();
  await page.goto(BASE + url);
  if (!clock) await page.waitForTimeout(wait);
  return { page, errors, missing, heard: () => page.evaluate(() => window.__heard) };
}

const MOVERS = () => {
  const bad = new Set(), fine = new Set(['transform', 'opacity', 'offset', 'computedOffset', 'easing', 'composite']);
  for (const a of document.getAnimations()) {
    if (!a.effect || a.effect.getTiming().iterations !== Infinity) continue;
    for (const k of a.effect.getKeyframes()) for (const p in k) if (!fine.has(p)) bad.add(`${a.animationName} moves ${p}`);
  }
  for (const el of document.querySelectorAll('*')) {
    const s = getComputedStyle(el);
    if ((s.filter && s.filter !== 'none') || (s.backdropFilter && s.backdropFilter !== 'none')) bad.add('filter on .' + el.className);
  }
  return [...bad];
};
const HIDDEN = () => [...document.querySelectorAll('.in')].filter(e => !e.hidden && getComputedStyle(e).opacity !== '1').map(e => e.className);
const IN_ZONES = zones => {
  const hits = [];
  for (const el of document.body.children) {
    if (/^(SCRIPT|STYLE)$/.test(el.tagName) || /\b(wall|dim|chat|notes|src|boot|ptr)\b/.test(el.className)) continue;
    for (const part of el.matches('.wids') ? el.children : [el]) {
      const r = part.getBoundingClientRect(); if (!r.width || !r.height) continue;
      for (const [n, [a, b, c, d]] of Object.entries(zones)) if (r.left < c && r.right > a && r.top < d && r.bottom > b) hits.push(`.${part.className} is in the ${n}`);
    }
  }
  return hits;
};

const log = {};
await Promise.all(SCENES.map(async scene => {
  const lines = log[scene] = [], say = (c, why, more) => lines.push([c, why, more]);
  const q = scene === 'thank-you' ? '?demo&hidebar' : '?';
  const a = await open(`/${scene}.html${q}&noboot&wait=0`);
  say(!a.errors.length, 'no page errors', a.errors[0]);
  say(!a.missing.length, 'nothing the set ships is missing', a.missing.join(', '));
  const moving = await a.page.evaluate(MOVERS);
  say(!moving.length, 'only transform and opacity keep moving, and nothing is filtered', moving.join('; '));
  if (STANDBY.includes(scene)) {
    const hits = await a.page.evaluate(IN_ZONES, ZONES);
    say(!hits.length, 'the chat column and the Spotify slot are clear', hits.join('; '));
  }
  const spill = await a.page.evaluate(() => [...document.querySelectorAll('[data-fit]')].filter(e => e.offsetParent && e.scrollWidth > e.clientWidth).map(e => e.textContent));
  say(!spill.length, 'long names fit', spill.join(', '));
  const named = await a.page.evaluate(() => (document.body.getAttribute('data-sfx') || '').split(/\s+/).filter(Boolean));
  const gone = named.filter(n => !fs.existsSync(path.join(ROOT, `sfx-${n}.ogg`)));
  say(!gone.length, 'its sounds exist', gone.join(', '));
  await a.page.close();
  const s = await open(`/${scene}.html${q}&still`, { wait: 700 });
  const dark = await s.page.evaluate(HIDDEN);
  say(!dark.length, 'frozen, nothing is left invisible', dark.join(', '));
  say(!(await s.page.evaluate(() => document.getAnimations().filter(x => x.playState === 'running').length)), 'frozen, nothing moves');
  await s.page.close();
}));
for (const scene of SCENES) { console.log(`\n${scene}.html`); log[scene].forEach(l => ok(...l)); }

console.log('\nevery sound played by name ships');
{
  const src = fs.readdirSync(ROOT).filter(f => /\.(html|js)$/.test(f)).map(f => fs.readFileSync(path.join(ROOT, f), 'utf8')).join('\n');
  const names = new Set([...src.matchAll(/(?:\.play|\bplay)\('([a-z]+)'/g), ...src.matchAll(/sound:'([a-z]+)'/g)].map(m => m[1]));
  const gone = [...names].filter(n => !fs.existsSync(path.join(ROOT, `sfx-${n}.ogg`)));
  ok(names.size > 5 && !gone.length, `${names.size} sounds`, gone.join(', '));
}

console.log('\nthe countdown');
{
  const { page, heard, errors } = await open('/starting-soon.html?timer=1&wait=0', { clock: true });
  await page.clock.runFor(1500);
  ok(await page.locator('.boot svg').count() === 1, 'the start-up screen shows first');
  await page.clock.runFor(3000);
  ok(await page.locator('.boot').count() === 0, 'and gets out of the way');
  const face = () => page.evaluate(() => [...document.querySelectorAll('.dg')].map(d => d.lastChild.lastChild.textContent).join(''));
  const hidden = () => page.evaluate(() => document.getElementById('cd').textContent);
  ok(await face() === await hidden(), 'the clock shows the countdown', `${await face()} / ${await hidden()}`);
  await page.clock.runFor(56000);
  const h = await heard();
  ok(h[0] === 'boot', 'it starts with the start-up sound', h[0]);
  ok(h.filter(n => n === 'tick').length === 10, 'ten ticks for the last ten seconds', String(h.filter(n => n === 'tick').length));
  ok(h.filter(n => n === 'live').length === 1 && await page.locator('#go.show').count() === 1, 'then "Here we go!", once');
  ok(!errors.length, 'no errors on the way', errors[0]);
  await page.close();
}

console.log('\nnotifications');
{
  const { page, heard } = await open('/be-right-back.html?wait=0', { clock: true });
  await page.clock.runFor(500);
  await page.evaluate(() => { FOXOS.notify({ title: '<img src=x onerror=window.__xss=1>', text: '<b>hi</b>' }); FOXOS.notify({ title: 'two' }); });
  await page.clock.runFor(1000);
  ok(await page.locator('.note').count() === 1, 'one at a time');
  ok(await page.evaluate(() => !document.querySelector('.note img') && !window.__xss && document.querySelector('.note b').textContent.startsWith('<img')), 'markup in a name stays text');
  await page.clock.runFor(6500);
  ok(await page.evaluate(() => document.querySelector('.note b')?.textContent === 'two'), 'the next one follows');
  ok((await heard()).filter(n => n === 'notify').length === 2, 'a sound each');
  await page.close();
}

console.log('\nchat sounds');
{
  const msg = (id, kind = 'msg') => ({ v: 1, kind, id, user: { id: 'u' + id, name: 'Fox' + id, login: 'fox' + id }, fragments: [{ type: 'text', text: 'hi' }], event: kind === 'event' ? { type: 'sub', text: 'subscribed' } : undefined });
  const feed = () => { let step = 0; return (u, r) => {
    const send = o => (r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(o) }), true);
    if (u.includes('backfill')) return send({ messages: [msg('a'), msg('b')], last_id: 5 });
    if (u.includes('effects/chat')) { step++; if (step === 1) return send({ last_id: 9, events: ['c', 'd', 'e'].map(i => ({ data: msg(i) })) }); if (step === 2) return send({ last_id: 10, events: [{ data: msg('f', 'event') }] }); return true; }
    return false; }; };
  const a = await open('/static/chat/chat.html', { api: feed(), wait: 1500 });
  const h = await a.heard();
  ok(!a.errors.length, 'no page errors', a.errors[0]);
  ok(await a.page.locator('.pc-item').count() === 6, 'history and live messages are on screen', String(await a.page.locator('.pc-item').count()));
  ok(h.join() === 'sfx-msg.ogg,sfx-msg.ogg', 'three quick messages make one pop, an event always makes one, history is silent', h.join());
  await a.page.close();
  const m = await open('/static/chat/chat.html?mute', { api: feed(), wait: 1200 });
  ok(!(await m.heard()).length, '?mute is silent');
  await m.page.close();
}

await browser.close(); srv.close(); fs.rmSync(tmp, { recursive: true });
console.log(`\n${fail ? '✗' : '✓'} FoxOS: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
