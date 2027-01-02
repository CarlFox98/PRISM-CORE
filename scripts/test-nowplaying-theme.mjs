/**
 * The now-playing widget's theme loading, in a real browser.
 *
 * OBS opens this page before Stream Manager answers, so the first theme request
 * fails. The widget used to wait 60s to ask again and sat on stream in its
 * built-in look. Requests are faked, so this needs no Stream Manager or Spotify.
 *
 *   node scripts/test-nowplaying-theme.mjs [path-to-widget.html]
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join, resolve } from 'node:path';

let chromium;
try { ({ chromium } = await import('playwright')); }
catch { console.log('SKIP: playwright is not installed'); process.exit(0); }

const here = dirname(fileURLToPath(import.meta.url));
const target = process.argv[2] ? resolve(process.argv[2]) : join(here, '..', 'widgets', 'prism-nowplaying.html');
const html = readFileSync(target, 'utf8');
const THEMED = 'rgb(1, 2, 3)';
let failed = 0;
const check = (ok, what) => { console.log((ok ? '  ok   ' : '  FAIL ') + what); if (!ok) failed++; };

const browser = await chromium.launch();

/* upAfter: ms until the fake Stream Manager answers. Returns a reader of what is on screen. */
async function open({ upAfter, connected }) {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.clock.install();
  let up = upAfter === 0;
  await page.route('**/*', r => {
    const u = r.request().url();
    if (u.startsWith('http://widget.test/fonts')) return r.abort();
    if (u.startsWith('http://widget.test/')) return r.fulfill({ contentType: 'text/html', body: html });
    if (u.includes('nowplaying-theme.css') && up) return r.fulfill({ contentType: 'text/css', body: `.card{ outline-color:${THEMED}; }` });
    return r.abort('connectionrefused');
  });
  if (connected) await page.addInitScript(() => localStorage.setItem('prism_np', '{"refresh_token":"x"}'));
  await page.goto('http://widget.test/');
  const look = () => page.evaluate(() => {
    const s = getComputedStyle(document.getElementById('card'));
    return { visible: s.visibility === 'visible', outline: s.outlineColor };
  });
  const run = async ms => { for (let t = 0; t < ms; t += 500) { await page.clock.runFor(500); await page.waitForTimeout(15); } };
  return { look, run, start: () => { up = true; }, close: () => ctx.close() };
}

console.log('Stream Manager answers 5s after OBS opens');
{
  const w = await open({ upAfter: 5000, connected: true });
  let flashed = false;
  for (let t = 0; t < 5; t++) { const l = await w.look(); flashed ||= l.visible && l.outline !== THEMED; await w.run(1000); }
  check(!flashed, 'the built-in look is never shown while waiting');
  w.start(); await w.run(9000);
  const l = await w.look();
  check(l.visible && l.outline === THEMED, 'the set\'s theme is on within 9s of it answering');
  await w.close();
}

console.log('Stream Manager is already running');
{
  const w = await open({ upAfter: 0, connected: true });
  await w.run(500);
  const l = await w.look();
  check(l.visible && l.outline === THEMED, 'themed straight away');
  await w.close();
}

console.log('Stream Manager never answers');
{
  const w = await open({ upAfter: 1e9, connected: true });
  await w.run(31000);
  check((await w.look()).visible, 'the card appears in its built-in look after 30s');
  await w.close();
}

console.log('Spotify is not connected yet');
{
  const w = await open({ upAfter: 1e9, connected: false });
  check((await w.look()).visible, 'the Connect card is not hidden');
  await w.close();
}

await browser.close();
console.log(failed ? `\n${failed} FAILED` : '\nall passed');
process.exit(failed ? 1 : 0);
