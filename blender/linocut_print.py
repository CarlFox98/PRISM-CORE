"""
PRISM Linocut Winter: the print rig. Carves, inks and prints every asset.

Run headless (builds everything from scratch, nothing to open first):
  blender --background --factory-startup --python blender/linocut_print.py -- <asset> [--preview] [--pulls N]
  (or: python -c "import bpy" builds with the bpy module the same way)

How a print is made, the way a relief printmaker does it:
  1. CARVE. Each ink colour is its own lino block (a heightfield, 1 = the
     uncut surface, 0 = the floor). The design is the uncut part, cut out
     with hand-wobbled edges. Detail is cut INTO it with V and U gouge
     strokes: tapered at entry and lift, one stroke at a time. Big open
     areas are cleared, but near the design edges the gouge leaves ridges
     standing, and the tallest of those catch ink. That is where the stray
     marks of a real linocut come from.
  2. INK. A brayer rolls ink across the block. Only surfaces near the top
     take ink, the coverage is streaky along the roll, and narrow ridges
     sometimes take it and sometimes don't.
  3. PRINT. Each pull is a fresh sheet of rice paper (fibres, tooth). Ink
     skips where the paper's tooth is low. Each block lands a little off
     register (a pixel or two, a fraction of a degree), so colours overlap
     or leave a sliver of paper, differently every pull. Overlapping inks
     overprint (they multiply, like real transparent relief inks).
  4. SCAN. Blender renders the paper and inks under flat scanner light with
     a faint rake so the paper tooth reads. The block itself is also built
     as real displaced geometry and rendered under raking light, mirrored
     the way a block is, for the contact sheet.

Output: blender/out/linocut/<asset>/pull_N.png (2x), block.png, contact.png
"""
import bpy, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ROOT = os.path.join(HERE, "out", "linocut")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ASSET = next((a for a in argv if not a.startswith("--") and not a.isdigit()), "printtest")
PREVIEW = "--preview" in argv
PULLS = int(argv[argv.index("--pulls") + 1]) if "--pulls" in argv else 3

PAPER = "#f1e8d6"
INKS = {"blue": "#1f3a5f", "red": "#b3261e", "black": "#1b1a1f"}
PRINT_ORDER = ["blue", "red", "black"]
INK_BODY = {"black": 0.13, "blue": 0.03}  # relief black is nearly opaque; it should read black on bare paper  # light to dark, the usual order

# ---------------------------------------------------------------- colour

def hexrgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

def to_lin(c):
    c = np.asarray(c, float); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

# ---------------------------------------------------------------- noise and filters

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def grid_sample(g, y, x):
    """Smooth bilinear lookup of grid g at float coords (wraps)."""
    gh, gw = g.shape
    y0 = np.floor(y).astype(int); x0 = np.floor(x).astype(int)
    fy = y - y0; fx = x - x0
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    y0 %= gh; x0 %= gw; y1 = (y0 + 1) % gh; x1 = (x0 + 1) % gw
    return (g[y0, x0] * (1 - fx) + g[y0, x1] * fx) * (1 - fy) + (g[y1, x0] * (1 - fx) + g[y1, x1] * fx) * fy

def noise(rng, shape, cy, cx, angle=0.0):
    """Value noise, cells cy x cx px, optionally rotated (for fibres and brayer streaks)."""
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if angle:
        ca, sa = math.cos(angle), math.sin(angle)
        xx, yy = xx * ca + yy * sa, -xx * sa + yy * ca
    g = rng.random((int(max(H, W) * 1.5 / cy) + 4, int(max(H, W) * 1.5 / cx) + 4)).astype(np.float32)
    return grid_sample(g, yy / cy + 2, xx / cx + 2)

def fbm(rng, shape, cell, octaves=4, aspect=1.0, angle=0.0):
    out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for _ in range(octaves):
        out += amp * noise(rng, shape, cell, cell * aspect, angle); tot += amp
        amp *= 0.5; cell = max(cell / 2, 1.5)
    return out / tot

def box_blur(a, r):
    r = int(r)
    if r < 1: return a
    for ax in (0, 1):
        p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge")
        c = np.cumsum(p, axis=ax, dtype=np.float64)
        sl_hi = [slice(None)] * 2; sl_lo = [slice(None)] * 2
        sl_hi[ax] = slice(2 * r + 1, None); sl_lo[ax] = slice(0, -2 * r - 1)
        a = ((c[tuple(sl_hi)] - c[tuple(sl_lo)]) / (2 * r + 1)).astype(np.float32)
    return a

def blur(a, r):
    if r < 0.5: return a
    k = max(1, int(round(r / 1.7)))
    for _ in range(3): a = box_blur(a, k)
    return a

# ---------------------------------------------------------------- drawing

def resample(pts, step, closed=True):
    pts = np.asarray(pts, float)
    if closed: pts = np.vstack([pts, pts[:1]])
    seg = np.hypot(*np.diff(pts, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
    n = max(int(L[-1] / step), 3)
    t = np.linspace(0, L[-1], n, endpoint=not closed)
    return np.column_stack([np.interp(t, L, pts[:, 0]), np.interp(t, L, pts[:, 1])])

def wobble(rng, pts, amp, wave=60.0, closed=True, step=3.0):
    """Hand-cut edge: resample densely, push each point along its normal by smooth 1D noise."""
    p = resample(pts, step, closed)
    n = len(p)
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    nrm = np.column_stack([-d[:, 1], d[:, 0]]); nrm /= np.hypot(*nrm.T)[:, None] + 1e-9
    k = max(int(n * step / wave), 2)
    g = rng.standard_normal(k + 3)
    u = np.linspace(0, k, n, endpoint=False) + 1
    i0 = np.floor(u).astype(int); f = u - i0; f = f * f * (3 - 2 * f)
    off = g[i0] * (1 - f) + g[i0 + 1] * f
    off += 0.25 * rng.standard_normal(n) * 0.35  # the knife's small chatter
    return p + nrm * (off * amp)[:, None]

def fill_poly(shape, pts):
    """Scanline even-odd fill. Returns a bool mask."""
    H, W = shape
    m = np.zeros(shape, bool)
    p = np.asarray(pts, float); q = np.roll(p, -1, 0)
    x1, y1, x2, y2 = p[:, 0], p[:, 1], q[:, 0], q[:, 1]
    ylo = max(int(np.floor(p[:, 1].min())), 0); yhi = min(int(np.ceil(p[:, 1].max())), H - 1)
    for y in range(ylo, yhi + 1):
        py = y + 0.5
        c = (y1 > py) != (y2 > py)
        if not c.any(): continue
        xs = np.sort(x1[c] + (py - y1[c]) * (x2[c] - x1[c]) / (y2[c] - y1[c]))
        for a, b in zip(xs[0::2], xs[1::2]):
            a = max(int(math.ceil(a - 0.5)), 0); b = min(int(math.floor(b - 0.5)), W - 1)
            if b >= a: m[y, a:b + 1] = True
    return m

def stroke_field(shape, pts, width, profile="V", taper=(0.18, 0.12)):
    """Groove depth (0..1) of one gouge stroke along a polyline.
    Width tapers in at the entry and out at the lift, like a real cut."""
    H, W = shape
    p = np.asarray(pts, float)
    seg = np.hypot(*np.diff(p, axis=0).T); Ltot = seg.sum() + 1e-9
    L0 = np.concatenate([[0], np.cumsum(seg)])
    x0, y0 = int(max(p[:, 0].min() - width - 2, 0)), int(max(p[:, 1].min() - width - 2, 0))
    x1, y1 = int(min(p[:, 0].max() + width + 3, W)), int(min(p[:, 1].max() + width + 3, H))
    if x1 <= x0 or y1 <= y0: return None, None
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
    best = np.full(yy.shape, np.inf, np.float32); tt = np.zeros(yy.shape, np.float32)
    for i in range(len(p) - 1):
        ax, ay = p[i]; bx, by = p[i + 1]; dx, dy = bx - ax, by - ay
        ll = dx * dx + dy * dy + 1e-9
        u = np.clip(((xx - ax) * dx + (yy - ay) * dy) / ll, 0, 1)
        d = np.hypot(xx - (ax + u * dx), yy - (ay + u * dy))
        sel = d < best; best = np.where(sel, d, best)
        tt = np.where(sel, (L0[i] + u * seg[i]) / Ltot, tt)
    tin, tout = taper
    wt = width * np.minimum(smoothstep(0, tin, tt) * 0.8 + 0.2, smoothstep(1, 1 - tout, tt) * 0.9 + 0.1)
    r = np.clip(best / np.maximum(wt, 0.3), 0, 1)
    depth = (1 - r) if profile == "V" else np.sqrt(np.clip(1 - r * r, 0, 1))
    depth = np.where(best < wt, depth, 0).astype(np.float32)
    return (slice(y0, y1), slice(x0, x1)), depth

class Block:
    """One lino block for one ink, in PRINT space (the block is its mirror)."""
    def __init__(self, shape, rng, s):
        self.shape, self.rng, self.s = shape, rng, s
        self.ink = np.zeros(shape, bool)        # uncut design
        self.h = None

    # design (uncut) ------------------------------------------------
    def add(self, pts, amp=2.2, wave=55):
        self.ink |= fill_poly(self.shape, wobble(self.rng, pts, amp * self.s, wave * self.s))

    def add_disc(self, cx, cy, r, amp=2.0):
        a = np.linspace(0, 2 * math.pi, 90, endpoint=False)
        self.add(np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)]), amp)

    def add_line(self, pts, w):
        """A standing ridge of ink left between cuts (a drawn line)."""
        sl, d = stroke_field(self.shape, wobble(self.rng, pts, 1.2 * self.s, 40 * self.s, closed=False), w * self.s, "U", (0.25, 0.25))
        if sl: self.ink[sl] |= d > 0.35

    def remove(self, pts, amp=2.0):
        self.ink &= ~fill_poly(self.shape, wobble(self.rng, pts, amp * self.s))

    def remove_disc(self, cx, cy, r):
        a = np.linspace(0, 2 * math.pi, 90, endpoint=False)
        self.remove(np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)]))

    # carving -------------------------------------------------------
    def finish_design(self, clear_band=26, ridge_spacing=7.5, ridge_angle=0.0, ridge_keep=0.55):
        """Cut away everything that isn't design. Close to the design the gouge
        leaves parallel ridges standing; further out the floor is cleared."""
        s, rng = self.s, self.rng
        h = self.ink.astype(np.float32)
        near = blur(self.ink.astype(np.float32), clear_band * s * 0.7)
        band = smoothstep(0.02, 0.35, near) * (~self.ink)
        H, W = self.shape
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ca, sa = math.cos(ridge_angle), math.sin(ridge_angle)
        proj = (-xx * sa + yy * ca) / (ridge_spacing * s)
        phase = proj + 0.6 * noise(rng, self.shape, 90 * s, 90 * s)
        ridge = (0.5 + 0.5 * np.cos(2 * math.pi * phase)) ** 6
        broken = smoothstep(0.35, 0.6, noise(rng, self.shape, 9 * s, 34 * s, ridge_angle))
        remnant = ridge * broken * band * (ridge_keep + (1 - ridge_keep) * noise(rng, self.shape, 40 * s, 40 * s))
        self.h = np.maximum(h, np.clip(remnant * 1.08, 0, 1))

    def cut(self, pts, width, depth=1.0, profile="V", clip=None):
        """One gouge stroke (in px of the 2x canvas, scaled by s)."""
        sl, d = stroke_field(self.shape, pts, width * self.s, profile)
        if sl is None: return
        if clip is not None: d = d * clip[sl]
        self.h[sl] = np.minimum(self.h[sl], 1 - depth * d)

# ---------------------------------------------------------------- inking and printing

def ink_pull(block, rng, tooth, s, body=0.0):
    """Brayer the block and print it onto a sheet. Returns ink density 0..1."""
    hp = blur(block.h, 0.7 * s)
    cov = smoothstep(0.80, 0.93, hp)
    shape = block.h.shape
    # the brayer rolls left to right: density streaks along the roll, with a
    # slow swell where the roller was recharged
    mottle = fbm(rng, shape, 70 * s, 4, aspect=2.5)
    swell = noise(rng, shape, 420 * s, 900 * s)
    dens = 0.82 + body + 0.16 * (mottle - 0.5) * 2 * 0.6 + 0.07 * swell
    # ink starves on the paper's low tooth: pinholes in solids, speckle at edges
    take = smoothstep(0.20, 0.42, tooth + 0.55 * (dens - 0.85) + 0.25 * cov)
    return np.clip(cov * np.minimum(dens, 1.0) * take, 0, 1)

def paper_sheet(rng, shape, s):
    """Rice paper: mottled, with long meandering kozo fibres. Returns (albedo_rgb, height)."""
    mott = fbm(rng, shape, 140 * s, 4)
    fib = np.zeros(shape, np.float32)
    for k in range(5):
        ang = rng.uniform(0, math.pi)
        n = noise(rng, shape, 22 * s, 260 * s, ang)
        fib += 1 - smoothstep(0.0, 0.018, np.abs(n - 0.5))
    fine = fbm(rng, shape, 3.0 * s, 2)
    height = np.clip(0.5 + 0.35 * (fine - 0.5) + 0.22 * fib + 0.15 * (mott - 0.5), 0, 1)
    base = hexrgb(PAPER)
    shade = 1 + 0.035 * (mott - 0.5) + 0.03 * fib - 0.02 * (fine - 0.5)
    alb = np.clip(base[None, None, :] * shade[..., None], 0, 1)
    alb[..., 2] -= 0.012 * fib  # fibres read faintly warmer
    return alb.astype(np.float32), height.astype(np.float32)

# ---------------------------------------------------------------- the assets

def path_points(fn, n):
    return np.array([fn(t) for t in np.linspace(0, 1, n)])

def fox_print(blk, cx, cy, ang, sc):
    """One fox paw print: a chevron heel pad and four oval toes, toes forward."""
    ca, sa = math.cos(ang), math.sin(ang)
    def place(px, py):
        return cx + (px * ca - py * sa) * sc, cy + (px * sa + py * ca) * sc
    a = np.linspace(0, 2 * math.pi, 22, endpoint=False)
    def blob(px, py, rx, ry):
        blk.add([place(px + rx * math.cos(t), py + ry * math.sin(t)) for t in a], amp=0.5 * sc, wave=8)
    # heel: a rounded chevron
    heel = [(-12, -7), (-2, -9), (3, -5), (0, 0), (3, 5), (-2, 9), (-12, 7), (-15, 0)]
    blk.add([place(x, y) for x, y in heel], amp=0.5 * sc, wave=8)
    blob(9, -7.5, 4.6, 3.6); blob(9, 7.5, 4.6, 3.6)
    blob(16, -2.8, 4.4, 3.3); blob(16, 2.8, 4.4, 3.3)

def bough(rng, px, y0, side, L, T, droop):
    """One pine bough as a carver would draw it: thick at the trunk, a slight
    lift then a droop to the tip, with ragged hanging needle clumps underneath."""
    n = 26
    up, lo = [], []
    for i in range(n + 1):
        q = i / n
        cx = px + side * L * q
        cy = y0 - L * 0.10 * math.sin(math.pi * q * 0.8) + droop * q ** 2.2
        th = T * (1 - q) ** 0.55 + 3
        up.append((cx, cy - th * 0.32))
        tooth = th * rng.uniform(0.1, 0.4) if (i % 3 == 1 and 0.2 < q < 0.95) else 0
        lo.append((cx - side * th * 0.15 * (tooth > 0), cy + th * 0.68 + tooth))
    return up + lo[::-1], [(px + side * L * q * 0.92, y0 - L * 0.10 * math.sin(math.pi * q * 0.74) + droop * (q * 0.92) ** 2.2) for q in np.linspace(0.05, 1, 12)]

def asset_printtest(shape, rng, s):
    """One pine on a snowy ridge, a low winter sun, the fox's tracks
    leading in, and a sprig of holly in the corner. Exercises every
    ink, both gouge profiles, line work, solids and fine detail."""
    H, W = shape
    S = lambda v: v * s
    horizon = S(860)
    blocks = {k: Block(shape, rng, s) for k in INKS}
    blue, red, black = blocks["blue"], blocks["red"], blocks["black"]

    # --- RED: the sun, carved with a loose hand-cut spiral
    sun = (S(560), S(380), S(165))
    red.add_disc(*sun, amp=2.6)
    berries = [(S(1868), S(1415), S(24)), (S(1910), S(1399), S(22)), (S(1892), S(1447), S(23)), (S(1844), S(1455), S(18))]
    for b in berries: red.add_disc(*b, amp=1.0)
    red.finish_design(clear_band=18, ridge_spacing=8, ridge_angle=0.3)
    th0 = rng.uniform(0, 6.28)
    for arc in range(5):
        r0 = 0.22 + arc * 0.15
        a0 = th0 + arc * 2.1 + rng.uniform(-0.4, 0.4); span = rng.uniform(2.2, 4.4)
        t = np.linspace(a0, a0 + span, 30)
        rr = r0 + 0.05 * (t - a0) / span + 0.012 * np.sin(t * 5 + arc)
        red.cut(np.column_stack([sun[0] + sun[2] * rr * np.cos(t), sun[1] + sun[2] * rr * np.sin(t)]), 3.6 + arc * 0.5, 1.0, "U")
    for (bx, by, br) in berries:
        t = np.linspace(3.5, 4.7, 6)
        red.cut(np.column_stack([bx + br * 0.55 * np.cos(t), by + br * 0.55 * np.sin(t)]), 3.0, 1.0, "U")

    # --- BLUE: sky toned by wave-following gouges, far ridge with pines, snow shadows
    xs = np.linspace(-20, W + 20, 80)
    ridge_y = horizon + S(40) * np.sin(xs / S(260) + 1.3) + S(22) * np.sin(xs / S(97)) - S(20)
    far = np.zeros(shape, bool)
    for k in range(26):
        fx = rng.uniform(S(60), W - S(60)); fy = np.interp(fx, xs, ridge_y) + S(10)
        fh = rng.uniform(S(55), S(120)); fw = fh * rng.uniform(0.26, 0.34)
        pts = [(fx, fy - fh)]
        for j in range(1, 5):  # little stepped boughs, right side down then left side up
            q = j / 4; pts += [(fx + fw * q * 0.7, fy - fh * (1 - q) + S(4)), (fx + fw * q, fy - fh * (1 - q) + S(9))]
        pts += [(fx - x + 2 * (fx - fx), y) for (x, y) in []]
        left = [(2 * fx - x, y) for (x, y) in pts[1:][::-1]]
        poly = pts + left
        far |= fill_poly(shape, wobble(rng, poly, 0.7 * s, 10 * s))
    below = np.zeros(shape, bool)
    below |= fill_poly(shape, [(-20, H + 20)] + [(x, y) for x, y in zip(xs, ridge_y)] + [(W + 20, H + 20)])
    blue.add([(-20, -20), (W + 20, -20)] + [(x, y + S(36)) for x, y in zip(xs[::-1], ridge_y[::-1])], amp=1.6)
    blue.ink |= far
    blue.remove_disc(sun[0], sun[1], sun[2] * 0.95)  # a slim overprint ring when registration drifts
    blue.add([(S(1180), S(1262)), (S(1420), S(1236)), (S(1700), S(1240)), (S(1930), S(1275)), (S(1700), S(1300)), (S(1300), S(1296))], amp=3.5)
    # drifts: short swells of line, some doubled, the way snow lies
    for k in range(11):
        y = S(950) + k * S(52) + rng.uniform(-S(14), S(14)); y *= 1
        xa = rng.uniform(-S(60), W - S(500)); ln = rng.uniform(S(240), S(720)) * (0.6 + k / 14)
        bow = rng.uniform(S(6), S(16)) * (1 if k % 2 else -1)
        pts = [(x, y + bow * math.sin(math.pi * (x - xa) / ln)) for x in np.linspace(xa, xa + ln, 24)]
        blue.add_line(pts, 2.2 + k * 0.45)
        if rng.random() < 0.4:
            blue.add_line([(x + S(40), y2 + S(11)) for x, y2 in pts[3:-6]], 1.8 + k * 0.3)
    # the fox's trail, and a blue hollow pressed under every print
    track = path_points(lambda t: (S(120) + t * S(1060) + S(70) * math.sin(t * 3), S(1490) - t * S(260) - S(60) * math.sin(t * 2.2)), 400)
    marks = []; t = 0.0
    while t < 0.97:
        i = int(t * 399); x, y = track[i]; j = min(i + 3, 399)
        ang = math.atan2(track[j][1] - y, track[j][0] - x) + rng.normal(0, 0.12)
        sc = S(2.2) * (1 - 0.55 * t)
        side = 1 if len(marks) % 2 else -1
        marks.append((x - math.sin(ang) * side * 9 * sc, y + math.cos(ang) * side * 9 * sc, ang, sc))
        t += 0.052 * (1 - 0.5 * t) * rng.uniform(0.9, 1.1)
    for (x, y, ang, sc) in marks:
        a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        blue.add([(x + 3 * sc + 17 * sc * math.cos(q) * abs(math.cos(ang)) + 10 * sc * math.cos(q) * abs(math.sin(ang)), y + 5 * sc + 9 * sc * math.sin(q)) for q in a], amp=0.8 * sc, wave=12)
    blue.finish_design(clear_band=30, ridge_spacing=7, ridge_angle=0.05)
    # sky: cuts follow one slow wave that drifts as it goes down, lens shaped,
    # sparse up top (deep blue) and crowding toward the ridge (pale)
    sky_clip = (~far & ~below).astype(np.float32)
    y = S(8)
    while y < horizon + S(40):
        frac = min(y / horizon, 1) ** 1.35
        x = rng.uniform(-S(300), 0)
        while x < W:
            ln = S(rng.lognormal(math.log(170), 0.55)) * (0.6 + 0.8 * frac)
            if rng.random() < 0.22 + 0.68 * frac:
                yy = y + rng.normal(0, S(2))
                ph = y / S(140) + 0.8 * math.sin(y / S(310))
                pts = [(xx, yy + S(9) * math.sin(xx / S(380) + ph) + S(2) * math.sin(xx / S(61))) for xx in np.linspace(x, x + ln, 12)]
                sl, d = stroke_field(shape, pts, S(2.0 + 4.4 * frac) * rng.uniform(0.75, 1.2), "V", (0.42, 0.48))
                if sl:
                    blue.h[sl] = np.minimum(blue.h[sl], 1 - d * sky_clip[sl])
            x += ln + S(rng.lognormal(math.log(70), 0.7)) * (1.3 - frac)
        y += S(12.5) * rng.uniform(0.8, 1.2)
    # snow catching light along the far ridge crest
    blue.cut([(x, y + S(9)) for x, y in zip(xs, ridge_y)], 3.0, 1.0, "U", clip=(~far).astype(np.float32))
    for k in range(8):  # hatching inside the pine shadow, so it reads as a mid-tone
        yk = S(1252) + k * S(6.5)
        blue.cut([(S(1260) + k * S(10), yk), (S(1500), yk - S(2)), (S(1860) - k * S(18), yk + S(3))], 1.7, 1.0)

    # --- BLACK: the pine (boughs, not tiers), its snow, the tracks, holly
    px, base, top = S(1440), S(1262), S(290)
    blk = black
    snow_caps, needle_lines = [], []
    blk.add([(px, top - S(30)), (px + S(9), top + S(40)), (px - S(9), top + S(40))], amp=1.0, wave=10)  # leader
    nb = 24
    blk.add([(px, top + S(10)), (px + S(150), base - S(150)), (px + S(60), base - S(70)), (px - S(60), base - S(70)), (px - S(150), base - S(150))], amp=4, wave=40)  # dense heart of the tree
    for i in range(nb):
        f = i / (nb - 1)
        y0 = top + (base - top - S(90)) * f ** 0.92 + rng.uniform(-S(6), S(6))
        for side in (-1, 1):
            L = (S(50) + S(320) * f ** 0.9) * rng.uniform(0.85, 1.1)
            T = S(34) + S(46) * f
            poly, spine = bough(rng, px, y0 + (S(14) if side > 0 else 0), side, L, T, S(40) + S(60) * f)
            blk.add(poly, amp=1.4, wave=18)
            snow_caps.append([(x, y - T * 0.22) for x, y in spine[2:]])
            needle_lines.append((spine, T, side, f))
    blk.add([(px - S(16), base - S(80)), (px + S(16), base - S(80)), (px + S(24), base + S(10)), (px - S(26), base + S(12))], amp=1.5)
    for (x, y, ang, sc) in marks:
        fox_print(blk, x, y, ang, sc)
    def leaf(cx, cy, ang, ln, wd):
        pts = []
        for side in (1, -1):
            for k in range(9):
                q = k / 8 if side == 1 else 1 - k / 8
                w = wd * math.sin(math.pi * q) ** 0.8 * (1.22 if k % 2 else 0.72)
                pts.append((q * ln, side * w + S(10) * math.sin(q * 3)))
        ca, sa = math.cos(ang), math.sin(ang)
        blk.add([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], amp=1.2, wave=18)
        return [(cx + q * ln * 0.88 * ca - S(10) * math.sin(q * 3) * sa, cy + q * ln * 0.88 * sa + S(10) * math.sin(q * 3) * ca) for q in np.linspace(0.1, 1, 10)]
    veins = [leaf(S(1880), S(1430), a, S(l), S(w)) for a, l, w in [(-2.55, 270, 58), (-1.05, 250, 54), (2.7, 220, 50), (0.35, 200, 46)]]
    blk.finish_design(clear_band=34, ridge_spacing=8.5, ridge_angle=0.4)
    for v in veins: blk.cut(v, 3.2, 1.0, "V")
    # needles: V cuts running out along each bough, denser on the sunny (left) side
    for spine, T, side, f in needle_lines:
        n = int((8 if side < 0 else 4) * (0.6 + f))
        sp = np.array(spine)
        for k in range(n):
            q = rng.uniform(0.15, 0.95); i = min(int(q * (len(sp) - 1)), len(sp) - 2)
            x0, y0 = sp[i]; dx, dy = sp[i + 1] - sp[i]; dl = math.hypot(dx, dy) + 1e-9
            off = rng.uniform(-0.15, 0.55) * T * (1 - q * 0.6)
            ln = S(rng.uniform(26, 70)) * (0.7 + f * 0.6)
            ang = math.atan2(dy, dx) + rng.uniform(0.15, 0.55)
            blk.cut([(x0, y0 + off), (x0 + math.cos(ang) * ln * 0.5, y0 + off + math.sin(ang) * ln * 0.5 + S(2)), (x0 + math.cos(ang) * ln, y0 + off + math.sin(ang) * ln + S(6))], rng.uniform(1.6, 2.8), 1.0, "V")
    # snow lying along the top of each bough (U gouge), broken where it slid off
    for cap in snow_caps:
        k0 = int(rng.integers(0, 3)); k1 = len(cap) - int(rng.integers(0, 4))
        blk.cut(cap[k0:k1], 4.8, 1.0, "U")
    blk.cut([(px - S(7), base - S(75)), (px - S(4), base + S(6))], 2.2, 1.0)
    return blocks


# ---------------------------------------------------------------- reusable motifs (scene assets)
# Coordinates are in 1920x1080 design space; S() maps them to the canvas.

def ridge_line(W, S, rng, base, amp1=34, amp2=16, n=110):
    xs = np.linspace(-20, W + 20, n)
    ph1, ph2 = rng.uniform(0, 6.28, 2)
    ys = S(base) + S(amp1) * np.sin(xs / S(240) + ph1) + S(amp2) * np.sin(xs / S(90) + ph2)
    return xs, ys

def far_pines(rng, shape, s, S, xs, ys, count, hmin, hmax, avoid=None):
    far = np.zeros(shape, bool)
    for k in range(count):
        fx = rng.uniform(S(10), shape[1] - S(10))
        if avoid and any(a <= fx <= b for a, b in avoid): continue
        fy = np.interp(fx, xs, ys) + S(6)
        fh = S(rng.uniform(hmin, hmax)); fw = fh * rng.uniform(0.26, 0.34)
        pts = [(fx, fy - fh)]
        for j in range(1, 5):
            q = j / 4; pts += [(fx + fw * q * 0.7, fy - fh * (1 - q) + S(2)), (fx + fw * q, fy - fh * (1 - q) + S(5))]
        poly = pts + [(2 * fx - x, y) for (x, y) in pts[1:][::-1]]
        far |= fill_poly(shape, wobble(rng, poly, 0.7 * s, 10 * s))
    return far

def sky_cuts(blk, rng, shape, s, S, horizon, clip, dense_top=0.22, amount=1.0, slope=0.0):
    """Tone the sky with wave-following lens cuts: few up top, crowding toward the horizon."""
    W = shape[1]
    y = S(4)
    while y < horizon + S(20):
        frac = min(y / horizon, 1) ** 1.35
        x = rng.uniform(-S(300), 0)
        while x < W:
            ln = S(rng.lognormal(math.log(85), 0.55)) * (0.6 + 0.8 * frac)
            if rng.random() < (dense_top + (0.9 - dense_top) * frac) * amount:
                yy = y + rng.normal(0, S(1))
                ph = y / S(70) + 0.8 * math.sin(y / S(155))
                pts = [(xx, yy + slope * (xx - x) + S(4.5) * math.sin(xx / S(190) + ph) + S(1) * math.sin(xx / S(30))) for xx in np.linspace(x, x + ln, 12)]
                sl, d = stroke_field(shape, pts, (2.0 + 4.4 * frac) * rng.uniform(0.75, 1.2) * s, "V", (0.42, 0.48))
                if sl: blk.h[sl] = np.minimum(blk.h[sl], 1 - d * clip[sl])
            x += ln + S(rng.lognormal(math.log(35), 0.7)) * (1.3 - frac)
        y += 12.5 * s * rng.uniform(0.8, 1.2)

def spruce(blk, rng, s, S, px, base, top, sunny=-1, snow=1.0):
    """A full spruce as boughs. Adds the design now; returns carve() to run after finish_design."""
    k = (base - top) / S(486)
    caps, needles = [], []
    blk.add([(px, top - S(15) * k), (px + S(5) * k, top + S(20) * k), (px - S(5) * k, top + S(20) * k)], amp=1.0, wave=10)
    blk.add([(px, top + S(5) * k), (px + S(75) * k, base - S(75) * k), (px + S(30) * k, base - S(35) * k), (px - S(30) * k, base - S(35) * k), (px - S(75) * k, base - S(75) * k)], amp=3, wave=40)
    nb = max(10, int(24 * min(k, 1.3)))
    for i in range(nb):
        f = i / (nb - 1)
        y0 = top + (base - top - S(45) * k) * f ** 0.92 + rng.uniform(-S(3), S(3)) * k
        for side in (-1, 1):
            L = (S(25) + S(140) * f ** 0.9) * k * rng.uniform(0.85, 1.1)
            T = (S(17) + S(23) * f) * k
            poly, spine = bough(rng, px, y0 + (S(7) * k if side > 0 else 0), side, L, T, (S(20) + S(30) * f) * k)
            blk.add(poly, amp=1.4, wave=18)
            caps.append(([(x, y - T * 0.22) for x, y in spine[2:]], T))
            needles.append((spine, T, side, f))
    blk.add([(px - S(8) * k, base - S(40) * k), (px + S(8) * k, base - S(40) * k), (px + S(12) * k, base + S(5) * k), (px - S(13) * k, base + S(6) * k)], amp=1.5)
    def carve():
        for spine, T, side, f in needles:
            n = int((6 if side == sunny else 2) * (0.6 + f) * min(k, 1.0))
            sp = np.array(spine)
            for _ in range(n):
                q = rng.uniform(0.15, 0.95); i = min(int(q * (len(sp) - 1)), len(sp) - 2)
                x0, y0 = sp[i]; dx, dy = sp[i + 1] - sp[i]
                off = rng.uniform(-0.15, 0.55) * T * (1 - q * 0.6)
                ln = min(S(rng.uniform(13, 35)) * (0.7 + f * 0.6) * k, T * 0.62)
                ang = math.atan2(dy, dx) + rng.uniform(0.15, 0.55)
                blk.cut([(x0, y0 + off), (x0 + math.cos(ang) * ln * 0.5, y0 + off + math.sin(ang) * ln * 0.5 + S(1)), (x0 + math.cos(ang) * ln, y0 + off + math.sin(ang) * ln + S(3))], rng.uniform(1.6, 2.8) * min(1.2, max(k, 0.6)), 1.0, "V")
        if snow > 0:
            for cap, T in caps:
                if rng.random() > snow: continue
                k0 = int(rng.integers(0, 3)); k1 = len(cap) - int(rng.integers(0, 4))
                blk.cut(cap[k0:k1], 4.6 * min(1.0, max(k, 0.55)), 1.0, "U")
        blk.cut([(px - S(3.5) * k, base - S(37) * k), (px - S(2) * k, base + S(3) * k)], 2.2, 1.0)
    return carve

def trail(rng, S, fn, n_steps, sc0, sc1, spacing=0.05):
    track = path_points(fn, 400); marks = []; t = 0.0
    while t < 0.985 and len(marks) < n_steps:
        i = int(t * 399); x, y = track[i]; j = min(i + 3, 399)
        ang = math.atan2(track[j][1] - y, track[j][0] - x) + rng.normal(0, 0.1)
        sc = sc0 + (sc1 - sc0) * t
        side = 1 if len(marks) % 2 else -1
        marks.append((x - math.sin(ang) * side * 9 * sc, y + math.cos(ang) * side * 9 * sc, ang, sc))
        t += spacing * (sc / sc0) ** 0.8 * rng.uniform(0.9, 1.1)
    return marks

def hollows(blue, marks):
    for (x, y, ang, sc) in marks:
        a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        blue.add([(x + 3 * sc + 17 * sc * math.cos(q) * abs(math.cos(ang)) + 10 * sc * math.cos(q) * abs(math.sin(ang)), y + 5 * sc + 9 * sc * math.sin(q)) for q in a], amp=0.8 * sc, wave=12)

def drifts(blue, rng, S, y0, y1, n, xmin, xmax, wmin=2.2, wmax=6.5):
    for k in range(n):
        f = k / max(n - 1, 1)
        y = y0 + (y1 - y0) * f + rng.uniform(-S(7), S(7))
        ln = S(rng.uniform(120, 360)) * (0.6 + f * 0.8)
        xa = rng.uniform(xmin, xmax - ln)
        bow = S(rng.uniform(3, 8)) * (1 if k % 2 else -1)
        pts = [(x, y + bow * math.sin(math.pi * (x - xa) / ln)) for x in np.linspace(xa, xa + ln, 24)]
        blue.add_line(pts, wmin + (wmax - wmin) * f)
        if rng.random() < 0.4:
            blue.add_line([(x + S(20), yy + S(6)) for x, yy in pts[3:-6]], (wmin + (wmax - wmin) * f) * 0.75)

def asset_startingsoon(shape, rng, s):
    """Starting Soon, dusk. The sun is going down behind the far ridge; a stand
    of spruce on the left (chat-column scenery, nothing but print there); the
    fox's tracks cross the snow from under the chat and stop where the fox
    stands (x 1150-1330, y 700-800: the sprite lands there at checkpoint 3)."""
    H, W = shape
    S = lambda v: v * 2 * s
    blocks = {k: Block(shape, rng, s) for k in INKS}
    blue, red, black = blocks["blue"], blocks["red"], blocks["black"]
    xs, ys = ridge_line(W, S, rng, 672, 26, 12)
    below = fill_poly(shape, [(-20, H + 20)] + list(zip(xs, ys)) + [(W + 20, H + 20)])

    # RED: the low sun, half down behind the ridge, a loose carved spiral
    sun = (S(1385), S(688), S(104))
    red.add_disc(*sun, amp=2.6)
    red.ink &= ~below
    # holly berries (bottom left)
    berries = [(S(1398), S(1030), S(12)), (S(1422), S(1024), S(11.5)), (S(1410), S(1050), S(12)), (S(1386), S(1052), S(9.5))]
    for b in berries: red.add_disc(*b, amp=1.0)
    red.finish_design(clear_band=16, ridge_spacing=8, ridge_angle=0.3)
    th0 = rng.uniform(0, 6.28)
    for arc in range(5):
        r0 = 0.22 + arc * 0.15; a0 = th0 + arc * 2.1 + rng.uniform(-0.4, 0.4); span = rng.uniform(2.2, 4.4)
        t = np.linspace(a0, a0 + span, 30)
        rr = r0 + 0.05 * (t - a0) / span + 0.012 * np.sin(t * 5 + arc)
        red.cut(np.column_stack([sun[0] + sun[2] * rr * np.cos(t), sun[1] + sun[2] * rr * np.sin(t)]), 4.4 + arc * 0.6, 1.0, "U")

    # BLUE: sky, the far ridge and its pines, snow shadows, drifts, track hollows
    far = far_pines(rng, shape, s, S, xs, ys, 46, 26, 62, avoid=[(S(1270), S(1500))])
    blue.add([(-20, -20), (W + 20, -20)] + [(x, y + S(20)) for x, y in zip(xs[::-1], ys[::-1])], amp=1.6)
    blue.ink |= far
    a = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    disc = fill_poly(shape, wobble(rng, np.column_stack([sun[0] + sun[2] * 0.95 * np.cos(a), sun[1] + sun[2] * 0.95 * np.sin(a)]), 2 * s))
    ridge_band = fill_poly(shape, [(-20, H + 20)] + [(x, y - S(1)) for x, y in zip(xs, ys)] + [(W + 20, H + 20)])
    blue.ink &= ~(disc & ~ridge_band)
    # shadows of the spruce stand, long and blue toward the viewer-right (sun is low, right)
    for (x0, y0, ln) in [(S(212), S(1000), S(240)), (S(470), S(905), S(170)), (S(628), S(822), S(120))]:
        blue.add([(x0 + S(30), y0 - S(4)), (x0 - ln * 0.5, y0 + S(2)), (x0 - ln, y0 + S(9)), (x0 - ln * 0.6, y0 + S(13)), (x0 + S(20), y0 + S(8))], amp=1.8)
    drifts(blue, rng, S, S(720), S(1060), 16, -S(40), W + S(40))
    marks = trail(rng, S, lambda t: (S(380) + t * S(720) + S(50) * math.sin(t * 2.6), S(1070) - t * S(295) - S(30) * math.sin(t * 3.1)), 40, 2 * s * 1.25, 2 * s * 0.62, 0.042)
    # the tracks are printed on their own sheet (blocks "pr_*"): the engine
    # reveals them one by one behind the trotting fox
    prints = {k: Block(shape, rng, s) for k in INKS}
    hollows(prints["blue"], marks)
    blue.finish_design(clear_band=26, ridge_spacing=7, ridge_angle=0.05)
    sky_clip = (~far & ~below).astype(np.float32)
    # leave the block uncut behind the reversed lettering (kicker, title, lede):
    # a soft-edged reserve, so a few cuts still run into it like a carver's would
    reserve = fill_poly(shape, wobble(rng, [(S(782), S(70)), (S(1330), S(70)), (S(1340), S(420)), (S(782), S(424))], 6 * s, 80 * s)).astype(np.float32)
    sky_clip *= 1 - blur(reserve, 22 * s) * 0.97
    sky_cuts(blue, rng, shape, s, S, S(672), sky_clip)
    blue.cut([(x, y + S(5)) for x, y in zip(xs, ys)], 3.0, 1.0, "U", clip=(~far).astype(np.float32))

    # BLACK: the spruce stand, prints, holly leaves
    carves = [spruce(black, rng, s, S, S(225), S(1000), S(150), sunny=1),
              spruce(black, rng, s, S, S(495), S(908), S(405), sunny=1),
              spruce(black, rng, s, S, S(640), S(822), S(560), sunny=1, snow=0.7)]
    for (x, y, ang, sc) in marks: fox_print(prints["black"], x, y, ang, sc)
    for b in prints.values(): b.finish_design(clear_band=4, ridge_spacing=6, ridge_keep=0.0)
    asset_startingsoon.layers = {"prints": prints}
    asset_startingsoon.meta = {"prints": [{"x": round(x / (2 * s), 1), "y": round(y / (2 * s), 1), "a": round(ang, 3), "r": round(32 * sc / (2 * s), 1)} for (x, y, ang, sc) in marks]}
    veins = []
    def leaf(cx, cy, ang, ln, wd):
        pts = []
        for side in (1, -1):
            for k in range(9):
                q = k / 8 if side == 1 else 1 - k / 8
                w = wd * math.sin(math.pi * q) ** 0.8 * (1.22 if k % 2 else 0.72)
                pts.append((q * ln, side * w + S(5) * math.sin(q * 3)))
        ca, sa = math.cos(ang), math.sin(ang)
        black.add([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], amp=1.2, wave=18)
        return [(cx + q * ln * 0.88 * ca - S(5) * math.sin(q * 3) * sa, cy + q * ln * 0.88 * sa + S(5) * math.sin(q * 3) * ca) for q in np.linspace(0.1, 1, 10)]
    veins = [leaf(S(1410), S(1028), a, S(l), S(w)) for a, l, w in [(-2.75, 118, 26), (-1.75, 128, 27), (-0.55, 112, 25)]]
    for (bx, by, br) in berries: black.remove_disc(bx, by, br * 1.18)
    black.finish_design(clear_band=30, ridge_spacing=8.5, ridge_angle=0.4)
    for c in carves: c()
    for v in veins: black.cut(v, 2.8, 1.0, "V")
    for (bx, by, br) in berries:
        t = np.linspace(3.5, 4.7, 6)
        red.cut(np.column_stack([bx + br * 0.55 * np.cos(t), by + br * 0.55 * np.sin(t)]), 2.4, 1.0, "U")
    return blocks


def reserve_clip(rng, shape, s, S, rects):
    """Leave the block uncut behind reversed lettering (soft edged)."""
    m = np.zeros(shape, np.float32)
    for (x0, y0, x1, y1) in rects:
        m = np.maximum(m, fill_poly(shape, wobble(rng, [(S(x0), S(y0)), (S(x1), S(y0)), (S(x1), S(y1)), (S(x0), S(y1))], 6 * s, 80 * s)).astype(np.float32))
    return 1 - blur(m, 22 * s) * 0.97

def moon(blue, rng, s, S, cx, cy, r):
    """A crescent moon cut clean out of the night block: the paper disc, with a
    second disc of the night left standing over it, offset toward the upper right."""
    a = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    disc = fill_poly(blue.shape, wobble(rng, np.column_stack([S(cx) + S(r) * np.cos(a), S(cy) + S(r) * np.sin(a)]), 1.6 * s, 50 * s))
    bite = fill_poly(blue.shape, wobble(rng, np.column_stack([S(cx + 0.42 * r) + S(0.92 * r) * np.cos(a), S(cy - 0.28 * r) + S(0.92 * r) * np.sin(a)]), 1.6 * s, 50 * s))
    blue.ink &= ~(disc & ~bite)

def star_cuts(blue, rng, s, S, n, clip):
    """Stars: little crossed nicks and pricks of bare paper in the night block."""
    H, W = blue.shape
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if clip[int(min(y, H - 1)), int(min(x, W - 1))] < 0.9: continue
        k = rng.uniform(0.6, 1.4)
        if rng.random() < 0.45:
            ln = S(5) * k
            blue.cut([(x - ln, y), (x + ln, y)], 2.2 * k, 1.0, "U")
            blue.cut([(x, y - ln), (x, y + ln)], 2.2 * k, 1.0, "U")
        else:
            blue.cut([(x, y), (x + S(1), y + S(0.5))], 2.6 * k, 1.0, "U")

def cabin(blocks, rng, s, S, x, ground, w, h, smoke=False):
    """A log cabin under snow: lit red window spilling light across the snow, a
    red door, a chimney. Adds the design now; returns carve() for after finish."""
    black, red, blue = blocks["black"], blocks["red"], blocks["blue"]
    top = ground - h
    black.add([(S(x), S(top)), (S(x + w), S(top)), (S(x + w), S(ground)), (S(x), S(ground))], amp=1.6)
    rx0, rx1, apex = x - 0.14 * w, x + w * 1.14, top - 0.5 * h
    black.add([(S(rx0), S(top + 6)), (S(x + w / 2), S(apex)), (S(rx1), S(top + 6))], amp=1.6)
    cx0 = x + 0.70 * w
    black.add([(S(cx0), S(apex + 0.42 * h)), (S(cx0), S(apex - 0.12 * h)), (S(cx0 + 0.13 * w), S(apex - 0.12 * h)), (S(cx0 + 0.13 * w), S(apex + 0.50 * h))], amp=1.2)
    # snow: a thick cap on the roof with icicles off the eave, a cap on the chimney, a drift against the walls
    # the cap is a band of snow lying along both slopes, thick at the ridge, with a ragged underside
    up, lo = [], []
    for q in np.linspace(0, 1, 26):
        xq = rx0 - 4 + (rx1 + 4 - rx0 + 4) * q
        yroof = (top + 6) - (top + 6 - apex) * (1 - abs(2 * q - 1))
        th = 10 + 8 * (1 - abs(2 * q - 1))
        up.append((S(xq), S(yroof - 7)))
        lo.append((S(xq), S(yroof + th + rng.uniform(-2, 4))))
    cap = up + lo[::-1]
    capm = fill_poly(black.shape, wobble(rng, cap, 1.4 * s, 55 * s))
    black.ink &= ~capm; blue.ink &= ~capm   # bare paper snow, whatever is behind
    chim = fill_poly(black.shape, wobble(rng, [(S(cx0 - 4), S(apex - 0.12 * h - 4)), (S(cx0 + 0.13 * w + 4), S(apex - 0.12 * h - 4)), (S(cx0 + 0.13 * w + 4), S(apex - 0.12 * h + 7)), (S(cx0 - 4), S(apex - 0.12 * h + 7))], 1.0 * s, 20 * s))
    black.ink &= ~chim; blue.ink &= ~chim
    drift = [(S(x - 30), S(ground + 4))] + [(S(x + w * q), S(ground - 10 - 12 * math.sin(math.pi * q * 2.2) ** 2)) for q in np.linspace(0, 1, 16)] + [(S(x + w + 30), S(ground + 4))]
    black.remove(drift, amp=1.5)
    # the window, lit: red, with paper mullions
    wx, wy, ww, wh = x + 0.16 * w, top + 0.26 * h, 0.30 * w, 0.36 * h
    win = [(S(wx), S(wy)), (S(wx + ww), S(wy)), (S(wx + ww), S(wy + wh)), (S(wx), S(wy + wh))]
    black.remove(win, amp=0.8); red.add(win, amp=0.8)
    dx, dw = x + 0.62 * w, 0.20 * w
    door = [(S(dx), S(top + 0.34 * h)), (S(dx + dw), S(top + 0.34 * h)), (S(dx + dw), S(ground - 6)), (S(dx), S(ground - 6))]
    black.remove(door, amp=0.8); red.add(door, amp=0.8)
    # warm light spilling out across the snow under the window and the door
    sx0, sx1 = wx - 4, dx + dw + 4
    red.add([(S(sx0), S(ground + 2)), (S(sx1), S(ground + 2)), (S(sx1 + 70), S(ground + 58)), (S(sx0 - 60), S(ground + 58))], amp=3.0, wave=40)
    def carve():
        for k in range(1, 7):  # logs
            yk = top + h * k / 7
            black.cut([(S(x + 4), S(yk) + rng.normal(0, s)), (S(x + w * 0.5), S(yk) + rng.normal(0, 1.5 * s)), (S(x + w - 4), S(yk) + rng.normal(0, s))], 2.0, 1.0, "V")
        red.cut([(S(wx + ww / 2), S(wy + 3)), (S(wx + ww / 2), S(wy + wh - 3))], 3.0, 1.0, "U")
        red.cut([(S(wx + 3), S(wy + wh / 2)), (S(wx + ww - 3), S(wy + wh / 2))], 3.0, 1.0, "U")
        red.cut([(S(dx + dw * 0.72), S(top + 0.62 * h)), (S(dx + dw * 0.72), S(top + 0.62 * h + 2))], 3.4, 1.0, "U")  # door knob nick
        for k in range(10):  # the spill fades out in broken hatching toward the viewer
            yk = ground + 6 + k * 5.4
            fr = k / 9
            xa, xb = sx0 - 60 * fr - 10, sx1 + 70 * fr + 10
            xc = xa
            while xc < xb:
                ln = rng.uniform(30, 90)
                red.cut([(S(xc), S(yk) + rng.normal(0, s)), (S(min(xc + ln, xb)), S(yk + 1))], 1.0 + 4.0 * fr, 1.0, "V")
                xc += ln + rng.uniform(4, 14) * (0.4 + fr)
        # smoke: loose curls of paper rising from the chimney, drifting right
        # (off by default: the set animates printed curls there instead, see render_props)
        if not smoke: return
        sx, sy = S(cx0 + 0.065 * w), S(apex - 0.16 * h)
        for k in range(5):
            t = np.linspace(0, 2.6, 22)
            px = sx + S(14) * k + S(10) * np.sin(t * 2 + k) + S(18) * t * k * 0.3
            py = sy - S(22) * k - S(12) * t
            blue.cut(np.column_stack([px, py]), 3.6 - k * 0.35, 1.0, "U")
    return carve

def asset_brb(shape, rng, s):
    """Be Right Back, night: the fox has gone in to warm up. A log cabin among
    the spruces (chat-column scenery), lit window spilling red light on the
    snow, smoke from the chimney, a big moon rising over the far ridge, stars.
    The tracks come from the bottom of the frame to the cabin door."""
    H, W = shape
    S = lambda v: v * 2 * s
    blocks = {k: Block(shape, rng, s) for k in INKS}
    blue, red, black = blocks["blue"], blocks["red"], blocks["black"]
    xs, ys = ridge_line(W, S, rng, 742, 22, 10)
    below = fill_poly(shape, [(-20, H + 20)] + list(zip(xs, ys)) + [(W + 20, H + 20)])
    far = far_pines(rng, shape, s, S, xs, ys, 40, 22, 52, avoid=[(S(1130), S(1350))])
    blue.add([(-20, -20), (W + 20, -20)] + [(x, y + S(18)) for x, y in zip(xs[::-1], ys[::-1])], amp=1.6)
    blue.ink |= far
    moon(blue, rng, s, S, 1340, 606, 64)
    c = cabin(blocks, rng, s, S, 160, 930, 360, 210)
    drifts(blue, rng, S, S(780), S(1060), 15, -S(40), W + S(40))
    marks = trail(rng, S, lambda t: (S(1010) - t * S(560) + S(40) * math.sin(t * 2.4), S(1075) - t * S(150) - S(18) * math.sin(t * 3.1)), 40, 2 * s * 1.2, 2 * s * 0.75, 0.042)
    hollows(blue, marks)
    carves = [spruce(black, rng, s, S, S(640), S(960), S(470), sunny=1),
              spruce(black, rng, s, S, S(70), S(980), S(520), sunny=1, snow=0.8)]
    for (x, y, ang, sc) in marks: fox_print(black, x, y, ang, sc)
    for b in blocks.values(): b.finish_design(clear_band=24, ridge_spacing=7.5, ridge_angle=0.1)
    clip = (~far & ~below).astype(np.float32) * reserve_clip(rng, shape, s, S, [(790, 90, 1490, 440)])
    sky_cuts(blue, rng, shape, s, S, S(742), clip, dense_top=0.05, amount=0.55)
    star_cuts(blue, rng, s, S, 160, clip)
    blue.cut([(x, y + S(5)) for x, y in zip(xs, ys)], 3.0, 1.0, "U", clip=(~far).astype(np.float32))
    c()
    for cv in carves: cv()
    return blocks

def asset_ending(shape, rng, s):
    """Stream Ending, deep night: stars, the moon high over the spruce stand,
    and a clear patch of snow bottom-centre (x 1250-1580, y 880-1010) where the
    fox sleeps (sprite). Spotify slot and webcam corner hold only snow."""
    H, W = shape
    S = lambda v: v * 2 * s
    blocks = {k: Block(shape, rng, s) for k in INKS}
    blue, red, black = blocks["blue"], blocks["red"], blocks["black"]
    xs, ys = ridge_line(W, S, rng, 800, 18, 9)
    below = fill_poly(shape, [(-20, H + 20)] + list(zip(xs, ys)) + [(W + 20, H + 20)])
    far = far_pines(rng, shape, s, S, xs, ys, 44, 20, 50)
    blue.add([(-20, -20), (W + 20, -20)] + [(x, y + S(16)) for x, y in zip(xs[::-1], ys[::-1])], amp=1.6)
    blue.ink |= far
    moon(blue, rng, s, S, 560, 300, 70)
    drifts(blue, rng, S, S(840), S(1065), 12, -S(40), W + S(40))
    # a soft blue hollow where the fox has curled up
    blue.add([(S(1250), S(1000)), (S(1400), S(986)), (S(1590), S(1000)), (S(1420), S(1014))], amp=2.5)
    carves = [spruce(black, rng, s, S, S(260), S(1010), S(330), sunny=-1),
              spruce(black, rng, s, S, S(520), S(960), S(560), sunny=-1, snow=0.8),
              spruce(black, rng, s, S, S(90), S(985), S(600), sunny=-1, snow=0.7),
              spruce(black, rng, s, S, S(1740), S(860), S(640), sunny=-1, snow=0.8)]
    for b in blocks.values(): b.finish_design(clear_band=24, ridge_spacing=7.5, ridge_angle=0.1)
    clip = (~far & ~below).astype(np.float32) * reserve_clip(rng, shape, s, S, [(790, 86, 1720, 470)])
    sky_cuts(blue, rng, shape, s, S, S(800), clip, dense_top=0.04, amount=0.45)
    star_cuts(blue, rng, s, S, 240, clip)
    blue.cut([(x, y + S(5)) for x, y in zip(xs, ys)], 3.0, 1.0, "U", clip=(~far).astype(np.float32))
    for cv in carves: cv()
    return blocks

def asset_tech(shape, rng, s):
    """Tech Difficulties, a snow squall: the sky torn by wind-driven diagonal
    cuts, the spruces leaning into it, drifts blown long across the snow."""
    H, W = shape
    S = lambda v: v * 2 * s
    blocks = {k: Block(shape, rng, s) for k in INKS}
    blue, red, black = blocks["blue"], blocks["red"], blocks["black"]
    xs, ys = ridge_line(W, S, rng, 790, 16, 8)
    below = fill_poly(shape, [(-20, H + 20)] + list(zip(xs, ys)) + [(W + 20, H + 20)])
    far = far_pines(rng, shape, s, S, xs, ys, 30, 18, 40)
    blue.add([(-20, -20), (W + 20, -20)] + [(x, y + S(16)) for x, y in zip(xs[::-1], ys[::-1])], amp=1.6)
    blue.ink |= far
    drifts(blue, rng, S, S(830), S(1065), 18, -S(40), W + S(40), wmin=2.0, wmax=5.0)
    trees = [(250, 1010, 330), (520, 960, 560), (80, 985, 600)]
    carves = []
    for (px, base, top) in trees:
        before = black.ink.copy()
        carves.append(spruce(black, rng, s, S, S(px), S(base), S(top), sunny=1, snow=0.4))
        # lean the new tree with the wind: shear its pixels right as they go up
        new = black.ink & ~before; black.ink &= ~new
        yy, xx = np.nonzero(new)
        sh = ((S(base) - yy) * 0.16).astype(int)
        xx2 = np.clip(xx + sh, 0, W - 1)
        black.ink[yy, xx2] = True
        black.ink[np.clip(yy + 1, 0, H - 1), xx2] = True
    for b in blocks.values(): b.finish_design(clear_band=24, ridge_spacing=7.5, ridge_angle=0.35)
    clip = (~far & ~below).astype(np.float32) * reserve_clip(rng, shape, s, S, [(790, 86, 1860, 520)])
    sky_cuts(blue, rng, shape, s, S, S(790), clip, dense_top=0.45, amount=1.0, slope=0.22)
    blue.cut([(x, y + S(5)) for x, y in zip(xs, ys)], 3.0, 1.0, "U", clip=(~far).astype(np.float32))
    for cv in carves: cv()   # needle cuts land on the unleaned tree, which reads as wind-torn
    return blocks

def asset_wallpaper(shape, rng, s):
    """Wallpaper, dusk: a broad open landscape. A big low sun at x 760 behind the
    quote card, the far ridge running the whole width, spruce stands at both
    edges, and the fox's ridge spot (sprite) at x 1080-1260, y 690-790."""
    H, W = shape
    S = lambda v: v * 2 * s
    blocks = {k: Block(shape, rng, s) for k in INKS}
    blue, red, black = blocks["blue"], blocks["red"], blocks["black"]
    xs, ys = ridge_line(W, S, rng, 700, 26, 12)
    below = fill_poly(shape, [(-20, H + 20)] + list(zip(xs, ys)) + [(W + 20, H + 20)])
    sun = (S(760), S(690), S(220))
    red.add_disc(*sun, amp=3.0); red.ink &= ~below
    far = far_pines(rng, shape, s, S, xs, ys, 50, 26, 62, avoid=[(S(1060), S(1280))])
    blue.add([(-20, -20), (W + 20, -20)] + [(x, y + S(20)) for x, y in zip(xs[::-1], ys[::-1])], amp=1.6)
    blue.ink |= far
    a = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    disc = fill_poly(shape, wobble(rng, np.column_stack([sun[0] + sun[2] * 0.96 * np.cos(a), sun[1] + sun[2] * 0.96 * np.sin(a)]), 2 * s))
    ridge_band = fill_poly(shape, [(-20, H + 20)] + [(x, y - S(1)) for x, y in zip(xs, ys)] + [(W + 20, H + 20)])
    blue.ink &= ~(disc & ~ridge_band)
    drifts(blue, rng, S, S(760), S(1060), 18, -S(40), W + S(40))
    carves = [spruce(black, rng, s, S, S(150), S(1000), S(360), sunny=1),
              spruce(black, rng, s, S, S(330), S(940), S(560), sunny=1, snow=0.8),
              spruce(black, rng, s, S, S(1790), S(1010), S(330), sunny=-1),
              spruce(black, rng, s, S, S(1630), S(950), S(570), sunny=-1, snow=0.8)]
    for b in blocks.values(): b.finish_design(clear_band=24, ridge_spacing=7.5, ridge_angle=0.1)
    th0 = rng.uniform(0, 6.28)
    for arc in range(7):
        r0 = 0.18 + arc * 0.115; a0 = th0 + arc * 2.1; span = rng.uniform(2.2, 4.4)
        t = np.linspace(a0, a0 + span, 40)
        rr = r0 + 0.05 * (t - a0) / span
        red.cut(np.column_stack([sun[0] + sun[2] * rr * np.cos(t), sun[1] + sun[2] * rr * np.sin(t)]), 4.8 + arc * 0.5, 1.0, "U")
    clip = (~far & ~below).astype(np.float32) * reserve_clip(rng, shape, s, S, [(330, 80, 1590, 240)])
    sky_cuts(blue, rng, shape, s, S, S(700), clip)
    blue.cut([(x, y + S(5)) for x, y in zip(xs, ys)], 3.0, 1.0, "U", clip=(~far).astype(np.float32))
    for cv in carves: cv()
    return blocks

def asset_holly(shape, rng, s):
    """A holly sprig for the frames and the thank-you card (cut out, alpha):
    three black leaves with carved veins, a cluster of red berries."""
    S = lambda v: v * 2 * s
    blocks = {k: Block(shape, rng, s) for k in INKS}
    black, red = blocks["black"], blocks["red"]
    def leaf(cx, cy, ang, ln, wd):
        pts = []
        for side in (1, -1):
            for k in range(9):
                q = k / 8 if side == 1 else 1 - k / 8
                w = wd * math.sin(math.pi * q) ** 0.8 * (1.22 if k % 2 else 0.72)
                pts.append((q * ln, side * w + S(5) * math.sin(q * 3)))
        ca, sa = math.cos(ang), math.sin(ang)
        black.add([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], amp=1.2, wave=18)
        return [(cx + q * ln * 0.88 * ca - S(5) * math.sin(q * 3) * sa, cy + q * ln * 0.88 * sa + S(5) * math.sin(q * 3) * ca) for q in np.linspace(0.1, 1, 10)]
    cx, cy = S(120), S(108)
    veins = [leaf(cx, cy, a, S(l), S(w)) for a, l, w in [(-2.75, 104, 24), (-1.75, 92, 22), (-0.4, 100, 23)]]
    berries = [(cx - S(10), cy + S(4), S(12)), (cx + S(12), cy, S(11)), (cx + S(2), cy + S(20), S(11.5)), (cx - S(20), cy + S(22), S(9))]
    for b in berries:
        red.add_disc(*b, amp=1.0); black.remove_disc(b[0], b[1], b[2] * 1.18)
    for b in blocks.values(): b.finish_design(clear_band=4, ridge_spacing=6, ridge_keep=0.0)
    for v in veins: black.cut(v, 2.6, 1.0, "V")
    for (bx, by, br) in berries:
        t = np.linspace(3.5, 4.7, 6)
        red.cut(np.column_stack([bx + br * 0.55 * np.cos(t), by + br * 0.55 * np.sin(t)]), 2.6, 1.0, "U")
    return blocks

ASSETS = {"printtest": (asset_printtest, (2048, 1536), 7201, "test"),
          "startingsoon": (asset_startingsoon, (3840, 2160), 1225, "scene"),
          "brb": (asset_brb, (3840, 2160), 2412, "scene"),
          "ending": (asset_ending, (3840, 2160), 3112, "scene"),
          "tech": (asset_tech, (3840, 2160), 4404, "scene"),
          "wallpaper": (asset_wallpaper, (3840, 2160), 5525, "scene"),
          "holly": (asset_holly, (480, 336), 818, "layer")}

# ---------------------------------------------------------------- Blender

def np_image(name, arr):
    """arr: HxW or HxWx3/4 float, top-down. Becomes a non-colour float image."""
    H, W = arr.shape[:2]
    if arr.ndim == 2: arr = np.dstack([arr, arr, arr])
    if arr.shape[2] == 3: arr = np.dstack([arr, np.ones((H, W), np.float32)])
    img = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.flipud(arr).astype(np.float32).ravel())
    img.pack()
    return img

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cp = bpy.context.preferences.addons["cycles"].preferences
    gpu = False
    for t in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            cp.compute_device_type = t; cp.get_devices()
            if any(d.type != "CPU" for d in cp.devices):
                for d in cp.devices: d.use = True
                gpu = True; break
        except Exception:
            pass
    sc.cycles.device = "GPU" if gpu else "CPU"
    sc.cycles.use_denoising = False  # denoisers smear paper tooth and gouge edges
    sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1
    sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "16"
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0, 0, 0)
    return sc, gpu

def img_node(nt, img, interp="Cubic"):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; n.interpolation = interp; n.extension = "EXTEND"; return n

def plane(name, w, h, z, mat):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z))
    o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    o.data.materials.append(mat); return o

def ortho_cam(sc, w, h, px_w, px_h, z=10):
    cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.ortho_scale = max(w, h)
    o = bpy.data.objects.new("cam", cam); o.location = (0, 0, z); sc.collection.objects.link(o)
    sc.camera = o; sc.render.resolution_x = px_w; sc.render.resolution_y = px_h; sc.render.resolution_percentage = 100

def sun(sc, name, strength, elev_deg, azim_deg):
    l = bpy.data.lights.new(name, "SUN"); l.energy = strength; l.angle = math.radians(0.5)
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - elev_deg), 0, math.radians(azim_deg)); return o

def render_pull(asset, blocks, pull, s, out_png, samples):
    H, W = blocks["blue"].h.shape
    rng = np.random.default_rng(1000 * pull + 17)
    sc, gpu = reset_scene()
    sc.cycles.samples = samples
    wu, hu = W / 100, H / 100
    ortho_cam(sc, wu, hu, W, H)
    alb, ph = paper_sheet(rng, (H, W), s)
    # paper
    m = bpy.data.materials.new("paper"); m.use_nodes = True; nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.95
    ta = img_node(nt, np_image("paper_alb", to_lin(alb)))
    nt.links.new(ta.outputs["Color"], bsdf.inputs["Base Color"])
    th = img_node(nt, np_image("paper_h", ph)); bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.004
    nt.links.new(th.outputs["Color"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    plane("paper", wu, hu, 0, m)
    paper_lin = to_lin(hexrgb(PAPER))
    for li, name in enumerate(PRINT_ORDER):
        dens = ink_pull(blocks[name], rng, ph, s, body=INK_BODY.get(name, 0.0))
        filt = np.clip(to_lin(hexrgb(INKS[name])) / paper_lin, 0, 1)
        mi = bpy.data.materials.new("ink_" + name); mi.use_nodes = True; nt = mi.node_tree
        for n in list(nt.nodes):
            if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tex = img_node(nt, np_image("dens_%s_%d" % (name, pull), dens))
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[6].default_value = (1, 1, 1, 1); mix.inputs[7].default_value = (*filt, 1)
        nt.links.new(tex.outputs["Color"], mix.inputs[0])
        nt.links.new(mix.outputs[2], tr.inputs["Color"])
        nt.links.new(tr.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        o = plane("ink_" + name, wu, hu, 0.002 * (li + 1), mi)
        # off register: a pixel or two and a fraction of a degree, new every pull
        o.location.x += rng.normal(0, 0.9) * s / 100; o.location.y += rng.normal(0, 0.9) * s / 100
        o.rotation_euler.z = math.radians(rng.normal(0, 0.12))
    # flat scanner light, with a faint rake from the upper left so the tooth reads
    sun(sc, "scan", math.pi * 0.92, 90, 0)
    sun(sc, "rake", math.pi * 0.08 / math.cos(math.radians(70)), 20, -135)
    sc.render.film_transparent = False
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    return gpu

def render_block(blocks, name, s, out_png, samples):
    """The carved block itself, as real geometry, under raking light. Mirrored, as a block is."""
    blk = blocks[name]; H, W = blk.h.shape
    sc, gpu = reset_scene(); sc.cycles.samples = samples
    hb = np.fliplr(blk.h)
    rng = np.random.default_rng(5)
    inked = ink_pull(type("B", (), {"h": hb})(), rng, np.full_like(hb, 0.6), s)
    wu, hu = W / 100, H / 100
    sub = 1024 if not PREVIEW else 512
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=sub, y_subdivisions=int(sub * H / W), size=1, calc_uvs=True)
    o = bpy.context.object; o.scale = (wu, hu, 1)
    bpy.ops.object.transform_apply(scale=True)
    t = bpy.data.textures.new("hb", "IMAGE"); t.image = np_image("hb", hb); t.extension = "EXTEND"
    md = o.modifiers.new("carve", "DISPLACE"); md.texture = t; md.texture_coords = "UV"; md.strength = 0.05; md.mid_level = 1.0
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("lino"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = img_node(nt, np_image("inked", inked))
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*to_lin(hexrgb("#8a7c66")), 1); mix.inputs[7].default_value = (*to_lin(hexrgb(INKS[name])) * 0.8, 1)
    nt.links.new(tex.outputs["Color"], mix.inputs[0]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    rmix = nt.nodes.new("ShaderNodeMapRange"); rmix.inputs["To Min"].default_value = 0.75; rmix.inputs["To Max"].default_value = 0.35
    nt.links.new(tex.outputs["Color"], rmix.inputs["Value"]); nt.links.new(rmix.outputs[0], b.inputs["Roughness"])
    # fine bump from the full-res heightfield, so cuts narrower than the mesh still read
    th = img_node(nt, np_image("hb_full", hb)); bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.05; nt.links.new(th.outputs["Color"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    o.data.materials.append(m)
    out_w = W // 2
    ortho_cam(sc, wu, hu, out_w, int(out_w * H / W))
    sun(sc, "rake", 3.2, 24, -150); sun(sc, "fill", 0.5, 70, 40)
    sc.world.color = (0.02, 0.02, 0.025)
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)

def cut_out(png, alpha):
    img = bpy.data.images.load(png, check_existing=False)
    W, H = img.size; a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a)
    a = a.reshape(H, W, 4)
    if img.is_float:
        a[..., :3] = np.where(a[..., :3] <= 0.0031308, a[..., :3] * 12.92, 1.055 * np.power(np.clip(a[..., :3], 0, None), 1 / 2.4) - 0.055)
    a[..., 3] = np.flipud(alpha)
    out = bpy.data.images.new("cut", W, H, alpha=True)
    out.pixels.foreach_set(np.clip(a, 0, 1).ravel()); out.filepath_raw = png; out.file_format = "PNG"; out.save()

def render_layer(blocks, s, out_png, samples, seed=1):
    """A layer that sits over a backdrop: printed on the same paper, cut out to its ink."""
    render_pull("layer", blocks, seed, s, out_png, samples)
    ink = np.zeros(blocks["blue"].h.shape, bool)
    for b in blocks.values(): ink |= b.ink | (b.h > 0.8)   # the design outline: carved lines inside stay paper, not holes
    cut_out(out_png, np.clip(blur(ink.astype(np.float32), 0.9 * s) * 1.6, 0, 1))

def render_flakes(s, out_dir, samples):
    """Falling snow, bare paper cut out of the sheet: 12 columns small to large,
    3 rows. Rows 0 and 2 are stamped lumps (the same shapes, re-cut), row 1 is
    six-armed crystals."""
    cell, cols, rows = int(64 * 2 * s), 12, 3
    shape = (cell * rows, cell * cols)
    alpha = np.zeros(shape, np.float32)
    for row in range(rows):
        rng = np.random.default_rng(600 + row)
        for c in range(cols):
            g = np.random.default_rng(700 + c)  # same flake each pull, re-cut edge
            cx, cy = c * cell + cell / 2, row * cell + cell / 2
            r = cell * (0.10 + 0.22 * (c / (cols - 1)) ** 1.4) * g.uniform(0.85, 1.1)
            kind = c % 3
            a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
            if row == 1:    # the middle row: six-armed crystals, each cut to its own pattern
                rr = cell * (0.20 + 0.20 * c / (cols - 1)); w = max(cell * 0.020, 1.6) * (1 + 0.35 * c / cols)
                a0 = g.uniform(0, 1); nb = 1 + c % 3; bl_ = g.uniform(0.26, 0.42)
                for q in range(6):
                    an = a0 + q * math.pi / 3; dx, dy = math.cos(an), math.sin(an)
                    arms = [((cx, cy), (cx + dx * rr, cy + dy * rr))]
                    for j in range(nb):
                        f = 0.42 + 0.46 * j / max(nb - 1, 1) if nb > 1 else 0.6
                        for sg in (-1, 1):
                            ab = an + sg * math.pi / 3; ln = rr * bl_ * (1.15 - 0.5 * f)
                            arms.append(((cx + dx * rr * f, cy + dy * rr * f), (cx + dx * rr * f + math.cos(ab) * ln, cy + dy * rr * f + math.sin(ab) * ln)))
                    for p0, p1 in arms:
                        sl, d = stroke_field(shape, wobble(rng, np.array([p0, p1]), 0.5 * s, 12 * s, closed=False), w * 1.5, "U", (0.0, 0.25))
                        if sl: alpha[sl] = np.maximum(alpha[sl], (d > 0.25).astype(np.float32))
            elif kind == 2:   # a little clump of two
                for (ox, oy, rr) in [(-0.35, 0.1, 0.65), (0.4, -0.15, 0.55)]:
                    pts = np.column_stack([cx + ox * r + rr * r * np.cos(a), cy + oy * r + rr * r * np.sin(a)])
                    alpha = np.maximum(alpha, fill_poly(shape, wobble(rng, pts, r * 0.12, r * 1.2)).astype(np.float32))
            else:
                pts = np.column_stack([cx + r * np.cos(a) * g.uniform(0.8, 1.2), cy + r * np.sin(a)])
                alpha = np.maximum(alpha, fill_poly(shape, wobble(rng, pts, r * (0.10 if kind == 0 else 0.18), r * 1.1)).astype(np.float32))
    blocks = {k: Block(shape, np.random.default_rng(1), s) for k in INKS}
    for b in blocks.values(): b.h = np.zeros(shape, np.float32)
    os.makedirs(out_dir, exist_ok=True)
    png = os.path.join(out_dir, "flakes.png")
    render_pull("flakes", blocks, 1, s, png, samples)
    cut_out(png, np.clip(blur(alpha, 0.7 * s) * 1.5, 0, 1))

# ---------------------------------------------------------------- the props that move

def render_props(s, out_dir, samples):
    """Everything the scenes animate besides the fox and the flakes, each cut
    out of its own sheet: string-light bulbs and their wire, chimney smoke,
    stars, a shooting star, the cabin's lit window and the present sleigh.
    `ink` prints; `paper` is bare sheet kept in the cut-out (light, snow, smoke)."""
    os.makedirs(out_dir, exist_ok=True)
    only = [n for n in os.environ.get("LINOCUT_ONLY", "").split(",") if n]      # re-print just these
    def sheet(name, w, h, draw, seed):
        if only and name not in only: return
        shape = (int(h * 2 * s), int(w * 2 * s)); k = 2 * s
        rng = np.random.default_rng(seed)
        blocks = {n: Block(shape, rng, s) for n in INKS}
        paper = np.zeros(shape, np.float32)
        P = lambda pts: np.asarray(pts, float) * k
        def bare(pts, amp=0.8, wave=18):
            paper[fill_poly(shape, wobble(rng, P(pts), amp * s, wave * s))] = 1
        def gouge(pts, width, taper=(0.3, 0.45)):      # one stroke of the gouge: bare paper, tapered
            sl, d = stroke_field(shape, P(pts), width * k, "U", taper)
            if sl: paper[sl] = np.maximum(paper[sl], (d > 0.3).astype(np.float32))
        late = draw(blocks, rng, P, bare, gouge, paper)
        for b in blocks.values(): b.finish_design(clear_band=4, ridge_spacing=6, ridge_keep=0.0)
        if late: late()
        png = os.path.join(out_dir, name + ".png")
        render_pull(name, blocks, 1, s, png, samples)
        ink = np.zeros(shape, bool)
        for b in blocks.values(): ink |= b.ink
        cut_out(png, np.clip(blur(np.maximum(ink.astype(np.float32), paper), 0.8 * s) * 1.5, 0, 1))

    def disc(cx, cy, rx, ry=None, n=40):
        a = np.linspace(0, 2 * math.pi, n, endpoint=False); ry = ry or rx
        return np.column_stack([cx + rx * np.cos(a), cy + ry * np.sin(a)])

    # bulbs: 3 colours (red, bare paper, blue) x 2 rows (off, lit). 72 x 96 cells, hung from (36, 14)
    def bulbs(bl, rng, P, bare, gouge, paper):
        cuts = []
        for row in (0, 1):
            for c in range(3):
                x, y = 72 * c + 36, 96 * row
                glass = [(x, y + 26), (x + 9, y + 31), (x + 13, y + 43), (x + 9, y + 56), (x, y + 67), (x - 9, y + 56), (x - 13, y + 43), (x - 9, y + 31)]
                g = resample(glass, 1.5); g = np.column_stack([np.convolve(np.r_[g[-6:, i], g[:, i], g[:6, i]], np.ones(13) / 13, "valid") for i in (0, 1)])
                halo = (g - (x, y + 46)) * (1.24, 1.16) + (x, y + 46)
                bare(halo, 0.6, 14)                                   # a sliver of paper so it reads on the night sky
                cap = [(x - 7, y + 14), (x + 7, y + 14), (x + 8, y + 28), (x - 8, y + 28)]
                bare([(x - 9, y + 12), (x + 9, y + 12), (x + 10, y + 29), (x - 10, y + 29)], 0.5, 12)
                bl["black"].add(P(cap), amp=0.6, wave=12)
                name = ("red", None, "blue")[c]
                if name: bl[name].add(P(g), amp=0.6, wave=14)
                else:                                                  # the paper bulb is drawn by its keyline
                    bl["black"].add(P((g - (x, y + 46)) * 1.06 + (x, y + 46)), amp=0.4, wave=14); bl["black"].remove(P((g - (x, y + 46)) * 0.84 + (x, y + 46)), amp=0.4)
                if row:
                    for q in range(9):                                 # lit: short rays cut out of the dark
                        an = math.radians(-20 + q * 27.5)
                        r0, r1 = (20, 29) if q % 2 else (20, 33)
                        gouge([(x + math.cos(an) * r0, y + 46 + math.sin(an) * r0 * 1.12), (x + math.cos(an) * r1, y + 46 + math.sin(an) * r1 * 1.12)], 2.1, (0.1, 0.5))
                if name: cuts.append((name, x, y, row))
        def late():
            for name, x, y, row in cuts:
                bl[name].cut(P([(x - 6, y + 37), (x - 7, y + 45), (x - 4, y + 54)]), 3.4 if row else 2.0, 1.0, "U")
                if row:
                    bl[name].cut(P([(x + 1, y + 36), (x + 2, y + 46), (x + 1, y + 57)]), 3.6, 1.0, "U")
        return late
    sheet("bulbs", 216, 192, bulbs, 31)

    # the wire: one swag, 384 wide, from (0, 6) sagging to 34; swags butt together
    def wire(bl, rng, P, bare, gouge, paper):
        t = np.linspace(0, 1, 60); x = t * 384; y = 8 + 26 * 4 * t * (1 - t)
        bare(np.vstack([np.column_stack([x, y - 3.4]), np.column_stack([x, y + 3.4])[::-1]]), 0.5, 40)
        bl["black"].add(P(np.vstack([np.column_stack([x, y - 2.0]), np.column_stack([x, y + 2.0])[::-1]])), amp=0.5, wave=30)
    sheet("wire", 384, 44, wire, 32)

    # smoke: 4 curls of bare paper, 96 x 96 cells
    def smoke(bl, rng, P, bare, gouge, paper):
        for c in range(4):
            ox = 96 * c; g = np.random.default_rng(80 + c)
            for j in range(3):
                t = np.linspace(0, 1, 26); ph = g.uniform(0, 6)
                r = 26 - 7 * j
                x = ox + 48 + (t - 0.5) * (52 - 8 * j) + 5 * np.sin(t * 5 + ph); y = 48 + (j - 1) * 13 - 9 * np.sin(t * math.pi * 1.4 + ph * 0.3) * (1 - 0.2 * j)
                gouge(np.column_stack([x, y]), 3.3 - 0.5 * j, (0.35, 0.5))
    sheet("smoke", 384, 96, smoke, 33)

    # stars: 4 crossed nicks, 48 x 48 cells
    def stars(bl, rng, P, bare, gouge, paper):
        for c in range(4):
            x, y = 48 * c + 24, 24; L_ = (10, 13, 16, 19)[c]
            for an, ln in ((0, L_), (90, L_)) + (((45, L_ * 0.5), (135, L_ * 0.5)) if c > 1 else ()):
                dx, dy = math.cos(math.radians(an)) * ln, math.sin(math.radians(an)) * ln
                gouge([(x, y), (x + dx, y + dy)], 2.4, (0.0, 0.95)); gouge([(x, y), (x - dx, y - dy)], 2.4, (0.0, 0.95))
    sheet("stars", 192, 48, stars, 34)

    def shoot(bl, rng, P, bare, gouge, paper):      # head at the right
        gouge([(236, 20), (120, 20), (8, 21)], 3.6, (0.02, 0.97))
        gouge([(200, 28), (120, 28)], 1.6, (0.1, 0.9)); gouge([(180, 12), (96, 13)], 1.5, (0.1, 0.9))
    sheet("shoot", 248, 40, shoot, 35)

    # the cabin window alight, 124 x 92, over the backdrop's window at (8, 8)
    def window(bl, rng, P, bare, gouge, paper):
        bare([(8, 8), (116, 8), (116, 83.6), (8, 83.6)], 0.8, 30)
        bl["red"].add(P([(58, 8), (66, 8), (66, 83.6), (58, 83.6)]), amp=0.8, wave=20)
        bl["red"].add(P([(8, 42), (116, 42), (116, 50), (8, 50)]), amp=0.8, wave=20)
        bl["black"].add(P([(5, 5), (119, 5), (119, 87), (5, 87)]), amp=0.8, wave=30); bl["black"].remove(P([(9, 9), (115, 9), (115, 83), (9, 83)]), amp=0.6)
        # a little tree on the sill
        for k in range(3):
            w = 9 + 5 * k; y = 56 + 8 * k
            bl["black"].add(P([(90, y - 8), (90 + w, y + 5), (90 - w, y + 5)]), amp=0.6, wave=10)
        bl["red"].add(P(disc(90, 46.5, 2.6)), amp=0.2)
    sheet("window", 124, 92, window, 36)

    # the sleigh: a red shell on black runners, heaped with presents, traces
    # running forward to the fox. 420 x 240; runners on the snow at y 214
    def sleigh(bl, rng, P, bare, gouge, paper):
        red, black, blue = bl["red"], bl["black"], bl["blue"]
        def cr_(pts, n=10):
            p = np.asarray(pts, float); p = np.vstack([p[-1:], p, p[:2]]); out = []
            for i in range(1, len(p) - 2):
                for t in np.linspace(0, 1, n, endpoint=False):
                    a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
                    out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            return np.array(out)
        cuts = []
        def box(x, y, w, h, ink, ang=0.0):
            c, sn = math.cos(ang), math.sin(ang); R = lambda q: [(x + a * c - b * sn, y + a * sn + b * c) for a, b in q]
            bare(R([(-3, 3), (w + 3, 3), (w + 3, -h - 3), (-3, -h - 3)]), 0.6, 30)
            for n in bl.values(): n.remove(P(R([(-3, 3), (w + 3, 3), (w + 3, -h - 3), (-3, -h - 3)])), amp=0.6)
            bl[ink].add(P(R([(0, 0), (w, 0), (w, -h), (0, -h)])), amp=0.8, wave=24)
            cuts.append((ink, R([(w * 0.5, 1), (w * 0.5, -h - 1)]), 5.0)); cuts.append((ink, R([(-1, -h * 0.62), (w + 1, -h * 0.62)]), 4.0))
            bow = "black" if ink != "black" else "red"
            for sg in (-1, 1):
                lp = R([(w * 0.5, -h), (w * 0.5 + sg * 9, -h - 13), (w * 0.5 + sg * 17, -h - 9), (w * 0.5 + sg * 13, -h - 1)])
                bare(np.asarray(lp) * 1.0, 1.4, 12); bl[bow].add(P(cr_(lp, 6)), amp=0.4, wave=12)
        box(120, 128, 50, 62, "blue", -0.10); box(214, 128, 46, 44, "blue", 0.12); box(164, 126, 54, 84, "red", 0.03); box(92, 130, 38, 36, "black", -0.16); box(146, 134, 42, 34, "black", 0.06)
        shell = cr_([(48, 64), (66, 60), (80, 88), (104, 112), (180, 118), (250, 116), (282, 92), (304, 78), (318, 90), (306, 112), (286, 128),
                     (276, 158), (246, 176), (150, 178), (96, 168), (66, 128)], 9)
        sm = fill_poly(red.ink.shape, wobble(rng, P(shell), 0.8 * s, 40 * s)); sb = blur(sm.astype(np.float32), 5 * s)
        halo = sb > 0.06                                    # a cut all round it, so it parts from the presents
        for n in bl.values(): n.ink &= ~halo
        paper[halo] = 1
        key = sb > 0.42; inner = sb > 0.93
        black.ink |= key & ~inner; red.ink |= inner
        for x in (118, 238): black.add(P([(x - 4, 172), (x + 4, 172), (x + 9, 208), (x - 1, 208)]), amp=0.6, wave=20)
        run = [(58, 207), (150, 210), (280, 209), (318, 200), (336, 180), (332, 162), (318, 160)]
        c = cr_(run + run[::-1], 8)[: 8 * (len(run) - 1) + 1]
        nrm = np.gradient(c, axis=0); nrm = np.column_stack([-nrm[:, 1], nrm[:, 0]]) / (np.hypot(*nrm.T)[:, None] + 1e-9)
        black.add(P(np.vstack([c + nrm * 3.4, (c - nrm * 3.4)[::-1]])), amp=0.7, wave=40)
        blue.add(P(disc(196, 218, 150, 6)), amp=1.4, wave=40)
        tr = np.array([(300, 122), (345, 134), (390, 134), (418, 128)], float)    # the traces
        black.add(P(np.vstack([tr + (0, -1.5), (tr + (0, 1.5))[::-1]])), amp=0.5, wave=40)
        def late():
            for ink, pts, w in cuts: bl[ink].cut(P(pts), w, 1.0, "U", clip=(~halo).astype(np.float32))
            t = np.linspace(0, 1, 30)
            red.cut(P(np.column_stack([96 + 176 * t, 134 + 14 * np.sin(t * math.pi) - 6 * t])), 3.2, 1.0, "U")
            for x0 in (120, 164, 208, 250):                                       # a row of carved scrolls
                a = np.linspace(0, 4.6, 18); red.cut(P(np.column_stack([x0 + (3 + 2.3 * a) * np.cos(a), 160 + (3 + 1.7 * a) * np.sin(a) - 2])), 2.4, 1.0, "U")
        return late
    sheet("sleigh", 420, 240, sleigh, 37)

    # ---- New Year's Eve ----
    # fireworks: 3 bursts cut out of the sky, 360 x 360 cells: a full
    # chrysanthemum, a willow whose arms droop, a ring of stars
    def burst(bl, rng, P, bare, gouge, paper):
        g = np.random.default_rng(91)
        def star(x, y, r):
            for an in (0, 90, 180, 270): gouge([(x, y), (x + math.cos(math.radians(an)) * r, y + math.sin(math.radians(an)) * r)], r * 0.42, (0.0, 0.95))
        for k in range(46):                                  # chrysanthemum: three rings of strokes
            an = 2 * math.pi * k / 46 + g.uniform(-0.03, 0.03); ring = k % 3
            r0, r1 = ((92, 166), (54, 128), (26, 84))[ring]; r1 += g.uniform(-8, 6)
            c, sn = math.cos(an), math.sin(an)
            gouge([(180 + c * r0, 180 + sn * r0), (180 + c * (r0 + r1) / 2, 180 + sn * (r0 + r1) / 2), (180 + c * r1, 180 + sn * r1 + 4)], (5.2, 4.4, 3.4)[ring], (0.85, 0.1))
            if ring == 0: bare(disc(180 + c * (r1 + 7), 180 + sn * (r1 + 7) + 4, 3.6), 0.3, 8)
        for k in range(26):                                  # willow
            an = 2 * math.pi * k / 26 + g.uniform(-0.05, 0.05); c, sn = math.cos(an), math.sin(an); L_ = g.uniform(112, 146)
            t = np.linspace(0.16, 1, 16); x = 540 + c * L_ * t; y = 160 + sn * L_ * t * 0.86 + 46 * t ** 2.6
            gouge(np.column_stack([x, y]), 4.4, (0.5, 0.35))
            for q in (0.72, 0.86, 0.99): bare(disc(540 + c * L_ * q + g.uniform(-4, 4), 160 + sn * L_ * q * 0.86 + 46 * q ** 2.6 + 9, 1.9), 0.3, 6)
        for k in range(18):                                  # ring of stars round a small heart
            an = 2 * math.pi * k / 18; c, sn = math.cos(an), math.sin(an); r = 142 if k % 2 else 118
            star(900 + c * r, 180 + sn * r, 19 if k % 2 else 13)
            gouge([(900 + c * 30, 180 + sn * 30), (900 + c * 84, 180 + sn * 84)], 3.8, (0.7, 0.15))
    sheet("burst", 1080, 360, burst, 41)

    # confetti: 12 scraps of cut paper, 64 x 64 cells: 4 bare, 4 red, 4 blue
    def confetti(bl, rng, P, bare, gouge, paper):
        g = np.random.default_rng(97)
        for c in range(12):
            x, y = 64 * c + 32, 32; a = g.uniform(0, 3); ca, sa = math.cos(a), math.sin(a)
            R = lambda q: [(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in q]
            k = c % 4
            if k == 0: sh = R([(-16, -7), (15, -8), (16, 7), (-15, 8)])
            elif k == 1: sh = R([(0, -15), (13, 11), (-14, 9)])
            elif k == 2:                                     # a streamer's curl
                t = np.linspace(0, 1, 22); u = -24 + 48 * t; v = 8 * np.sin(t * 9)
                sh = R(np.vstack([np.column_stack([u, v - 4]), np.column_stack([u, v + 4])[::-1]]))
            else:                                            # a star
                an = np.arange(10) * math.pi / 5; r = np.where(np.arange(10) % 2, 7, 17); sh = R(np.column_stack([r * np.sin(an), -r * np.cos(an)]))
            ink = (None, "red", "blue")[c // 4]
            if ink: bl[ink].add(P(sh), amp=0.5, wave=14)
            else: bare(sh, 0.5, 14)
    sheet("confetti", 768, 64, confetti, 42)

    # two glasses clinking, 240 x 168, in place of the holly
    def glasses(bl, rng, P, bare, gouge, paper):
        cuts = []
        for sg in (-1, 1):
            cx, cy, a = 120 + sg * 43, 92, -sg * 0.30; ca, sa = math.cos(a), math.sin(a)
            R = lambda q: [(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in q]
            bowl = [(-19, -62), (19, -62), (20, -30), (13, 0), (3, 12), (3, 52), (22, 60), (22, 66), (-22, 66), (-22, 60), (-3, 52), (-3, 12), (-13, 0), (-20, -30)]
            bare(R([(u * 1.22 if abs(u) > 4 else u * 2.6, v * 1.05) for u, v in bowl]), 0.6, 30)
            bl["black"].add(P(R(bowl)), amp=0.5, wave=30)
            bl["black"].remove(P(R([(-14, -58), (14, -58), (15, -30), (9, -3), (0, 7), (-9, -3), (-15, -30)])), amp=0.4)
            bl["red"].add(P(R([(-14.5, -38), (14.5, -42), (14, -28), (9, -4), (0, 5), (-9, -4), (-14, -28)])), amp=0.5, wave=20)
            for u, v in ((-5, -30), (4, -22), (-2, -14), (6, -34)): cuts.append(R([(u, v), (u + 0.6, v - 4)]))
        for an, r0, r1 in ((-90, 78, 62), (-62, 74, 60), (-118, 74, 60), (-38, 70, 58), (-142, 70, 58)):
            c, sn = math.cos(math.radians(an)), math.sin(math.radians(an)); gouge([(120 + c * (r1 - 32), 46 + sn * (r1 - 32)), (120 + c * (r0 - 32), 46 + sn * (r0 - 32))], 4.0, (0.1, 0.6))
        def late():
            for q in cuts: bl["red"].cut(P(q), 3.2, 1.0, "U")
        return late
    sheet("glasses", 240, 168, glasses, 43)

def load_png(path):
    img = bpy.data.images.load(path, check_existing=False)
    W, H = img.size; a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a)
    a = np.flipud(a.reshape(H, W, 4))[..., :3]
    if img.is_float:  # 16-bit PNGs load as linear floats; back to display sRGB
        a = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(np.clip(a, 0, None), 1 / 2.4) - 0.055)
    return np.clip(a, 0, 1)

def save_png(path, arr):
    H, W = arr.shape[:2]
    img = bpy.data.images.new("out", W, H, alpha=False)
    img.pixels.foreach_set(np.dstack([np.flipud(arr), np.ones((H, W, 1), np.float32)]).astype(np.float32).ravel())
    img.filepath_raw = path; img.file_format = "PNG"; img.save()

def down2(a):
    return a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2].reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean(axis=(1, 3))

def contact_sheet(out_dir, pulls):
    """Row 1: the pulls at ship size. Row 2: the carved block, and a crop of pull 1 at 200%."""
    ps = [down2(load_png(os.path.join(out_dir, "pull_%d.png" % i))) for i in range(1, pulls + 1)]
    blockimg = load_png(os.path.join(out_dir, "block.png"))
    big = load_png(os.path.join(out_dir, "pull_1.png"))
    h1, w1 = ps[0].shape[:2]
    gap = 12
    Wc = w1 * pulls + gap * (pulls + 1)
    crop_w = Wc - gap * 3 - blockimg.shape[1]
    crop_h = blockimg.shape[0]
    crop_w = min(crop_w, big.shape[1]); crop_h = min(crop_h, big.shape[0])
    cy, cx = int(big.shape[0] * 0.52), big.shape[1] - crop_w
    crop = big[cy:cy + crop_h, cx:cx + crop_w]
    Hc = gap * 3 + h1 + max(crop.shape[0], blockimg.shape[0])
    sheet = np.full((Hc, Wc, 3), 0.11, np.float32)
    for i, p in enumerate(ps):
        x = gap + i * (w1 + gap); sheet[gap:gap + h1, x:x + w1] = p
    y = gap * 2 + h1
    bh, bw = blockimg.shape[:2]; sheet[y:y + bh, gap:gap + bw] = blockimg
    sheet[y:y + crop.shape[0], gap * 2 + bw:gap * 2 + bw + crop.shape[1]] = crop
    save_png(os.path.join(out_dir, "contact.png"), sheet)

def main():
    if ASSET == "flakes":
        render_flakes(0.5 if PREVIEW else 1.0, os.path.join(OUT_ROOT, "flakes"), 16)
        print("LINOCUT done: flakes"); return
    if ASSET == "props":
        render_props(0.5 if PREVIEW else 1.0, os.path.join(OUT_ROOT, "props"), int(os.environ.get("LINOCUT_SAMPLES", "16")))
        print("LINOCUT done: props"); return
    fn, size, seed, kind = ASSETS[ASSET]
    s = 0.5 if PREVIEW else 1.0
    shape = (int(size[1] * s), int(size[0] * s))
    rng = np.random.default_rng(seed)
    blocks = fn(shape, rng, s)
    out_dir = os.path.join(OUT_ROOT, ASSET + ("-preview" if PREVIEW else ""))
    os.makedirs(out_dir, exist_ok=True)
    samples = 16 if PREVIEW else int(os.environ.get("LINOCUT_SAMPLES", "96"))
    if kind == "layer":
        render_layer(blocks, s, os.path.join(out_dir, ASSET + ".png"), samples)
        print("LINOCUT done:", out_dir); return
    pulls = PULLS if kind == "test" else 1  # backdrops are static; only small sprites boil
    for p in range(1, pulls + 1):
        render_pull(ASSET, blocks, p, s, os.path.join(out_dir, "pull_%d.png" % p), samples)
    if kind != "test":
        for name, lb in getattr(fn, "layers", {}).items():
            render_layer(lb, s, os.path.join(out_dir, name + ".png"), samples)
        if getattr(fn, "meta", None):
            import json
            json.dump(fn.meta, open(os.path.join(out_dir, "meta.json"), "w"))
        print("LINOCUT done:", out_dir); return
    render_block(blocks, "black", s, os.path.join(out_dir, "block.png"), 32 if PREVIEW else 128)
    contact_sheet(out_dir, PULLS)
    print("LINOCUT done:", out_dir)

if __name__ == "__main__":
    main()
