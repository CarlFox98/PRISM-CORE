// Render the branding sources to PNG with the repo's own Playwright.
//
// branding/2.x/source/render.py does the same job with Python's Playwright,
// which isn't installed here; `playwright` is already a devDependency, so
// Node can do it without adding anything new. Output names and sizes match
// render.py exactly, so either path produces interchangeable files.
//
//   node scripts/render-branding.mjs            # the live 2.1 set
//   node scripts/render-branding.mjs 2.0        # an older set
//   node scripts/render-branding.mjs 2.1 soft-offline   # just one job
//
// Writes into branding/<set>/ (the parent of source/), never uploads.

import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// name -> [width, height, output file]
const JOBS = {
  '2.1': {
    'soft-offline':     [1920, 1080, 'NeoTheFox98_PRISM-soft_offline_banner_v2.1.png'],
    'youtube-banner':   [2560, 1440, 'NeoTheFox98_PRISM-soft_youtube_banner.png'],
    'den-server-icon':  [512, 512, 'NeosDen_server_icon_512.png'],
    'sysfox-icon':      [512, 512, 'SYSFOX_bot_icon_512.png'],
  },
  '2.0': {
    'soft-banner':      [1200, 480, 'NeoTheFox98_PRISM-soft_profile_banner.png'],
    'soft-offline':     [1920, 1080, 'NeoTheFox98_PRISM-soft_offline_banner.png'],
    'signal-banner':    [1200, 480, 'NeoTheFox98_PRISM-signal_profile_banner.png'],
    'signal-offline':   [1920, 1080, 'NeoTheFox98_PRISM-signal_offline_banner.png'],
  },
};

const set = process.argv[2] || '2.1';
const only = process.argv[3] || null;

const jobs = JOBS[set];
if (!jobs) {
  console.error(`No job table for branding set "${set}". Known: ${Object.keys(JOBS).join(', ')}`);
  process.exit(1);
}

const srcDir = path.join(repo, 'branding', set, 'source');
const outDir = path.join(repo, 'branding', set);
if (!fs.existsSync(srcDir)) {
  console.error(`Missing ${path.relative(repo, srcDir)}`);
  process.exit(1);
}

const names = only ? [only] : Object.keys(jobs);
for (const n of names) {
  if (!jobs[n]) { console.error(`Unknown job "${n}" for set ${set}`); process.exit(1); }
}

const browser = await chromium.launch();
let wrote = 0;
try {
  for (const name of names) {
    const [width, height, outFile] = jobs[name];
    const html = path.join(srcDir, `${name}.html`);
    if (!fs.existsSync(html)) { console.error(`  skip  ${name}.html not found`); continue; }

    // deviceScaleFactor 1: these sizes are the final pixel dimensions the
    // platforms want, so scaling up would only have to be scaled back down.
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    await page.goto(pathToFileURL(html).href, { waitUntil: 'load' });
    // Webfonts settle after load; screenshotting early renders fallback faces.
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(600);
    const dest = path.join(outDir, outFile);
    await page.screenshot({ path: dest, omitBackground: false });
    await page.close();
    const kb = Math.round(fs.statSync(dest).size / 1024);
    console.log(`  wrote ${outFile}  ${width}x${height}  ${kb} KB`);
    wrote++;
  }
} finally {
  await browser.close();
}
console.log(`\n${wrote} image(s) written to branding/${set}/`);
