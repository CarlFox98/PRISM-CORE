#!/usr/bin/env python3
"""
Synthesize the FoxOS sound effects. Every sound is built here from scratch
(struck-glass partials, soft plucks, filtered air, a small bright room), so
there is nothing sampled and nothing of Apple's in them.

Writes themes/foxos/sfx-*.ogg and stingers/foxos-stinger.ogg (Opus). Needs numpy, scipy and ffmpeg.

    python scripts/foxos-sounds.py
"""
import os
import subprocess

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "themes", "foxos")
SR = 48000
RNG = np.random.default_rng(98)

# A major pentatonic, the whole set shares it so overlapping sounds agree
N = {"A2": 110.0, "E3": 164.81, "A3": 220.0, "B3": 246.94, "C#4": 277.18, "E4": 329.63, "F#4": 369.99, "A4": 440.0, "B4": 493.88,
     "C#5": 554.37, "E5": 659.26, "F#5": 739.99, "A5": 880.0, "B5": 987.77, "C#6": 1108.73, "E6": 1318.51, "A6": 1760.0}


def T(d):
    return np.arange(int(SR * d)) / SR


def glass(f, d=1.4, bright=1.0):
    """a small struck glass: near-harmonic partials, the high ones die first"""
    t = T(d)
    s = np.zeros_like(t)
    for r, a, k in ((1, 1, 1), (2.003, .34, 1.7), (3.01, .17 * bright, 2.8), (4.23, .10 * bright, 4.5), (6.27, .05 * bright, 7)):
        s += a * np.sin(2 * np.pi * f * r * t + RNG.random()) * np.exp(-t * k * 4.2 / d)
    return s * np.minimum(1, t / .003)


def pad(f, d, a=.5, r=.9):
    t = T(d)
    s = sum(np.sin(2 * np.pi * f * (1 + c) * t + p) for c, p in ((0, 0), (.0021, 1), (-.0019, 2))) / 3
    s += .22 * np.sin(2 * np.pi * 2 * f * t) + .07 * np.sin(2 * np.pi * 3 * f * t)
    return s * np.clip(t / a, 0, 1) ** 1.5 * np.clip((d - t) / r, 0, 1) ** 1.6


def drop(f0, f1, d, k=9):
    """a pitched blip: the bubble"""
    t = T(d)
    f = f1 + (f0 - f1) * np.exp(-t * 34)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * k) * np.minimum(1, t / .002)


def air(d, lo, hi, peak=.4):
    """a breath of filtered noise whose band glides from lo to hi"""
    t = T(d)
    n = RNG.normal(0, 1, len(t))
    out = np.zeros_like(t)
    steps = 10
    for i in range(steps):
        c = lo * (hi / lo) ** (i / (steps - 1))
        sos = butter(2, [c * .7, min(c * 1.4, SR * .45)], "band", fs=SR, output="sos")
        w = np.clip(1 - np.abs(t / d * (steps - 1) - i), 0, 1)
        out += sosfilt(sos, n) * w
    e = np.where(t < d * peak, t / (d * peak), (d - t) / (d * (1 - peak)))
    return out * np.clip(e, 0, 1) ** 1.7


def mix(d, *parts):
    """parts: (start seconds, gain, pan -1..1, signal)"""
    out = np.zeros((int(SR * d), 2))
    for at, g, p, s in parts:
        i = int(at * SR)
        s = s[:max(0, len(out) - i)]
        out[i:i + len(s), 0] += s * g * np.cos((p + 1) * np.pi / 4)
        out[i:i + len(s), 1] += s * g * np.sin((p + 1) * np.pi / 4)
    return out


def room(x, wet=.2, d=1.1):
    t = T(d)
    sos = butter(1, [300, 7000], "band", fs=SR, output="sos")
    ir = np.stack([sosfilt(sos, RNG.normal(0, 1, len(t))) * np.exp(-t * 5.5 / d) for _ in range(2)], 1)
    ir /= np.sqrt((ir ** 2).sum(0))
    return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)


def save(name, x, peak, path=None):
    x = x / np.abs(x).max() * peak
    n = int(SR * .03)
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-c:a", "libopus", "-b:a", "112k", path or os.path.join(OUT, "sfx-%s.ogg" % name)], input=x.astype("<f4").tobytes())
    p.check_returncode()


def main():
    g, a = glass, air
    # startup: a low bloom, then three glasses climbing out of it
    save("boot", room(mix(3.6, (0, .5, 0, pad(N["A2"], 3.4, .25, 2.6)), (.02, .34, -.3, pad(N["E3"], 3.3, .35, 2.5)), (.05, .3, .3, pad(N["C#4"], 3.2, .5, 2.4)),
         (.1, .2, 0, pad(N["A4"], 3, .7, 2)), (.12, .22, -.35, g(N["A4"], 2.2)), (.3, .2, .35, g(N["E5"], 2.2)), (.5, .2, 0, g(N["B5"], 2.4, .6))), .34, 1.8), .62)
    # a window opens / the desktop arrives
    save("open", room(mix(.8, (0, .5, -.1, a(.34, 500, 3600, .55)), (.1, .3, .1, drop(420, 660, .3, 12)), (.13, .16, .2, g(N["E5"], .5, .4))), .18, .6), .34)
    # dock icon pops up; a chat bubble lands
    save("dock", mix(.16, (0, 1, 0, drop(300, 720, .14, 30))), .16)
    save("msg", room(mix(.4, (0, .8, 0, drop(980, 590, .16, 26)), (.05, .5, 0, drop(700, 880, .16, 24))), .1, .3), .24)
    # notification: two glasses, a fifth apart
    save("notify", room(mix(1.7, (0, .6, -.2, g(N["E5"], 1.3)), (.12, .62, .2, g(N["B5"], 1.5, .8)), (.12, .2, 0, g(N["E4"], 1.3, .3))), .26, 1.2), .46)
    # last ten seconds
    save("tick", mix(.14, (0, .9, 0, drop(1500, 1180, .09, 52)), (0, .3, 0, a(.03, 2500, 5000, .2))), .3)
    # we're live: a quick climb into a bright chord
    save("live", room(mix(3.2, (0, .5, 0, a(.6, 400, 5000, .85)), *[(.12 + i * .085, .34, (-1) ** i * .4, g(N[k], 1.9)) for i, k in enumerate(["A4", "C#5", "E5", "A5", "C#6", "E6"])],
         (.55, .3, -.2, pad(N["A3"], 2.5, .05, 2.2)), (.55, .26, .2, pad(N["E4"], 2.5, .05, 2.2)), (.55, .2, 0, pad(N["C#5"], 2.4, .05, 2.2))), .32, 1.7), .6)
    # a call put on hold: two soft notes down; the mic and camera switches
    save("hold", room(mix(1.6, (0, .5, -.15, g(N["C#5"], 1, .5)), (.19, .55, .15, g(N["A4"], 1.3, .5)), (.19, .2, 0, pad(N["A3"], 1.2, .05, 1))), .24, 1.1), .42)
    save("switch", mix(.12, (0, .8, 0, drop(820, 420, .05, 70)), (.035, .6, 0, drop(520, 900, .06, 60)), (0, .25, 0, a(.02, 2500, 5000, .2))), .3)
    # the shut down question: a wooden knock with a glass edge
    save("ask", room(mix(1.2, (0, .9, 0, drop(390, 262, .35, 13)), (0, .28, 0, g(N["A4"], .8, .5)), (.0, .1, 0, a(.05, 900, 2600, .2))), .24, .9), .5)
    # not responding: two dull thuds, a little flat
    save("error", room(mix(1.1, (0, .9, -.1, drop(210, 147, .4, 11)), (.17, .9, .1, drop(180, 124, .5, 9)), (0, .18, 0, g(233.1, .5, .2)), (.17, .18, 0, g(196, .7, .2))), .16, .7), .5)
    # back to normal
    save("fixed", room(mix(2, (0, .5, -.3, g(N["A4"], 1.4)), (.1, .5, 0, g(N["C#5"], 1.4)), (.2, .55, .3, g(N["A5"], 1.7)), (.2, .25, 0, pad(N["A3"], 1.6, .05, 1.4))), .28, 1.3), .5)
    # the stinger (3 s, cut at 1.42): sheets sweep in, the fox lands, sheets sweep out
    save("stinger", room(mix(3, (.05, .75, -.5, a(1.05, 240, 2600, .8)), (.98, .55, 0, drop(190, 92, .4, 9)), (.98, .3, -.2, g(N["A4"], 1.2)), (1.07, .28, .2, g(N["E5"], 1.2)),
         (1.66, .6, .5, a(1.1, 2600, 280, .2))), .2, 1), .5, os.path.join(os.path.dirname(os.path.dirname(OUT)), "stingers", "foxos-stinger.ogg"))
    print("wrote", len([f for f in os.listdir(OUT) if f.startswith("sfx-")]), "sounds")


if __name__ == "__main__":
    main()
