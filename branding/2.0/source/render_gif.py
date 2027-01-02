"""Re-render the animated Soft Holo video player banner (6 s seamless loop, 30 fps).
Run from this folder:  python render_gif.py
Needs: playwright (+ chromium), ffmpeg on PATH, and optionally gifsicle for a final squeeze."""
import pathlib, shutil, subprocess
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent
N, FPS = 180, 30
fd = here / '_frames'; shutil.rmtree(fd, ignore_errors=True); fd.mkdir()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto((here / 'soft-offline-anim.html').as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
    for i in range(N):
        pg.evaluate(f'setT({i}/{N})'); pg.screenshot(path=str(fd / f'f{i:04d}.png'))
    b.close()
out = here.parent / 'NeoTheFox98_PRISM-soft_offline_banner_animated.gif'
src = str(fd / 'f%04d.png'); pal = str(fd / 'pal.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', src, '-vf', 'palettegen=max_colors=256:stats_mode=full', pal], check=True)
# bayer_scale=3 keeps the still background smooth without flicker; the background must stay static or the file passes 10 MB
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', src, '-i', pal, '-lavfi',
                'paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle', '-loop', '0', str(out)], check=True)
if shutil.which('gifsicle'):
    subprocess.run(['gifsicle', '-O3', '-b', str(out)], check=True)
shutil.rmtree(fd)
print('wrote', out.name, f'{out.stat().st_size/1048576:.2f} MB (Twitch limit 10 MB)')
