// Linocut scene test.
//
// Serves the repo and renders every prism-linocut scene in a real browser,
// checking what a file-level check can't see:
//
//   1. no page errors, and nothing the set loads answers 404
//   2. nothing animates inside a filtered element (the set uses no filters
//      at all: everything printed is a rendered image or a mask)
//   3. ?still leaves nothing running and nothing stuck invisible: every
//      Starting Soon print shown, the fox sitting at the end of its tracks
//   4. on the standby scenes only scenery sits in the chat column, the
//      featured-viewer strip, the Spotify slot or the webcam corner, and
//      long names (follower, streamer, game) fit their cards, on-screen
//   5. Starting Soon: the prints under the chat column are there from the
//      start; the rest appear in order as the fox trots in; it ends sitting
//   6. sprites and backdrops actually load (no silent missing sheets)
//   7. Christmas / New Year's flips on the right ET date, whatever the
//      clock's own time zone; ?mode= forces it
//   8. branding: the PFP credit shows wherever the PFP does; no em dashes
//
//   npm i -D playwright && npx playwright install chromium
//   node scripts/test-linocut.mjs
//   SET_DIR=themes/x/ node scripts/test-linocut.mjs     a built set, linked into the repo
//
// Skips cleanly (exit 0) when playwright is absent, so it never blocks anyone.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

let chromium;
try { ({ chromium } = await import('playwright')); }
catch { console.log('· linocut scene test skipped (playwright not installed)'); process.exit(0); }

const REPO = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const MIME = { '.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript', '.json': 'application/json',
               '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png' };
const SCENES = ['starting-soon', 'be-right-back', 'stream-ending', 'tech-difficulties',
                'webcam-frame', 'wallpaper', 'thank-you', 'gameplay'];
const STANDBY = new Set(['starting-soon', 'be-right-back', 'stream-ending', 'tech-difficulties']);
const ZONES = { 'chat column': [40, 240, 740, 1040], 'featured strip': [40, 16, 740, 232],
                'Spotify slot': [700, 925, 1220, 1080], 'webcam corner': [1620, 880, 1920, 1080] };
const LONG = 'xX_TheVeryLongFollowerName_Xx';
const LONG_GAME = 'The Legend of Zelda: Tears of the Kingdom';
const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/58BAwAI/AL+hc2rNAAAAABJRU5ErkJggg==', 'base64');

const LAUNCH = { args: ['--no-sandbox'] };
if (process.env.PW_CHROMIUM) LAUNCH.executablePath = process.env.PW_CHROMIUM;

let pass = 0, fail = 0;
const ok = (c, why) => { if (c) { pass++; console.log('  ok   ' + why); } else { fail++; console.log('  FAIL ' + why); } };

const srv = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\//, '');
  const f = path.join(REPO, rel);
  if (!f.startsWith(REPO) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('nf'); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'text/plain' });
  res.end(fs.readFileSync(f));
});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${srv.address().port}/`;
const browser = await chromium.launch(LAUNCH);

async function open(scene, query = '', { latest = 'Pixelpaws', game = 'Stardew Valley', wait = 2600 } = {}) {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errors = [], missing = [];
  page.on('pageerror', e => errors.push(String(e)));
  // prism-engine.js probes three places for the followers list (built set,
  // scenes/, themes/); served from source, the first two miss by design
  page.on('response', r => { if (r.status() === 404 && r.url().startsWith(BASE) && !r.url().includes('/api/')
    && !(r.url().endsWith('prism-followers.json') && r.url() !== BASE + 'data/prism-followers.json')) missing.push(r.url().slice(BASE.length)); });
  await page.route('**/*', route => {
    const u = route.request().url();
    if (u.startsWith(BASE) && !u.includes('/api/')) return route.continue();
    if (u.includes('/api/')) return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
    if (u.includes('decapi.me') && u.includes('followcount')) return route.fulfill({ status: 200, body: '487' });
    if (u.includes('decapi.me') && u.includes('/game')) return route.fulfill({ status: 200, body: game });
    if (u.includes('decapi.me') && (u.includes('followage') || u.includes('latest') || u.includes('follower'))) return route.fulfill({ status: 200, body: latest });
    if (u.includes('decapi.me')) return route.fulfill({ status: 200, body: 'https://example.test/avatar.png' });
    return route.fulfill({ status: 200, contentType: 'image/png', body: PNG });
  });
  await page.goto(BASE + (process.env.SET_DIR || 'themes/linocut/') + scene + '.html' + query);
  await page.waitForTimeout(wait);
  return { page, errors, missing };
}

const FILTERED_MOTION = () => {
  const bad = new Set();
  for (const a of document.getAnimations()) {
    const el = a.effect && a.effect.target;
    if (!el || el.nodeType !== 1 || a.playState !== 'running') continue;
    for (let p = el; p && p !== document.documentElement; p = p.parentElement) {
      const f = getComputedStyle(p).filter;
      if (f && f !== 'none') { bad.add(`${a.animationName || 'animation'} inside filtered .${String(p.className).trim().split(/\s+/).join('.')}`); break; }
    }
  }
  return [...bad];
};

// content (anything on the stage that isn't l-* scenery) overlapping a zone,
// or reaching off the frame; children count (a long name can spill)
const LAYOUT = (zones) => {
  const hits = [];
  const stage = document.querySelector('.stage'); if (!stage) return hits;
  for (const el of stage.children) {
    const cls = String(el.className);
    if (/(^|\s)l-/.test(cls) || el.id === 'backAnnouncement' || el.hidden || getComputedStyle(el).display === 'none') continue;
    const boxes = [el, ...el.querySelectorAll('*')].map(e => e.getBoundingClientRect()).filter(r => r.width && r.height);
    if (!boxes.length) continue;
    const r = { left: Math.min(...boxes.map(b => b.left)), top: Math.min(...boxes.map(b => b.top)),
                right: Math.max(...boxes.map(b => b.right)), bottom: Math.max(...boxes.map(b => b.bottom)) };
    for (const [name, [x0, y0, x1, y1]] of Object.entries(zones))
      if (r.right > x0 + 1 && r.left < x1 - 1 && r.bottom > y0 + 1 && r.top < y1 - 1) hits.push(`.${cls.split(/\s+/)[0]} in the ${name}`);
    if (r.right > 1921 || r.bottom > 1081 || r.left < -1 || r.top < -1) hits.push(`.${cls.split(/\s+/)[0]} off the frame`);
  }
  return hits;
};
const OVERFLOW = () => [...document.querySelectorAll('[data-fit]')].filter(e => e.offsetParent && (e.scrollWidth > e.clientWidth + 2))
  .map(e => e.className || e.id);

for (const scene of SCENES) {
  console.log(scene);
  const { page, errors, missing } = await open(scene);
  ok(!errors.length, 'no page errors' + (errors.length ? ': ' + errors.join(' | ') : ''));
  ok(!missing.length, 'nothing 404s' + (missing.length ? ': ' + missing.join(', ') : ''));
  const filtered = await page.evaluate(FILTERED_MOTION);
  ok(!filtered.length, 'nothing animates inside a filtered element' + (filtered.length ? ': ' + filtered.join('; ') : ''));
  const filters = await page.evaluate(() => [...document.querySelectorAll('*')].filter(e => getComputedStyle(e).filter !== 'none').length);
  ok(filters === 0, 'no CSS filters anywhere');
  const blends = await page.evaluate(() => [...document.querySelectorAll('*')].filter(e => getComputedStyle(e).mixBlendMode !== 'normal').length);
  ok(blends === 0, 'no blend modes');
  const imgs = await page.evaluate(() => [...document.querySelectorAll('img')].filter(i => !i.classList.contains('js-avatar'))
    .map(i => [i.getAttribute('src'), i.complete && i.naturalWidth > 0]));
  ok(imgs.every(([, l]) => l), 'every sprite sheet loads' + (imgs.some(([, l]) => !l) ? ': ' + imgs.filter(([, l]) => !l).map(([s]) => s).join(', ') : ''));
  const bg = await page.evaluate(() => { const b = document.querySelector('.l-bg'); return b ? getComputedStyle(b).backgroundImage : null; });
  if (bg !== null) ok(/bg-[a-z]+\.webp/.test(bg), 'backdrop set: ' + bg.replace(/^.*\//, '').replace(/"\)$/, ''));
  const txt = await page.evaluate(() => document.documentElement.outerHTML);
  ok(!txt.includes('—'), 'no em dashes');
  const hasPfp = await page.evaluate(() => !!document.querySelector('.js-avatar') && !!document.querySelector('.ring'));
  if (hasPfp) ok(txt.includes('Yushy_Norev'), 'PFP carries the Yushy_Norev credit');
  if (STANDBY.has(scene)) {
    const hits = await page.evaluate(LAYOUT, ZONES);
    ok(!hits.length, 'only scenery in the reserved zones' + (hits.length ? ': ' + hits.join('; ') : ''));
  }
  await page.close();

  // frozen: nothing running, nothing stuck invisible
  const s = await open(scene, '?still', { wait: 1200 });
  const running = await s.page.evaluate(() => document.getAnimations().filter(a => a.playState === 'running').length);
  ok(running === 0, '?still: nothing running (' + running + ')');
  const ghosts = await s.page.evaluate(() => [...document.querySelectorAll('.stage > *:not(.l-prints):not(#backAnnouncement):not(.l-snow)')]
    .filter(e => !e.hidden && getComputedStyle(e).display !== 'none' && !e.classList.contains('js-latest-wrap') && !['wp-quote', 'wp-wins', 'season', 'fx'].includes(e.id) && +getComputedStyle(e).opacity < 0.5)
    .map(e => String(e.className).split(/\s+/)[0] || e.id));
  ok(!ghosts.length, '?still: nothing left invisible' + (ghosts.length ? ': ' + ghosts.join(', ') : ''));
  await s.page.close();

  if (STANDBY.has(scene)) {
    const l = await open(scene, '', { latest: LONG, game: LONG_GAME });
    await l.page.evaluate((n) => { document.querySelectorAll('.js-name').forEach(e => e.textContent = n); }, 'xXx_TheExtremelyLongFoxName_9000_xXx');
    await l.page.waitForTimeout(400);
    const hits = await l.page.evaluate(LAYOUT, ZONES);
    ok(!hits.length, 'long names and game: still clear of the zones, on the frame' + (hits.length ? ': ' + hits.join('; ') : ''));
    const over = await l.page.evaluate(OVERFLOW);
    ok(!over.length, 'long names fit their cards' + (over.length ? ': ' + over.join(', ') : ''));
    await l.page.close();
  }
}

console.log('starting-soon: the trot in');
{
  const { page } = await open('starting-soon', '', { wait: 300 });
  const built = await page.evaluate(() => !!document.querySelector('.l-fox.trot') && !!document.querySelector('.l-fox.sit') && document.querySelectorAll('.l-print').length > 0);
  ok(built, 'the trail and the trotting fox are built (needs the prints layer: rebuild with scripts/linocut-sprites.py)');
  if (built) {
  const early = await page.evaluate(() => {
    const p = [...document.querySelectorAll('.l-print')];
    return { n: p.length, shown: p.filter(e => e.classList.contains('shown')).length, firstHidden: p.findIndex(e => !e.classList.contains('shown')),
             trot: !!document.querySelector('.l-fox.trot'), sitOpacity: +getComputedStyle(document.querySelector('.l-fox.sit')).opacity };
  });
  ok(early.n > 10, `the trail has ${early.n} prints`);
  ok(early.shown > 0 && early.shown < early.n, `at the start only the prints under the chat column show (${early.shown}/${early.n})`);
  ok(early.trot && early.sitOpacity === 0, 'the fox starts trotting, not sitting');
  const order = [];
  for (let t = 0; t < 14; t++) {
    await page.waitForTimeout(500);
    order.push(await page.evaluate(() => [...document.querySelectorAll('.l-print')].map(e => e.classList.contains('shown') ? 1 : 0).join('')));
  }
  const monotone = order.every(o => /^1*0*$/.test(o));
  ok(monotone, 'prints appear in order along the trail, behind the fox');
  const end = await page.evaluate(() => ({ all: [...document.querySelectorAll('.l-print')].every(e => e.classList.contains('shown')),
    sit: +getComputedStyle(document.querySelector('.l-fox.sit')).opacity, trot: (t => t ? +getComputedStyle(t).opacity : 0)(document.querySelector('.l-fox.trot')) }));
  ok(end.all, 'every print is down by the end');
  ok(end.sit === 1 && end.trot === 0, 'and the fox is sitting where the tracks stop');
  }
  await page.close();
}

console.log('christmas / new year');
{
  const { page } = await open('starting-soon', '', { wait: 600 });
  const m = await page.evaluate(() => [
    LINOCUT.mode(new Date('2026-12-26T04:59:00Z')),   // Dec 25, 23:59 ET
    LINOCUT.mode(new Date('2026-12-26T05:00:00Z')),   // Dec 26, 00:00 ET
    LINOCUT.mode(new Date('2027-01-02T17:00:00Z')),   // Jan 2
    LINOCUT.mode(new Date('2026-12-01T17:00:00Z')),   // Dec 1
    LINOCUT.mode(new Date('2026-12-25T15:00:00+09:00')), // a UTC+9 clock reading Dec 26 morning; ET is still Dec 25
  ]);
  ok(m[0] === 'christmas', 'Dec 25 23:59 ET is Christmas');
  ok(m[1] === 'nye', 'Dec 26 00:00 ET is New Year\'s');
  ok(m[2] === 'nye', 'Jan 2 is still New Year\'s (the set is switched back by hand)');
  ok(m[3] === 'christmas', 'Dec 1 is Christmas');
  ok(m[4] === 'christmas', 'a clock in another time zone still goes by ET');
  await page.close();
  const n = await open('stream-ending', '?mode=nye', { wait: 600 });
  const title = await n.page.evaluate(() => document.querySelector('.title').textContent);
  const party = await n.page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--party').trim() === '1');
  if (party) ok(/^(See You|Happy)/.test(title), 'the New Year\'s Eve set has its own wording (' + title + ')');
  else ok(title === 'Happy New Year', '?mode=nye swaps the wording (' + title + ')');
  if (!party) {
    const o = await open('midnight', '?now=2027-01-01T02:00:00Z', { wait: 600 });
    ok(await o.page.evaluate(() => !document.querySelector('.l-midnight, .l-bit, .l-burst')), 'the midnight layer is empty outside the New Year\'s Eve set');
    await o.page.close();
  }
  if (party) {
    console.log('new year\'s eve: midnight');
    for (const scene of ['stream-ending', 'gameplay']) {
      const m = await open(scene, '?now=2027-01-01T04:59:52Z', { wait: 1200 });
      const see = () => m.page.evaluate(() => ({ slip: document.querySelector('.l-midnight .t').textContent, big: document.querySelector('.l-big.on .n')?.textContent,
        title: document.querySelector('.title')?.textContent, bursts: document.querySelectorAll('.l-burst').length, bits: document.querySelectorAll('.l-bit').length }));
      const a = await see();
      ok(/^0:00:0\d$/.test(a.slip) && +a.big <= 8 && +a.big > 0, `${scene}: counts the last ten seconds down (${a.big})`);
      await m.page.waitForTimeout(10500);
      const b = await see();
      ok(b.slip === '2027' && b.big === '2027', `${scene}: midnight turns the slip and the big number to 2027`);
      ok(b.bursts > 0 && b.bits > 60, `${scene}: fireworks and a downpour of confetti (${b.bursts}, ${b.bits})`);
      if (b.title) ok(b.title === 'HappyNew Year', `${scene}: and the words with it`);
      await m.page.waitForTimeout(19000);
      ok(!(await see()).big, `${scene}: then the big number lifts away`);
      await m.page.close();
    }
    for (const [when, seen] of [['2027-01-01T02:00:00Z', true], ['2027-01-01T05:40:00Z', false]]) {
      const o = await open('midnight', '?now=' + when, { wait: 600 });
      ok(await o.page.evaluate(() => !!document.querySelector('.l-midnight').offsetWidth) === seen, `midnight layer: ${seen ? 'counts down during the evening' : 'is gone again by 12:40 AM'}`);
      await o.page.close();
    }
    const q = await open('be-right-back', '?now=2027-01-01T04:29:00Z', { wait: 800 });
    ok(await q.page.evaluate(() => /^0:3[01]:\d\d$/.test(document.querySelector('.l-midnight .t').textContent)), '11:29 PM ET is half an hour to go');
    await q.page.close();
  }
  await n.page.close();
}

await browser.close(); srv.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
