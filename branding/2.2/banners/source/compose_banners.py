import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
base = pathlib.Path(__file__).resolve().parent
ICONS = (base/'icons.svg').read_text()
HEAD = '''<!DOCTYPE html><html><head><meta charset="UTF-8"><link rel="stylesheet" href="../../../../fonts/prism-fonts.css"><style>
:root{--bg:#1A1030;--ink:#FFF7F0;--soft:#E6DDF7;--mint:#9FF3D6;--sky:#9CC9FF;--lilac:#C8B6FF;--pink:#FFB5CF;--peach:#FFB5A7;--butter:#FFD9A0;--shadow:rgba(10,4,24,.55);--display:'Sora',sans-serif;--body:'Nunito',sans-serif}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%(w)spx;height:%(h)spx;overflow:hidden;background:var(--bg);color:var(--ink);font-family:var(--body);font-weight:800;-webkit-font-smoothing:antialiased}
.stage{position:relative;width:%(w)spx;height:%(h)spx;overflow:hidden;background:var(--bg)}
.stage>*{position:absolute}
.blob{border-radius:50%%;filter:blur(%(blur)spx)}
.layer3d{left:0;top:0;width:100%%;height:100%%}
.n98{background:linear-gradient(100deg,var(--lilac),var(--pink) 60%%,var(--butter));-webkit-background-clip:text;background-clip:text;color:transparent}
.credit{display:inline-flex;align-items:center;gap:9px;border-radius:999px;background:var(--ink);color:var(--bg);box-shadow:5px 5px 0 var(--shadow)}
.credit svg{fill:var(--pink)} .credit .k{color:#7A6A9C}
'''
PROFILE = HEAD % {'w':1200,'h':480,'blur':90} + '''
.b1{left:-160px;top:-220px;width:620px;height:620px;background:var(--mint);opacity:.24}
.b2{right:-120px;top:-160px;width:560px;height:560px;background:var(--lilac);opacity:.34}
.b3{left:420px;bottom:-360px;width:640px;height:640px;background:var(--peach);opacity:.22}
.copy{left:88px;top:118px;display:flex;flex-direction:column;align-items:flex-start;gap:18px}
.tag{display:inline-flex;padding:8px 20px;border-radius:14px;font-size:22px;color:var(--bg);background:var(--mint);box-shadow:5px 5px 0 var(--shadow);transform:rotate(-3deg)}
.name{font-family:var(--display);font-weight:800;font-size:92px;line-height:1;letter-spacing:-3px;margin-top:4px;text-shadow:0 6px 24px rgba(10,4,24,.35)}
.chips{display:flex;gap:16px;margin-top:10px}
.chip{display:inline-flex;align-items:center;gap:10px;padding:11px 24px;border-radius:999px;color:var(--bg);font-size:24px;box-shadow:5px 5px 0 var(--shadow)}
.chip svg{width:22px;height:22px;fill:currentColor}
.sky{background:var(--sky);transform:rotate(-1.5deg)} .pink{background:var(--pink);transform:rotate(2deg)}
.credit{left:892px;top:338px;padding:8px 20px;font-size:20px;transform:rotate(-3deg)} .credit svg{width:18px;height:18px}
</style></head><body><div class="stage">
<div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
<img class="layer3d" src="../renders/profile_3d.png">
<div class="copy"><div class="tag">hi hi! welcome in</div><div class="name">NeoTheFox<span class="n98">98</span></div>
<div class="chips"><span class="chip sky">variety streamer</span><span class="chip pink"><svg><use href="#i-paw"/></svg>certified fox</span></div></div>
<div class="credit"><svg><use href="#i-brush"/></svg><span class="k">art by</span> Yushy_Norev</div>
</div>''' + ICONS + '</body></html>'
OFFLINE = HEAD % {'w':1920,'h':1080,'blur':120} + '''
.b1{left:-200px;top:-240px;width:900px;height:900px;background:var(--mint);opacity:.24}
.b2{right:-180px;top:-120px;width:800px;height:800px;background:var(--lilac);opacity:.32}
.b3{right:200px;bottom:-380px;width:900px;height:900px;background:var(--peach);opacity:.24}
.nap{left:520px;top:206px;display:inline-flex;padding:12px 26px;border-radius:16px;font-size:28px;color:var(--bg);background:var(--mint);box-shadow:5px 5px 0 var(--shadow);transform:rotate(-6deg)}
.credit{left:0;right:0;margin:0 auto;width:max-content;top:396px;padding:10px 24px;font-size:24px;transform:rotate(-3deg)} .credit svg{width:22px;height:22px}
.center{left:0;right:0;top:478px;display:flex;flex-direction:column;align-items:center;text-align:center}
.title{font-family:var(--display);font-weight:800;font-size:140px;line-height:1;letter-spacing:-4px;text-shadow:0 8px 30px rgba(10,4,24,.35)}
.sub{margin-top:26px;display:flex;gap:18px}
.pill{display:inline-flex;align-items:center;gap:10px;padding:10px 24px;border-radius:999px;color:var(--bg);font-size:26px;box-shadow:5px 5px 0 var(--shadow)}
.pill svg{width:24px;height:24px;fill:currentColor}
.p1{background:var(--sky);transform:rotate(-1.5deg)} .p2{background:var(--pink);transform:rotate(2deg)}
.lede{margin-top:26px;font-size:34px;color:var(--soft);font-weight:700} .lede b{color:var(--ink);font-weight:800}
.socials{left:0;right:0;top:860px;display:flex;justify-content:center;gap:20px}
.chip{display:inline-flex;align-items:center;gap:12px;padding:15px 26px;border-radius:999px;color:var(--bg);font-size:26px;box-shadow:6px 6px 0 var(--shadow)}
.chip svg{width:26px;height:26px;fill:currentColor}
.c0{background:var(--ink);transform:rotate(-1deg)} .c1{background:var(--sky);transform:rotate(-2deg)} .c2{background:var(--peach);transform:rotate(1.5deg)} .c3{background:var(--mint);transform:rotate(-1deg)} .c4{background:var(--lilac);transform:rotate(2deg)}
</style></head><body><div class="stage">
<div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
<img class="layer3d" src="../renders/offline_3d.png">
<div class="nap">fox is napping</div>
<div class="credit"><svg><use href="#i-brush"/></svg><span class="k">art by</span> Yushy_Norev</div>
<div class="center"><div class="title">NeoTheFox<span class="n98">98</span></div>
<div class="sub"><span class="pill p1">variety streamer</span><span class="pill p2"><svg><use href="#i-paw"/></svg>certified fox</span></div>
<div class="lede">Offline for now. <b>Live weeknights at 9 PM ET.</b></div></div>
<div class="socials">
<span class="chip c0"><svg><use href="#i-tw"/></svg>NeoTheFox98</span>
<span class="chip c1"><svg><use href="#i-x"/></svg>@NeoTheFox98</span>
<span class="chip c2"><svg><use href="#i-yt"/></svg>@NeoTheFox98</span>
<span class="chip c3"><svg><use href="#i-dc"/></svg>Neo's Den</span>
<span class="chip c4"><svg><use href="#i-steam"/></svg>NeoTheFox98</span>
</div></div>''' + ICONS + '</body></html>'
(base/'profile.html').write_text(PROFILE); (base/'offline.html').write_text(OFFLINE)
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, w, h, out in (('profile',1200,480,'NeoTheFox98_PRISM-soft_profile_banner_3d.png'),('offline',1920,1080,'NeoTheFox98_PRISM-soft_offline_banner_3d.png')):
        pg = b.new_page(viewport={'width':w,'height':h}, device_scale_factor=2)
        pg.goto((base/f'{name}.html').as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(500)
        pg.screenshot(path=str(base/f'_{name}@2x.png')); pg.close()
        Image.open(base/f'_{name}@2x.png').convert('RGB').resize((w,h), Image.LANCZOS).save(base.parent/out, optimize=True)
    b.close()
print('ok')
