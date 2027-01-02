import pathlib, sys
from playwright.sync_api import sync_playwright
base = pathlib.Path(__file__).resolve().parent
W, H = 640, 200   # 2x of Twitch's 320-wide panel
PANELS = [
  # key, kicker, title (last word gets the pastel gradient), kicker colour, extra
  ('about',    'who i am',          'About Me',       '#9FF3D6', 'credit'),
  ('schedule', "when i'm live",     'My Schedule',    '#9CC9FF', ''),
  ('rules',    'chat etiquette',    'Rules',          '#C8B6FF', ''),
  ('setup',    'the rig',           'My Setup',       '#9FF3D6', ''),
  ('support',  'thank you',         'Support Me',     '#FFB5CF', ''),
  ('thanks',   'the crew',          'Special Thanks', '#FFD9A0', ''),
  ('discord',  "neo's den",  'Discord',        '#C8B6FF', ''),
  ('socials',  'find me elsewhere', 'Socials',        '#9CC9FF', ''),
]
PAW = '<svg viewBox="0 0 64 64"><ellipse cx="14" cy="26" rx="7" ry="9"/><ellipse cx="26" cy="14" rx="7" ry="9"/><ellipse cx="40" cy="14" rx="7" ry="9"/><ellipse cx="52" cy="26" rx="7" ry="9"/><path d="M32 30c-10 0-18 10-18 18 0 7 6 10 12 8 3-1 4-2 6-2s3 1 6 2c6 2 12-1 12-8 0-8-8-18-18-18z"/></svg>'
BRUSH = '<svg viewBox="0 0 24 24"><path d="M20.7 2.3a1 1 0 0 0-1.4 0L9.8 11.8l2.4 2.4 9.5-9.5a1 1 0 0 0 0-1.4zM7.5 13.6c-1.9 0-3.4 1.5-3.4 3.4 0 1.3-1.1 2.3-2.1 2.6 1 1.4 2.8 2.4 4.6 2.4 2.5 0 4.5-2 4.5-4.5 0-.5-.1-.9-.2-1.3z"/></svg>'

def page(key, kicker, title, kc, extra):
    words = title.split(' ')
    t = (' '.join(words[:-1]) + ' ' if len(words) > 1 else '') + f'<span class="g">{words[-1]}</span>'
    credit = f'<div class="credit">{BRUSH}<span class="k">pfp art by</span> Yushy_Norev</div>' if extra == 'credit' else ''
    return f'''<!DOCTYPE html><html><head><meta charset="UTF-8"><link rel="stylesheet" href="../../../../fonts/prism-fonts.css"><style>
:root{{--bg:#1A1030;--ink:#FFF7F0;--shadow:rgba(10,4,24,.55)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden;-webkit-font-smoothing:antialiased}}
.card{{position:absolute;inset:0;border-radius:30px;overflow:hidden;background:var(--bg)}}
.card::after{{content:"";position:absolute;inset:0;border-radius:30px;padding:3px;
  background:conic-gradient(from 200deg,#9FF3D6,#9CC9FF,#C8B6FF,#FFB5CF,#FFD9A0,#9FF3D6);
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;opacity:.85}}
.blob{{position:absolute;border-radius:50%;filter:blur(46px)}}
.b1{{left:-90px;top:-120px;width:300px;height:300px;background:{kc};opacity:.28}}
.b2{{right:-60px;bottom:-140px;width:320px;height:320px;background:#C8B6FF;opacity:.30}}
.b3{{left:240px;top:110px;width:220px;height:220px;background:#FFB5A7;opacity:.16}}
.paw{{position:absolute;fill:var(--ink)}} .paw svg{{display:block;width:100%;height:100%}}
.copy{{position:absolute;left:40px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:12px}}
.kick{{display:inline-flex;padding:6px 16px;border-radius:12px;font-family:'Nunito',sans-serif;font-weight:800;font-size:21px;color:var(--bg);background:{kc};box-shadow:4px 4px 0 var(--shadow);transform:rotate(-3deg)}}
.title{{font-family:'Sora',sans-serif;font-weight:800;font-size:{56 if len(title)<=11 else 47}px;line-height:1;letter-spacing:-1.5px;color:var(--ink);white-space:nowrap}}
.g{{background:linear-gradient(100deg,#C8B6FF,#FFB5CF 60%,#FFD9A0);-webkit-background-clip:text;background-clip:text;color:transparent}}
.credit{{display:inline-flex;align-items:center;gap:7px;padding:5px 14px;border-radius:999px;background:var(--ink);color:var(--bg);font-family:'Nunito',sans-serif;font-weight:800;font-size:18px;box-shadow:4px 4px 0 var(--shadow);transform:rotate(-1.5deg)}}
.credit svg{{width:16px;height:16px;fill:#FFB5CF}} .credit .k{{color:#7A6A9C}}
.icon{{position:absolute;right:22px;top:12px;width:236px;height:176px;object-fit:contain;object-position:center;filter:drop-shadow(6px 8px 0 rgba(10,4,24,.35))}}
</style></head><body><div class="card">
<div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
<div class="paw" style="left:300px;top:18px;width:34px;height:34px;opacity:.07;transform:rotate(16deg)">{PAW}</div>
<div class="paw" style="left:352px;top:140px;width:28px;height:28px;opacity:.09;transform:rotate(-12deg)">{PAW}</div>
<div class="copy"><span class="kick">{kicker}</span><div class="title">{t}</div>{credit}</div>
<img class="icon" src="icons_trim/{key}.png">
</div></body></html>'''

only = sys.argv[1:]
with sync_playwright() as p:
    b = p.chromium.launch()
    for key, kicker, title, kc, extra in PANELS:
        if only and key not in only: continue
        f = base / f'_panel_{key}.html'; f.write_text(page(key, kicker, title, kc, extra))
        pg = b.new_page(viewport={'width': W, 'height': H})
        pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.screenshot(path=str(base.parent / f'NeoTheFox98_PRISM-soft_panel_{key}.png'), omit_background=True); pg.close()
    b.close()
print('ok')
