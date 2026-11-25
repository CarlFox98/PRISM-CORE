// Kindling scene test.
//
// Builds prism-kindling the way a deploy does, renders every scene in a real
// browser and checks the things that broke (or nearly broke) while the set
// was being made, none of which a file-level check can see:
//
//   1. no page errors, and nothing the set ships answers 404
//   2. nothing animates inside an element that has a CSS filter. That re-runs
//      the filter every frame: a bobbing leaf inside a shadowed card cost ~9fps
//      on its own, and the paper look puts drop-shadows everywhere
//   3. frozen (?still) leaves nothing stuck at an invisible first frame
//   4. on the standby scenes nothing but scenery sits in OBS's chat column
//      (x 40-740, y 240-1040) or the Spotify slot (x 700-1220, y 925+), even
//      with a very long newest-follower name, and long names fit their cards
//   5. the wallpaper's sky change (KINDLING.rebuild) replaces the scenery
//      instead of stacking a second copy, fox included
//   6. the Blender-rendered fox is the right sprite for the sky, loads, and
//      plays (the SVG fox is only a fallback for a missing sheet)
//
//   npm i -D playwright && npx playwright install chromium
//   node scripts/test-kindling.mjs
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
catch { console.log('· kindling scene test skipped (playwright not installed)'); process.exit(0); }

const REPO = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const MIME = { '.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript',
               '.json': 'application/json', '.woff2': 'font/woff2' };
const SCENES = ['starting-soon', 'be-right-back', 'stream-ending', 'tech-difficulties',
                'webcam-frame', 'wallpaper', 'chat-preview', 'thank-you', 'gameplay'];
const STANDBY = new Set(['starting-soon', 'be-right-back', 'stream-ending', 'tech-difficulties']);
const ZONES = { 'chat column': [40, 240, 740, 1040], 'Spotify slot': [700, 925, 1220, 1080] };
const LONG = 'xX_TheVeryLongFollowerName_Xx';
// a 1x1 png, so avatar URLs resolve to a real image without the network
const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/58BAwAI/AL+hc2rNAAAAABJRU5ErkJggg==', 'base64');

const LAUNCH = { args: ['--no-sandbox'] };
if (process.env.PW_CHROMIUM) LAUNCH.executablePath = process.env.PW_CHROMIUM;

let pass = 0, fail = 0;
const ok = (c, why) => { if (c) { pass++; console.log('  ok   ' + why); }
                         else { fail++; console.log('  FAIL ' + why); } };

const out = fs.mkdtempSync(path.join(os.tmpdir(), 'prism-kindling-'));
const ROOT = path.join(out, 'prism-kindling');
execFileSync('python3', [path.join(REPO, 'scripts/build-obs-set.py'), '--set', 'prism-kindling', '--out', ROOT],
             { stdio: 'ignore' });

const srv = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\//, '');
  const f = path.join(ROOT, rel);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('nf'); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'text/plain' });
  res.end(fs.readFileSync(f));
});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${srv.address().port}/`;
const browser = await chromium.launch(LAUNCH);

async function open(scene, query = '') {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errors = [], missing = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('response', r => { if (r.status() === 404 && r.url().startsWith(BASE) && !r.url().includes('/api/')) missing.push(r.url().slice(BASE.length)); });
  await page.route('**/*', route => {
    const u = route.request().url();
    if (u.startsWith(BASE) && !u.includes('/api/')) return route.continue();
    if (u.includes('/api/')) return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
    if (u.includes('decapi.me') && u.includes('followcount')) return route.fulfill({ status: 200, body: '487' });
    if (u.includes('decapi.me') && u.includes('/game')) return route.fulfill({ status: 200, body: 'Stardew Valley' });
    if (u.includes('decapi.me')) return route.fulfill({ status: 200, body: 'https://example.test/avatar.png' });
    return route.fulfill({ status: 200, contentType: 'image/png', body: PNG });
  });
  await page.goto(BASE + scene + '.html' + query);
  await page.waitForTimeout(2600);
  return { page, errors, missing };
}

// running animations whose element sits inside a filtered ancestor
const FILTERED_MOTION = () => {
  const bad = new Set();
  for (const a of document.getAnimations()) {
    const el = a.effect && a.effect.target;
    if (!el || el.nodeType !== 1 || a.playState !== 'running') continue;
    for (let p = el.parentElement; p && p !== document.documentElement; p = p.parentElement) {
      const f = getComputedStyle(p).filter;
      if (f && f !== 'none') { bad.add(`${a.animationName || 'animation'} on .${String(el.className.baseVal ?? el.className).trim().split(/\s+/).join('.')} inside filtered .${String(p.className).trim().split(/\s+/).join('.')}`); break; }
    }
  }
  return [...bad];
};

// content (anything on the stage that is not k-* scenery) overlapping a zone
const IN_ZONES = (zones) => {
  const hits = [];
  const stage = document.querySelector('.stage'); if (!stage) return hits;
  for (const el of stage.children) {
    const cls = String(el.className);
    if (/(^|\s)k-/.test(cls) || el.classList.contains('prints') || el.id === 'backAnnouncement' || el.hidden) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height || getComputedStyle(el).display === 'none') continue;
    for (const [name, [x1, y1, x2, y2]] of Object.entries(zones)) {
      if (r.left < x2 && r.right > x1 && r.top < y2 && r.bottom > y1) hits.push(`.${cls.split(/\s+/)[0]} overlaps the ${name}`);
    }
  }
  return hits;
};

for (const scene of SCENES) {
  console.log(`\n${scene}.html`);
  const { page, errors, missing } = await open(scene, scene === 'thank-you' ? '?demo&hidebar' : '');
  ok(!errors.length, 'no page errors' + (errors.length ? ': ' + errors[0] : ''));
  ok(!missing.length, 'nothing the set ships is missing' + (missing.length ? ': ' + missing.join(', ') : ''));
  const moving = await page.evaluate(FILTERED_MOTION);
  ok(!moving.length, 'nothing animates inside a filtered element' + (moving.length ? ': ' + moving.join('; ') : ''));

  // the Blender fox: the right sprite sheet for the sky, loaded (not the SVG
  // fallback) and stepping through its frames
  const WANT_FOX = { 'starting-soon': 'fox-sit.webp', 'stream-ending': 'fox-sleep.webp', 'wallpaper': null, 'chat-preview': 'fox-sit.webp' };
  if (scene in WANT_FOX) {
    const fox = await page.evaluate(() => {
      const f = document.querySelector('.k-fox'); if (!f) return null;
      const img = f.querySelector('img');
      return { src: img ? img.currentSrc.split('/').pop() : null, ok: !!(img && img.complete && img.naturalWidth),
               flat: f.classList.contains('flat'),
               running: document.getAnimations().filter(a => f.contains(a.effect.target) && a.playState === 'running').length };
    });
    const want = WANT_FOX[scene] || ((await page.evaluate(() => document.querySelector('.stage').dataset.sky)) === 'night' ? 'fox-sit-night.webp' : 'fox-sit.webp');
    ok(fox && fox.src === want && fox.ok && !fox.flat, `the paper fox is the rendered sprite ${want}` + (fox ? ` (got ${fox.src}${fox.flat ? ', flat fallback' : ''})` : ' (no fox)'));
    ok(fox && fox.running === 2, 'and it plays (columns and rows both stepping)');
  }

  // birch bark marks stay on the trunk: the tree svg overflows (for the
  // branches), so a mark cut past the trunk's foot floated on the ground
  const stray = await page.evaluate(() => {
    let n = 0;
    for (const svg of document.querySelectorAll('.k-birch svg')) {
      const h = svg.viewBox.baseVal.height;
      for (const m of svg.querySelectorAll('.mk > *')) { const b = m.getBBox(); if (b.y + b.height > h - 13) n++; }
    }
    return n;
  });
  ok(!stray, 'no birch bark marks below the foot of a trunk' + (stray ? ` (${stray} stray)` : ''));

  // composition: the game name reads on clear sky, not on the sun's face
  if (scene === 'starting-soon') {
    const onSun = await page.evaluate(() => {
      const s = document.querySelector('.k-sun'), g = document.querySelector('.js-game');
      if (!s || !g) return 'missing';
      const c = s.getBoundingClientRect(), r = g.getBoundingClientRect();
      const cx = c.left + c.width / 2, cy = c.top + c.height / 2, rad = c.width / 2;
      const nx = Math.max(r.left, Math.min(cx, r.right)), ny = Math.max(r.top, Math.min(cy, r.bottom));
      return Math.hypot(nx - cx, ny - cy) < rad ? 'overlaps' : '';
    });
    ok(!onSun, 'the game name is clear of the sun disc' + (onSun ? ` (${onSun})` : ''));
  }
  // the sleeping fox lies beside the campfire, not on its logs
  if (scene === 'stream-ending') {
    const gap = await page.evaluate(() => {
      const f = document.querySelector('.k-fox'), l = document.querySelector('.k-fire .logs');
      return f && l ? f.getBoundingClientRect().left - l.getBoundingClientRect().right : null;
    });
    ok(gap !== null && gap >= 0, `the sleeping fox is clear of the fire (gap ${gap === null ? '?' : Math.round(gap)}px)`);
  }

  if (STANDBY.has(scene)) {
    await page.evaluate(n => {
      document.querySelectorAll('.js-latest').forEach(e => { e.textContent = n; });
      document.querySelectorAll('.js-latest-wrap').forEach(e => { e.hidden = false; });
    }, LONG);
    await page.waitForTimeout(300);
    const hits = await page.evaluate(IN_ZONES, ZONES);
    ok(!hits.length, 'content stays out of the chat column and the Spotify slot' + (hits.length ? ': ' + hits.join('; ') : ''));
    const spill = await page.evaluate(() => [...document.querySelectorAll('.js-latest')]
      .filter(e => e.offsetParent && e.scrollWidth > e.clientWidth + 1).length);
    ok(!spill, `a ${LONG.length}-character follower name fits its card`);
  }
  await page.close();

  // frozen: entrances must not hold anything at their invisible first frame
  const frozen = await open(scene, scene === 'thank-you' ? '?demo&hidebar&still' : '?still');
  const ghosts = await frozen.page.evaluate(() => [...document.querySelectorAll('.land, .socials .social-item')]
    .filter(e => e.offsetParent && parseFloat(getComputedStyle(e).opacity) < 0.5)   // stamps are .88 on purpose
    .map(e => '.' + String(e.className).trim().split(/\s+/)[0]));
  ok(!ghosts.length, 'frozen (?still) leaves nothing invisible' + (ghosts.length ? ': ' + ghosts.join(', ') : ''));
  await frozen.page.close();
}

// the wallpaper rebuilds its scenery when the sky changes: once, not twice
console.log('\nwallpaper.html sky change');
{
  const { page, errors } = await open('wallpaper', '?sky=golden');
  const before = await page.evaluate(() => document.querySelectorAll('.stage > .k-hill').length);
  const rebuilt = await page.evaluate(() => { KINDLING_SKY.apply('night'); return KINDLING.rebuild(); });
  await page.waitForTimeout(3600);
  const after = await page.evaluate(() => ({
    hills: document.querySelectorAll('.stage > .k-hill').length,
    moon: document.querySelectorAll('.stage > .k-moon').length,
    sun: document.querySelectorAll('.stage > .k-sun').length,
    ids: [...document.querySelectorAll('[id]')].map(e => e.id),
  }));
  ok(rebuilt === true, 'KINDLING.rebuild() rebuilds');
  ok(after.hills === before && before === 5, `the old ridges are removed (${before} -> ${after.hills})`);
  ok(after.moon === 1 && after.sun === 0, 'the night sky replaced the day one');
  const nightFox = await page.evaluate(() => [...document.querySelectorAll('.k-fox img')].map(i => i.currentSrc.split('/').pop()));
  ok(nightFox.length === 1 && nightFox[0] === 'fox-sit-night.webp', 'and the fox swapped to its firelit sprite (' + nightFox.join(', ') + ')');
  ok(new Set(after.ids).size === after.ids.length, 'no duplicate ids after the crossfade');
  ok(!errors.length, 'no page errors');
  await page.close();
}

// an avatar that fails to load shows the empty mat, never a broken-image icon
console.log('\nbroken avatar');
{
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.route('**/*', route => {
    const u = route.request().url();
    if (u.startsWith(BASE) && !u.includes('/api/')) return route.continue();
    if (u.includes('/api/')) return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
    if (u.includes('decapi.me') && !u.includes('followcount') && !u.includes('/game')) return route.fulfill({ status: 200, body: 'https://example.test/gone.png' });
    if (u.includes('gone.png')) return route.fulfill({ status: 404, body: '' });
    return route.fulfill({ status: 200, body: '1' });
  });
  await page.goto(BASE + 'tech-difficulties.html');
  await page.waitForTimeout(2600);
  const shown = await page.evaluate(() => [...document.querySelectorAll('img.js-avatar')]
    .filter(i => i.getAttribute('src') && !i.naturalWidth && getComputedStyle(i).visibility !== 'hidden').length);
  const failed = await page.evaluate(() => [...document.querySelectorAll('img.js-avatar')].filter(i => i.getAttribute('src') && !i.naturalWidth).length);
  ok(failed > 0, `the avatar really failed in this check (${failed})`);
  ok(!shown, 'a failed avatar is hidden, so no broken-image icon shows');
  await page.close();
}

await browser.close();
srv.close();
fs.rmSync(out, { recursive: true, force: true });
console.log(`\n${fail ? '✗' : '✓'} kindling scenes: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
