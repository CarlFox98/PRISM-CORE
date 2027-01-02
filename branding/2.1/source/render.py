from playwright.sync_api import sync_playwright
import pathlib
here=pathlib.Path(__file__).resolve().parent
jobs={'soft-offline':(1920,1080,'NeoTheFox98_PRISM-soft_offline_banner_v2.1.png'),'youtube-banner':(2560,1440,'NeoTheFox98_PRISM-soft_youtube_banner.png'),'den-server-icon':(512,512,'NeosDen_server_icon_512.png'),'sysfox-icon':(512,512,'SYSFOX_bot_icon_512.png')}
out=here.parent
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,(w,h,o) in jobs.items():
        pg=b.new_page(viewport={'width':w,'height':h}); pg.goto((here/f'{n}.html').as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600)
        pg.screenshot(path=str(out/o), omit_background=False); pg.close(); print('wrote',o)
    b.close()
