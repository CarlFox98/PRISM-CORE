"""
Pack PRISM Linocut sprites into the sheets themes/linocut ships.

  python scripts/linocut-sprites.py          (add "nye" for just the New Year's Eve pictures)

Fox: blender/out/linocut/fox/<pose>/NNNN.png (2x frames of a 480x420 design
canvas) -> themes/linocut/fox-<pose>.webp, a grid of 60 fps frames at SCALE of
the design size (exactly the largest size a scene draws them, so a 4 s loop
still fits one 3840 px sheet).
Props: blender/out/linocut/props/*.png -> themes/linocut/<prop>.webp.
Flakes: blender/out/linocut/flakes/flakes.png -> themes/linocut/flakes.webp.
Backdrops: blender/out/linocut/<scene>/pull_1.png (2x) -> themes/linocut/bg-<scene>.webp
(1920x1080), and any cut-out layers beside them (Starting Soon's tracks).
Night: every picture is also re-inked for the night set, into
themes/linocut/night/ under the same name. The print is only four colours
(paper, red, blue, black) and their mixes, so one affine map that sends those
four to their night colours re-inks everything, gouge marks and all.
build-obs-set.py ships them in prism-linocut-night.
Writes themes/linocut/sprites.js (window.LINOCUT_SPRITES: grids, the fox's
ground point, each print's position). A .js, not .json: OBS loads the set
from local files, where Chrome refuses fetch().
"""
import glob, json, os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "blender", "out", "linocut")
DST = os.path.join(ROOT, "themes", "linocut")
NIGHT = os.path.join(DST, "night")
NYE = os.path.join(DST, "nye")
DESIGN = (480, 420)       # linocut_fox.CANVAS
GROUND = 372              # linocut_fox.GROUND: the paws sit here
FEET_X = 230              # where the paws are, across the canvas
SCALE = 0.5               # sheet frame px per design unit: 0.4 on stream x the largest --fox-scale, 1.25
FPS = 60
COLS = {60: 15, 240: 16}  # frames -> columns; rows always come out full

# ---------------------------------------------------------------- night inks

DAY = np.array([(247, 239, 221), (151, 37, 32), (29, 37, 60), (1, 1, 1)], float)   # paper, red, blue, black, as printed
#         paper            red             blue           black
SCENE = [(74, 92, 124),   (120, 46, 44),  (13, 19, 34),  (3, 5, 10)]     # snow by moonlight, a low sky
SPRITE = [(158, 166, 184), (142, 52, 46), (24, 32, 54),  (6, 8, 14)]     # the fox, the sleigh: a little nearer the eye
LIGHT = [(196, 182, 150), (176, 74, 48),  (52, 78, 120), (6, 8, 14)]     # what glows: bulbs, stars, the moon
WARM = [(224, 170, 96),   (178, 98, 44),  (13, 19, 34),  (3, 5, 10)]     # lamplight: the cabin's window and door

def reink(img, to, amount=None):
    """Send the four printed colours to four others; everything between follows."""
    a = np.asarray(img).astype(np.float32); rgb = a[..., :3]
    M = np.linalg.solve(np.column_stack([DAY, np.ones(4)]), np.array(to, float))      # 4x3 affine
    out = np.clip(rgb @ M[:3].astype(np.float32) + M[3].astype(np.float32), 0, 255)
    if amount is not None: out = rgb * (1 - amount[..., None]) + out * amount[..., None]
    return Image.fromarray(np.dstack([out, a[..., 3:]]).round().astype(np.uint8), img.mode)

#         paper            red             blue           black
NYE_SCENE = [(84, 88, 156), (150, 38, 74),  (15, 13, 44),  (4, 3, 14)]    # violet snow under a deep indigo sky
NYE_LIGHT = [(255, 232, 176), (255, 180, 66), (255, 214, 120), (20, 14, 30)]   # every bulb burns gold
NYE_PARTY = [(255, 205, 96), (255, 92, 122), (120, 200, 255), (12, 9, 28)]     # confetti and glasses: gold, rose, ice
SPARKS = {"gold": (255, 205, 96), "rose": (255, 112, 134), "ice": (150, 212, 255), "white": (255, 240, 206)}

def near(box, soft=14):
    """1 inside box (x0, y0, x1, y1) of a 1920x1080 scene, easing to 0 outside it."""
    yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); x0, y0, x1, y1 = box
    d = np.hypot(np.maximum(np.maximum(x0 - xx, xx - x1), 0), np.maximum(np.maximum(y0 - yy, yy - y1), 0))
    return np.clip(1 - d / soft, 0, 1)

# what keeps some light at night, per scene: (box, inks)
GLOWS = {"brb": [((206, 764, 460, 992), WARM), ((1272, 538, 1400, 674), LIGHT)], "ending": [((486, 226, 622, 374), LIGHT)]}

def night_scene(img, scene):
    out = reink(img, SCENE)
    for box, inks in GLOWS.get(scene, []):
        m = near(box, 3)[..., None]
        lit = reink(img, inks)
        a = np.asarray(img).astype(np.float32)
        if inks is WARM:       # only the red: the snow and the logs stay in the dark
            m = m * np.clip((a[..., 0:1] - a[..., 1:2] - 24) / 50, 0, 1)
        else:                  # only the moon, not the sky's cuts round it: the crescent is the solid paper
            p = np.clip((a[..., 1:2] - 150) / 60, 0, 1)
            solid = Image.fromarray((p[..., 0] * 255).astype(np.uint8)).resize((192, 108), Image.BOX).resize((1920, 1080), Image.BICUBIC)
            m = m * np.clip((np.asarray(solid)[..., None] / 255.0 - 0.45) / 0.25, 0, 1)
        out = Image.fromarray((np.asarray(out) * (1 - m) + np.asarray(lit) * m).round().astype(np.uint8))
    return out

def ship(img, name, inks=SPRITE, quality=90, scene=None):
    """Save a picture and its night twin."""
    img.save(os.path.join(DST, name), "WEBP", quality=quality, method=4)
    n = night_scene(img, scene) if scene else reink(img, inks)
    n.save(os.path.join(NIGHT, name), "WEBP", quality=quality, method=4)

def pack(frames, out, cols):
    w, h = int(DESIGN[0] * SCALE), int(DESIGN[1] * SCALE)
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGBA", (w * cols, h * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        im = Image.open(f).convert("RGBA").resize((w, h), Image.LANCZOS)
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    ship(sheet, out)
    return {"cols": cols, "rows": rows, "w": w, "h": h}

def main():
    os.makedirs(NIGHT, exist_ok=True)
    try: old = json.loads(open(os.path.join(DST, "sprites.js")).read().split("=", 1)[1].rstrip().rstrip(";"))
    except (OSError, ValueError, IndexError): old = {}
    meta = {"fox": {}, "design": {"w": DESIGN[0], "h": DESIGN[1], "ground": GROUND, "feet": FEET_X}}
    for pose in ("trot", "sit", "sleep", "lookup"):
        # full-size frames when they exist, else the half-size review render
        # (the sheet keeps 0.8 of design size, so 480px frames already exceed it)
        frames = sorted(glob.glob(os.path.join(SRC, "fox", pose, "*.png")))
        if not frames or Image.open(frames[0]).height != DESIGN[1] * 2:
            frames = sorted(glob.glob(os.path.join(SRC, "fox", pose + "-preview", "*.png")))
        if not frames:
            frames = []
        if len(frames) < {"trot": 60}.get(pose, 240):      # not (fully) rendered: keep the sheet that ships
            if pose in old.get("fox", {}):
                reink(Image.open(os.path.join(DST, f"fox-{pose}.webp")).convert("RGBA"), SPRITE).save(os.path.join(NIGHT, f"fox-{pose}.webp"), "WEBP", quality=90, method=4)
                meta["fox"][pose] = old["fox"][pose]
            print("kept", pose); continue
        if len(frames) not in COLS: raise SystemExit(f"{pose}: {len(frames)} frames (is the render finished?)")
        m = pack(frames, f"fox-{pose}.webp", COLS[len(frames)])
        m.update(src=f"fox-{pose}.webp", fps=FPS, frames=len(frames))
        meta["fox"][pose] = m
        print(pose, m)
    fl = os.path.join(SRC, "flakes", "flakes.png")
    if os.path.exists(fl):
        im = Image.open(fl).convert("RGBA")
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)   # 64px cells
        ship(im, "flakes.webp", [(140, 154, 182)] + SPRITE[1:])
        meta["flakes"] = {"src": "flakes.webp", "cols": 12, "rows": 3, "cell": im.width // 12}
        print("flakes", meta["flakes"])
    # the holly already shipped is re-inked from the day file when its render isn't here
    hp = os.path.join(SRC, "holly", "holly.png")
    if not os.path.exists(hp): hp = os.path.join(DST, "holly.webp")
    if os.path.exists(hp):
        ship(Image.open(hp).convert("RGBA").copy(), "holly.webp")
        print("holly")
    props = {"bulbs": LIGHT, "wire": SCENE, "smoke": [(112, 126, 156)] + SPRITE[1:], "stars": LIGHT, "shoot": LIGHT, "window": WARM, "sleigh": SPRITE}
    for name, inks in props.items():
        pp = os.path.join(SRC, "props", name + ".png")
        if not os.path.exists(pp): print("skip prop", name); continue
        im = Image.open(pp).convert("RGBA")
        if name in ("sleigh", "wire", "window"): im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        ship(im, name + ".webp", inks)
        print("prop", name, im.size)
    meta["scenes"] = {}
    for scene in ("startingsoon", "brb", "ending", "tech", "wallpaper"):
        d = os.path.join(SRC, scene); out = f"bg-{scene}.webp"
        # a backdrop that wasn't re-rendered keeps the plate that already ships
        if os.path.exists(os.path.join(d, "pull_1.png")):
            bg = Image.open(os.path.join(d, "pull_1.png")).convert("RGB").resize((1920, 1080), Image.LANCZOS)
            ship(bg, out, quality=88, scene=scene)
        elif os.path.exists(os.path.join(DST, out)):
            night_scene(Image.open(os.path.join(DST, out)).convert("RGB"), scene).save(os.path.join(NIGHT, out), "WEBP", quality=88, method=4)
        else:
            print("skip backdrop", scene); continue
        sm = {"bg": f"bg-{scene}.webp"}
        for layer in ("prints",):
            lp = os.path.join(d, layer + ".png")
            lo = os.path.join(DST, f"{layer}-{scene}.webp")
            if os.path.exists(lp):
                ship(Image.open(lp).convert("RGBA").resize((1920, 1080), Image.LANCZOS), f"{layer}-{scene}.webp", SCENE, 88)
            elif os.path.exists(lo):
                reink(Image.open(lo).convert("RGBA"), SCENE).save(os.path.join(NIGHT, f"{layer}-{scene}.webp"), "WEBP", quality=88, method=4)
            if os.path.exists(lo):
                sm[layer + "_src"] = f"{layer}-{scene}.webp"
        mp = os.path.join(d, "meta.json")
        if os.path.exists(mp): sm.update(json.load(open(mp)))
        elif scene in old.get("scenes", {}): sm = {**old["scenes"][scene], **sm}
        meta["scenes"][scene] = sm
        print("backdrop", scene, list(sm))
    with open(os.path.join(DST, "sprites.js"), "w") as f:
        f.write("/* written by scripts/linocut-sprites.py: do not edit by hand */\n")
        f.write("window.LINOCUT_SPRITES = " + json.dumps(meta, separators=(",", ":")) + ";\n")

def nye():
    """What prism-linocut-nye has of its own, on top of the night pictures."""
    os.makedirs(NYE, exist_ok=True)
    global SCENE
    night, SCENE = SCENE, NYE_SCENE
    for scene in ("startingsoon", "brb", "ending", "tech", "wallpaper"):
        bg = Image.open(os.path.join(DST, f"bg-{scene}.webp")).convert("RGB")
        if scene == "startingsoon":          # bare snow over the Christmas holly; the glasses stand there instead
            box = (1270, 880, 1530, 1080); soft = Image.new("L", (260, 200), 0); soft.paste(255, (14, 14, 246, 200))
            bg.paste(bg.crop((1000, 880, 1260, 1080)), box[:2], soft.filter(ImageFilter.GaussianBlur(5)))
        out = night_scene(bg, scene).convert("RGB")
        if scene == "startingsoon":
            g = reink(Image.open(os.path.join(SRC, "props", "glasses.png")).convert("RGBA"), NYE_PARTY)
            g = g.resize((252, 252 * g.height // g.width), Image.LANCZOS)
            out.paste(g, (1274, 884), g)
        out.save(os.path.join(NYE, f"bg-{scene}.webp"), "WEBP", quality=88, method=4)
        # the trees and the cabin alone, so the fireworks go off behind them
        a = np.asarray(bg).max(axis=2)
        m = Image.fromarray(((a < 20) * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(7))
        m = Image.fromarray(np.clip((np.asarray(m).astype(float) - 92) * 3.2, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
        front = night_scene(bg, scene).convert("RGBA"); front.putalpha(m)
        front.save(os.path.join(NYE, f"front-{scene}.webp"), "WEBP", quality=86, method=4)
    SCENE = night
    reink(Image.open(os.path.join(DST, "prints-startingsoon.webp")).convert("RGBA"), NYE_SCENE).save(os.path.join(NYE, "prints-startingsoon.webp"), "WEBP", quality=88, method=4)
    P = lambda n: Image.open(os.path.join(SRC, "props", n + ".png")).convert("RGBA")
    def put(im, name): im.save(os.path.join(NYE, name + ".webp"), "WEBP", quality=90, method=4); print("nye", name, im.size)
    put(reink(P("bulbs"), NYE_LIGHT), "bulbs"); put(reink(P("stars"), NYE_LIGHT), "stars"); put(reink(P("shoot"), NYE_LIGHT), "shoot")
    put(reink(P("confetti"), NYE_PARTY), "confetti"); put(reink(P("glasses"), NYE_PARTY), "holly")     # the glasses hang where the holly did
    burst = P("burst")
    for name, c in SPARKS.items():           # each burst lies on its own soft glow
        im = reink(burst, [c, c, c, c]); al = im.getchannel("A")
        small = al.resize((al.width // 4, al.height // 4), Image.BOX).filter(ImageFilter.GaussianBlur(7)).resize(al.size, Image.BICUBIC)
        glow = Image.new("RGBA", im.size, tuple(c) + (0,)); glow.putalpha(small.point(lambda v: int(v * 0.62)))
        put(Image.alpha_composite(glow, im).resize((1620, 540), Image.LANCZOS), "burst-" + name)

if __name__ == "__main__":
    import sys
    if "nye" in sys.argv: nye()
    else: main(); nye()
