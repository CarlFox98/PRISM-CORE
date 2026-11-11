#!/usr/bin/env python3
"""
Synthesize the Kindling stinger's sound: paper, not a whoosh sample.

  python scripts/kindling-stinger-audio.py  ->  stingers/kindling-stinger.wav

Timed to the 1.2 s render (60 fps, cut at frame 36 = 600 ms):
  0.00-0.50  three sheets of card slide in: band-passed noise, one swell per
             sheet, each a little lower (ochre, rust, plum)
  0.50-0.53  they settle: a soft card-on-card tap
  0.66-1.15  they peel away: the same rustle, rising, with leaf flutter
Standard library only (wave + random), deterministic. 48 kHz stereo, peak -6 dBFS.
"""
import math, os, random, struct, wave

SR, DUR = 48000, 1.2
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stingers", "kindling-stinger.wav")
rng = random.Random(1111)
n = int(SR * DUR)
L = [0.0] * n; R = [0.0] * n

def bandnoise(start, dur, f_lo, f_hi, gain, pan=0.0, attack=0.4, sweep=1.0):
    """noise through a 2-pole band-pass whose centre sweeps from f_lo to f_hi"""
    i0, cnt = int(start * SR), int(dur * SR)
    x1 = x2 = y1 = y2 = 0.0
    for k in range(cnt):
        t = k / cnt
        fc = f_lo + (f_hi - f_lo) * (t ** sweep)
        q = 1.6
        w0 = 2 * math.pi * fc / SR; alpha = math.sin(w0) / (2 * q)
        b0, b2 = alpha, -alpha; a0 = 1 + alpha; a1 = -2 * math.cos(w0); a2 = 1 - alpha   # RBJ band-pass (0 dB peak)
        x = rng.uniform(-1, 1)
        y = (b0 * x + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1 = x1, x
        y2, y1 = y1, y
        env = (t / attack) if t < attack else (1 - (t - attack) / (1 - attack)) ** 1.6
        v = y * gain * env
        i = i0 + k
        if 0 <= i < n:
            L[i] += v * (1 - pan) ; R[i] += v * (1 + pan)

def flutter(start, dur, count, gain):
    for _ in range(count):
        t = start + rng.random() * dur
        bandnoise(t, rng.uniform(0.012, 0.03), 2500, 4500, gain * rng.uniform(0.4, 1), pan=rng.uniform(-0.7, 0.7), attack=0.2)

def tap(start, freq, gain):
    i0 = int(start * SR)
    for k in range(int(0.09 * SR)):
        t = k / SR
        v = gain * math.sin(2 * math.pi * freq * t) * math.exp(-t * 55) + gain * 0.5 * rng.uniform(-1, 1) * math.exp(-t * 180)
        L[i0 + k] += v; R[i0 + k] += v

# in: three sheets, right to left (pan +0.5 -> -0.2), each a beat later and a little lower
for i, (at, lo, hi) in enumerate([(0.00, 900, 2600), (0.05, 750, 2200), (0.10, 600, 1900)]):
    bandnoise(at, 0.42, hi, lo, 2.6 - i * 0.35, pan=0.45 - i * 0.2, attack=0.35, sweep=0.7)
flutter(0.02, 0.45, 26, 1.1)
tap(0.505, 140, 0.45); tap(0.52, 210, 0.2)
# out: front sheet first, rising, sliding off to the left
for i, (at, lo, hi) in enumerate([(0.66, 600, 2100), (0.71, 750, 2400), (0.76, 900, 2800)]):
    bandnoise(at, 0.40, lo, hi, 2.3 - i * 0.3, pan=-0.1 - i * 0.2, attack=0.55, sweep=1.4)
flutter(0.70, 0.42, 30, 1.0)

peak = max(max(abs(v) for v in L), max(abs(v) for v in R)) or 1
g = (10 ** (-6 / 20)) / peak
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b"".join(struct.pack("<hh", int(max(-1, min(1, l * g)) * 32767), int(max(-1, min(1, r * g)) * 32767)) for l, r in zip(L, R)))
print("wrote", OUT)
