#!/usr/bin/env python3
"""
Paint the FoxOS wallpaper: night-coloured sheets with a fox tail sweeping through.

Each sheet is its own picture with its shadow baked in, so the scenes can sway
them separately with transforms and nothing has to be filtered live. Writes into
themes/foxos/:  wall-0.webp (base) .. wall-4.webp, wall.webp (flat), glass.webp
(the flat picture blurred and dimmed: what every glass panel shows through).

    pip install numpy pillow scipy
    python scripts/foxos-wallpaper.py
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt as edt

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "themes", "foxos")
S = 2                       # supersampling
PAD = 64                    # spare picture on every side, so a sway never shows an edge
W, H = 1920 + 2 * PAD, 1080 + 2 * PAD


def bez(p0, c1, c2, p1, n=200):
    t = np.linspace(0, 1, n)[:, None]
    p0, c1, c2, p1 = map(np.array, (p0, c1, c2, p1))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * p1


def mask(segs, close=()):
    pts = np.vstack([bez(*s) for s in segs] + ([np.array(close, float)] if close else []))
    m = Image.new("L", (W * S, H * S))
    ImageDraw.Draw(m).polygon([tuple((p + PAD) * S) for p in pts], fill=255)
    return np.asarray(m) > 0


def grid():
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    return (xx / S - PAD) / 1920, (yy / S - PAD) / 1080


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    k = [s[0] for s in stops]
    c = np.array([[int(s[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for s in stops])
    return np.stack([np.interp(t, k, c[:, i]) for i in range(3)], -1).astype(np.float32)


def down(a):
    return a.reshape(H, S, W, S, -1).mean((1, 3))


def sheet(m, col, L, base, rim, rimc=(1, .97, .92), sh=70):
    """premultiplied (rgb, alpha): the sheet lit from its edge, over its own shadow"""
    d = edt(m).astype(np.float32) / S
    o = edt(~m).astype(np.float32) / S
    lit = base + (1 - base) * np.exp(-d / L)
    c = col * lit[..., None] + np.array(rimc, np.float32) * (rim * np.exp(-(d / 1.5) ** 2) + .16 * np.exp(-d / 16))[..., None]
    a = m.astype(np.float32)
    shadow = .6 * np.exp(-o / sh)
    return down(np.clip(c, 0, 1) * a[..., None]), down((a + (1 - a) * shadow)[..., None])


def over(bot, top):
    return top[0] + bot[0] * (1 - top[1]), top[1] + bot[1] * (1 - top[1])


TAIL = [((520, 1200), (900, 900), (960, 560), (1240, 330)), ((1240, 330), (1430, 175), (1660, 120), (1850, 20)),
        ((1850, 20), (1905, 250), (1790, 520), (1560, 700)), ((1560, 700), (1350, 860), (1180, 960), (1100, 1200))]
TIP = [((1380, 120), (1470, 300), (1560, 250), (1600, 390)), ((1600, 390), (1660, 330), (1720, 440), (1900, 400))]


def paint(i):
    u, v = grid()
    if i == 0:
        c = ramp(u * .6 + v * .4, [(0, "#0b1226"), (.5, "#0d1a33"), (1, "#120f2b")])
        return down(c), np.ones((H, W, 1), np.float32)
    if i == 1:
        return sheet(mask([((-90, 765), (420, 700), (560, 240), (1040, -90))], [(-90, -90)]),
                     ramp(u * 1.6 + v * .3, [(0, "#123a5c"), (.5, "#1b5f78"), (1, "#2b8f97")]), 300, .16, .35, (.7, .95, 1))
    if i == 2:
        return sheet(mask([((-90, 1015), (560, 960), (760, 420), (1460, -90))], [(2010, -90), (2010, 1170), (-90, 1170)]),
                     ramp(u + v * .25 - .1, [(0, "#232a63"), (.5, "#3a3488"), (1, "#5a3a94")]), 360, .2, .4, (.85, .85, 1))
    if i == 3:
        t = u * .75 + (1 - v) * .5
        tail = mask(TAIL)
        a = sheet(tail, ramp(t, [(.28, "#5a1f2c"), (.5, "#b9441f"), (.78, "#f0802e"), (1, "#ffab52")]), 230, .34, .75)
        tip = tail & mask(TIP, [(2000, 400), (2000, -90), (1380, -90)])
        b = sheet(tip, ramp(u * .9 + v * .3, [(.6, "#a88672"), (1, "#c9ad97")]), 220, .42, .5, sh=26)
        # the tip's shadow falls on the tail only
        k = down(tail.astype(np.float32)[..., None])
        return over(a, (b[0], np.minimum(b[1], k)))
    return sheet(mask([((960, 1200), (1180, 960), (1400, 930), (1620, 760)), ((1620, 760), (1790, 620), (1850, 520), (2010, 400))], [(2010, 1200)]),
                 ramp(u + .1 * v, [(.5, "#1a2b66"), (.8, "#24598c"), (1, "#36a3a5")]), 260, .2, .5, (.8, .95, 1))


def save(layer, name):
    c, a = layer
    c = c * .86
    rng = np.random.default_rng(3)
    c = c + rng.normal(0, .005, (H, W, 1)) * a            # a little grain: no banding in the dark blues
    rgb = np.where(a > 1e-4, c / np.maximum(a, 1e-4), 0)
    px = np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)], -1)
    im = Image.fromarray((px * 255 + .5).astype("uint8"), "RGBA")
    if name == "wall-0.webp":
        im = im.convert("RGB")
    im.save(os.path.join(OUT, name), quality=90, method=4, alpha_quality=95)


def main():
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        layers = list(ex.map(paint, range(5)))
    flat = layers[0]
    for i, l in enumerate(layers):
        save(l, "wall-%d.webp" % i)
        flat = over(flat, l) if i else l
    px = np.clip(flat[0] * .86 + np.random.default_rng(5).normal(0, .005, (H, W, 1)), 0, 1)
    im = Image.fromarray((px * 255 + .5).astype("uint8")).crop((PAD, PAD, PAD + 1920, PAD + 1080))
    im.save(os.path.join(OUT, "wall.webp"), quality=90, method=4)
    g = im.resize((960, 540), Image.LANCZOS).filter(ImageFilter.GaussianBlur(15))
    a = np.asarray(g).astype(np.float32) / 255
    a = np.clip(a.mean(-1, keepdims=True) + (a - a.mean(-1, keepdims=True)) * 1.45, 0, 1) * .74 + .035
    a += np.random.default_rng(7).normal(0, .004, a.shape)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(os.path.join(OUT, "glass.webp"), quality=92, method=4)


if __name__ == "__main__":
    main()
