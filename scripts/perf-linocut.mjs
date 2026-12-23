// Linocut perf probe (dev tool, not part of CI), after perf-kindling.mjs.
// Serves the repo, opens each themes/<set> scene (default linocut; SET=kindling
// to compare),  lets it settle, then traces 6 s and
// reports what the page keeps doing while nothing "happens": paints per second
// (and what is painting), raster time, main-thread style and layout time, and
// composited layers. A scene that keeps restyling or repainting is costing OBS
// for nothing. Software render, so compare numbers with each other only.
//
//   node scripts/perf-linocut.mjs [scene ...] [--shots DIR]      SET=kindling to compare
//   SECS=6       how long to trace
//   CSS='...'    inject a style after load, to try a fix before making it
//   Q='?sky=x'   query string for every scene
//   ANIM=pp      pause/resume every animation first (what kindling-scene.js does)
//   DBG=1        top trace events by time;  ANIM=1 with DBG lists non-composited
// A row of all zeros means the trace came back empty: run it again.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const REPO = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const MIME = { '.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript',
               '.json': 'application/json', '.woff2': 'font/woff2', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.png': 'image/png' };
const ALL = ['starting-soon', 'be-right-back', 'stream-ending', 'tech-difficulties',
             'webcam-frame', 'wallpaper', 'thank-you', 'gameplay'];
const SET = process.env.SET || 'linocut';
const args = process.argv.slice(2);
const shotsAt = args.indexOf('--shots');
const SHOTS = shotsAt >= 0 ? args.splice(shotsAt, 2)[1] : null;
const SCENES = args.length ? args : ALL;
const SECS = +(process.env.SECS || 6);

const ROOT = REPO;
const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/58BAwAI/AL+hc2rNAAAAABJRU5ErkJggg==', 'base64');
const srv = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\//, '');
  const f = path.join(ROOT, rel);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('nf'); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'text/plain' });
  res.end(fs.readFileSync(f));
});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${srv.address().port}/`;
for (const scene of SCENES) {
  const browser = await chromium.launch({ args: ['--no-sandbox'], ...(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {}) });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.route('**/*', route => {
    const u = route.request().url();
    if (u.startsWith(BASE) && !u.includes('/api/')) return route.continue();
    if (u.includes('/api/')) return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
    if (u.includes('followcount')) return route.fulfill({ status: 200, body: '487' });
    if (u.includes('/game')) return route.fulfill({ status: 200, body: 'Stardew Valley' });
    if (u.includes('avatar') || u.includes('decapi')) return route.fulfill({ status: 200, body: 'https://example.test/avatar.png' });
    if (u.includes('example.test')) return route.fulfill({ status: 200, contentType: 'image/png', body: PNG });
    return route.fulfill({ status: 404, body: '' });
  });
  if (!fs.existsSync(path.join(REPO, 'themes', SET, scene + '.html'))) { await browser.close(); continue; }
  await page.goto(BASE + 'themes/' + SET + '/' + scene + '.html' + (process.env.Q || ''), { waitUntil: 'load' });
  if (process.env.CSS) await page.addStyleTag({ content: process.env.CSS });
  await page.waitForTimeout(3500);           // entrances finish
  if (SHOTS) { fs.mkdirSync(SHOTS, { recursive: true }); await page.screenshot({ path: path.join(SHOTS, scene + '.png') }); }
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('LayerTree.enable');
  let layers = 0;
  cdp.on('LayerTree.layerTreeDidChange', e => { if (e.layers) layers = e.layers.length; });
  const events = [];
  cdp.on('Tracing.dataCollected', e => events.push(...e.value));
  const done = new Promise(r => cdp.once('Tracing.tracingComplete', r));
  await cdp.send('Tracing.start', { transferMode: 'ReportEvents',
    traceConfig: { includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'cc', 'blink'] } });
  if (process.env.ANIM) await page.evaluate((process_ANIM) => document.getAnimations().forEach(a => { if (process_ANIM === 'pp') { a.pause(); a.play(); } else { const t = a.currentTime; a.cancel(); a.currentTime = t; a.play(); } }), process.env.ANIM);
  await page.waitForTimeout(SECS * 1000);
  await cdp.send('Tracing.end'); await done;
  if (process.env.ANIM) { const seen = new Map(); for (const e of events) if (e.name === 'Animation' && e.args?.data) { const d = e.args.data; if (d.compositeFailed || d.unsupportedProperties) seen.set(d.name + '|' + d.compositeFailed + '|' + (d.unsupportedProperties||[]).join(','), (seen.get(d.name + '|' + d.compositeFailed + '|' + (d.unsupportedProperties||[]).join(','))||0)+1); } console.log('non-composited:', [...seen]); }
  if (process.env.DBG) { const c = {}; for (const e of events) if (e.ph === 'X') c[e.name] = (c[e.name] || 0) + e.dur / 1000; console.log(scene, events.length, Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 25)); }
  let paints = 0, paintMs = 0, raster = 0, style = 0, layout = 0;
  const who = {};
  for (const e of events) {
    if (e.name === 'Paint' && e.ph === 'X') {
      paints++; paintMs += e.dur / 1000;
      const n = e.args?.data?.nodeName || e.args?.data?.layerId || '?';
      who[n] = (who[n] || 0) + 1;
    }
    if ((e.name === 'RasterTask' || e.name === 'TileManager::RasterTask') && e.ph === 'X') raster += e.dur / 1000;
    if (e.name === 'UpdateLayoutTree' && e.ph === 'X') style += e.dur / 1000;
    if (e.name === 'Layout' && e.ph === 'X') layout += e.dur / 1000;
  }
  const top = Object.entries(who).sort((a, b) => b[1] - a[1]).slice(0, 4).map(([k, v]) => `${k}×${v}`).join(' ');
  console.log(`${scene.padEnd(18)} paints/s ${(paints / SECS).toFixed(1).padStart(5)} (${(paintMs / SECS).toFixed(1)}ms/s)  raster ${(raster / SECS).toFixed(1).padStart(6)}ms/s  style ${(style / SECS).toFixed(1)}ms/s  layout ${(layout / SECS).toFixed(1)}ms/s  layers ${layers}  ${top}`);
  await browser.close();
}
srv.close();
