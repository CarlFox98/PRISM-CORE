"""Re-render the PRISM 2.0 Twitch brand images.
Run from this folder:  python render.py
Needs: pip install playwright  (then: python -m playwright install chromium)
Writes the PNGs one level up, into branding/2.0/."""
import pathlib
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent
jobs = {
    'soft-banner':    (1200, 480,  'NeoTheFox98_PRISM-soft_profile_banner.png'),
    'soft-offline':   (1920, 1080, 'NeoTheFox98_PRISM-soft_offline_banner.png'),
    'signal-banner':  (1200, 480,  'NeoTheFox98_PRISM-signal_profile_banner.png'),
    'signal-offline': (1920, 1080, 'NeoTheFox98_PRISM-signal_offline_banner.png'),
}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (w, h, out) in jobs.items():
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.goto((here / f'{name}.html').as_uri())
        pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
        pg.screenshot(path=str(here.parent / out)); pg.close()
        print('wrote', out)
    b.close()
