// Render the FoxOS stinger: scripts/foxos-stinger.html, frame by frame, plus
// stingers/foxos-stinger.ogg (from foxos-sounds.py) -> stingers/foxos.webm
// (VP9 with alpha, 1920x1080, 60 fps, 3.0 s; transition point 1420 ms, like
// the other stingers). Needs playwright and ffmpeg with libvpx.
//
//   node scripts/foxos-stinger.mjs
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium } from 'playwright';

const REPO = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const FPS = 60, FRAMES = 180, WORKERS = 4, CUT = 1.42;
const js = fs.readFileSync(path.join(REPO, 'themes/foxos/foxos.js'), 'utf8');
const fox = Function('return ' + js.match(/var FOX = ([\s\S]*?<\/svg>');/)[1])();
const wall = 'data:image/webp;base64,' + fs.readFileSync(path.join(REPO, 'themes/foxos/wall.webp')).toString('base64');
const out = fs.mkdtempSync(path.join(os.tmpdir(), 'foxos-stinger-'));

const browser = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {});
await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
  const page = await browser.newPage();
  await page.goto(pathToFileURL(path.join(REPO, 'scripts/foxos-stinger.html')).href);
  await page.evaluate(([f, u]) => setup(f, u), [fox, wall]);
  if (!w) {                                        // a hole at the cut would flash the old scene
    const holes = await page.evaluate(t => { draw(t); const d = g.getImageData(0, 0, 1920, 1080).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] < 255) n++; return n; }, CUT);
    if (holes) throw new Error(`${holes} transparent pixels at the ${CUT} s cut`);
  }
  for (let i = w; i < FRAMES; i += WORKERS) fs.writeFileSync(path.join(out, String(i).padStart(4, '0') + '.png'), Buffer.from(await page.evaluate(t => frame(t), i / FPS), 'base64'));
}));
await browser.close();
// -auto-alt-ref 0: alt-ref frames and an alpha plane do not mix in some decoders
execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-framerate', String(FPS), '-i', path.join(out, '%04d.png'), '-i', path.join(REPO, 'stingers/foxos-stinger.ogg'),
  '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '26', '-row-mt', '1', '-auto-alt-ref', '0', '-deadline', 'good', '-cpu-used', '3',
  '-c:a', 'libopus', '-b:a', '128k', path.join(REPO, 'stingers/foxos.webm')], { stdio: 'inherit' });
if (process.env.KEEP) console.log(out); else fs.rmSync(out, { recursive: true });
console.log('wrote stingers/foxos.webm', fs.statSync(path.join(REPO, 'stingers/foxos.webm')).size);
