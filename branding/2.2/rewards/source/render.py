import sys,asyncio
from playwright.async_api import async_playwright
async def main(pairs):
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1024,'height':1024})
        for svgf,png in pairs:
            await pg.set_content(f'<html><body style="margin:0;background:transparent">{open(svgf).read()}</body></html>')
            await pg.screenshot(path=png,omit_background=True,clip={'x':0,'y':0,'width':1024,'height':1024})
        await b.close()
a=sys.argv[1:]; asyncio.run(main(list(zip(a[::2],a[1::2]))))
