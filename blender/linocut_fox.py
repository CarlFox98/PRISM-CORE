"""
PRISM Linocut Winter: the fox (red fox, like the PFP, in a Santa hat).

Run headless:
  blender --background --factory-startup --python blender/linocut_fox.py -- <pose|all> [--preview]
  poses, all seamless loops at 60 fps: trot (1 s; it also
  tows the present sleigh), sit (4 s: tail swish, ear flick, blink,
  the hat's bobble swinging), sleep (4 s), lookup (4 s)
  --part i/n renders every n-th frame from i, to split a pose across processes

Every frame is its own carved and printed block: the drawing is posed, carved
into a red, a black and a blue block, inked and pulled. At 60 fps a fresh hand
for every frame would be static, so one hand carves the whole loop: the same
wobble follows each cut from frame to frame (steady_wobble) and every pull
uses the same ink, paper and register. Only the drawing moves.

  red    body, head, tail, the hat
  black  keyline, socks, ear backs, eye, nose
  blue   the shadow on the snow
  paper  (carved out of the red) chest, cheeks, tail tip, hat trim, bobble

Frames: blender/out/linocut/fox/<pose>/NNNN.png (RGBA, 2x).
scripts/linocut-sprites.py packs them into the sheets the set ships.
"""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import linocut_print as L

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
POSE = next((a for a in argv if not a.startswith("--") and "/" not in a), "all")
PREVIEW = "--preview" in argv
PART = tuple(int(x) for x in argv[argv.index("--part") + 1].split("/")) if "--part" in argv else (0, 1)
CANVAS = (480, 420)          # design units (1x); rendered at 2x (room under the shadow)
GROUND = 372

# ---------------------------------------------------------------- shape helpers

def cr(pts, n=10, closed=True):
    """Catmull-Rom through control points: soft, drawn-looking curves."""
    p = np.asarray(pts, float)
    if closed: p = np.vstack([p[-1:], p, p[:2]])
    else: p = np.vstack([p[:1], p, p[-1:]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed: out.append(p[-2])
    return np.array(out)

def circle(cx, cy, r, n=28):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)])

def ellipse(cx, cy, rx, ry, rot=0.0, n=32):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x, y = rx * np.cos(a), ry * np.sin(a); c, s = math.cos(rot), math.sin(rot)
    return np.column_stack([cx + x * c - y * s, cy + x * s + y * c])

def bump(t, at, width):
    """0 -> 1 -> 0, smooth, centred on `at` (t in loop time): blinks and flicks."""
    d = abs(t - at) / width
    return 0.0 if d >= 1 else 0.5 + 0.5 * math.cos(math.pi * d)

def limb(p0, p1, w0, w1):
    """A tapered leg segment with rounded ends."""
    (x0, y0), (x1, y1) = p0, p1
    a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a), math.cos(a)
    pts = []
    for t in np.linspace(-math.pi / 2, math.pi / 2, 9):
        pts.append((x1 + w1 * math.cos(a + t), y1 + w1 * math.sin(a + t)))
    for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 9):
        pts.append((x0 + w0 * math.cos(a + t), y0 + w0 * math.sin(a + t)))
    return np.array(pts)

def zig(p, depth, every=2):
    """Fluffy edge: push alternate points outward (for cheek ruffs and tail fur)."""
    p = np.asarray(p, float).copy(); c = p.mean(axis=0)
    for i in range(0, len(p), every):
        v = p[i] - c; p[i] = p[i] + v / (np.hypot(*v) + 1e-9) * depth
    return p

def rot(pts, cx, cy, ang):
    p = np.asarray(pts, float) - (cx, cy); c, s = math.cos(ang), math.sin(ang)
    return np.column_stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c]) + (cx, cy)

# ---------------------------------------------------------------- the fox, posed

HS = 1.4   # head scale: chibi proportions, the head nearly as big as the body

def head(parts, hx, hy, tilt, ear_flick, blink, pom_swing):
    """Head around (hx, hy) facing right. Round skull, short snout, a big eye,
    one ear up and the Santa hat pulled over the other, flopping back."""
    R = lambda pts: rot((np.asarray(pts, float) - (hx, hy)) * HS + (hx, hy), hx, hy, tilt)
    skull = cr([(hx - 40, hy + 10), (hx - 38, hy - 22), (hx - 12, hy - 42), (hx + 22, hy - 40), (hx + 44, hy - 14),
                (hx + 64, hy + 4), (hx + 71, hy + 14), (hx + 60, hy + 26), (hx + 30, hy + 34), (hx - 14, hy + 34)])
    parts["red"] += [R(skull)]
    # the hat: a full red cone up from the trim, its top folding over and
    # hanging back down behind the head, the bobble on the end swinging
    tipx, tipy = hx - 70 + pom_swing * 8, hy - 58 + abs(pom_swing) * 5
    cone = cr([(hx - 42, hy - 40), (hx - 48, hy - 64), (hx - 58, hy - 78), (tipx + 6, tipy - 4), (tipx + 14, tipy - 18),
               (hx - 44, hy - 100), (hx - 14, hy - 114), (hx + 8, hy - 100), (hx + 20, hy - 70), (hx + 22, hy - 48)], 8)
    parts["red"] += [R(cone)]
    parts["red_cuts"] += [(R(cr([(hx - 30, hy - 58), (hx - 30, hy - 88), (hx - 14, hy - 104)], 6, closed=False)), 1.8),
                          (R(cr([(hx - 40, hy - 92), (hx - 56, hy - 84), (tipx + 12, tipy - 8)], 6, closed=False)), 1.6)]
    band = cr([(hx - 46, hy - 32), (hx - 32, hy - 48), (hx - 4, hy - 54), (hx + 22, hy - 50), (hx + 26, hy - 40), (hx + 0, hy - 43), (hx - 28, hy - 37), (hx - 42, hy - 26)], 6)
    parts["hat_trim"] += [R(zig(band, 2.0, 2))]
    parts["hat_trim"] += [R(zig(circle(tipx + 7, tipy - 3, 14, 18), 2.4, 2))]
    # the ear that's out: base behind the trim, tip up and a little forward, flicks
    fa = -0.05 + ear_flick
    ear = rot(cr([(hx + 6, hy - 40), (hx + 26, hy - 100), (hx + 42, hy - 30)], 6), hx + 24, hy - 38, fa)
    ear_in = rot(cr([(hx + 16, hy - 46), (hx + 26, hy - 86), (hx + 34, hy - 44)], 5), hx + 24, hy - 38, fa)
    parts["red"] += [R(ear)]
    parts["paper"] += [R(ear_in)]
    parts["black"] += [R(rot(cr([(hx + 19, hy - 76), (hx + 26, hy - 100), (hx + 33, hy - 76)], 5), hx + 24, hy - 38, fa))]
    parts["red_cuts"] += [(R(rot(cr([(hx + 4, hy - 44), (hx + 12, hy - 72), (hx + 22, hy - 94)], 5, closed=False), hx + 24, hy - 38, fa)), 1.8)]
    # white muzzle and cheek below the eye line, a fluffy ruff at the back
    cheek = cr([(hx - 34, hy + 26), (hx - 22, hy + 8), (hx + 4, hy + 6), (hx + 40, hy + 8), (hx + 69, hy + 16), (hx + 58, hy + 27), (hx + 28, hy + 36), (hx - 6, hy + 44), (hx - 28, hy + 46)], 6)
    parts["paper"] += [R(zig(cheek, 3.5, 3))]
    # the eye closes by squashing to a line, so the shape count never changes
    op = 1 - float(blink)
    if op > 0.12:
        parts["black"] += [R(ellipse(hx + 18, hy - 9 + 2 * (1 - op), 10.5, max(12.5 * op, 1.8)))]
        if op > 0.55: parts["paper_dots"] += [R(circle(hx + 22, hy - 14 + 4 * (1 - op), 3.6 * op, 12))]
    else:
        parts["black"] += [R(ellipse(hx + 18, hy - 7, 10.5, 1.8))]
    parts["black"] += [R(ellipse(hx + 71, hy + 12, 6.5, 5.5))]
    parts["black_lines"] += [(R(cr([(hx + 48, hy + 26), (hx + 56, hy + 30), (hx + 65, hy + 25)], 5, closed=False)), 1.8)]

def fox_sit(t, tilt=-0.04, lift=0.0):
    """t in [0, 1): the 4 s idle. Tail swish twice, an ear flick, a blink, the
    bobble swinging, two slow breaths, the head tipping a little."""
    parts = {k: [] for k in ("red", "black", "paper", "paper_dots", "hat_trim", "black_lines", "red_cuts", "blue")}
    ph = 2 * math.pi * t
    breath = 1.5 * math.sin(2 * ph)
    swish = math.sin(2 * ph)
    flick = -0.35 * (bump(t, 0.56, 0.030) + 0.6 * bump(t, 0.62, 0.030))
    blink = bump(t, 0.33, 0.028)
    pom = math.sin(2 * ph + 1.0)
    tilt = tilt + 0.05 * math.sin(ph)
    # tail first (behind), curled round the front paws on the snow
    tip_lift = 10 * swish
    tail = cr([(178, 332), (138, 330), (108, 348), (112, 372), (160, 384), (236, 382), (300, 374 - tip_lift),
               (318, 360 - tip_lift), (296, 352 - tip_lift * 0.6), (232, 358), (180, 352)], 7)
    tail = zig(tail, 3, 3)
    parts["red"] += [tail]
    parts["red_cuts"] += [(cr([(150, 340), (196, 350), (240, 352), (290, 352 - tip_lift * 0.6)], 6, closed=False), 2.6)]
    parts["paper"] += [zig(cr([(268, 378 - tip_lift * 0.8), (300, 374 - tip_lift), (318, 360 - tip_lift), (300, 352 - tip_lift * 0.6), (276, 358 - tip_lift * 0.4)], 6), 3, 2)]
    # body: a round, sitting pear
    body = cr([(150, 360), (142, 314), (160, 260), (204, 226 - breath), (254, 214 - breath), (286, 236 - breath),
               (292, 284), (282, 334), (262, 364), (200, 370)], 9)
    parts["red"] += [body]
    parts["paper"] += [zig(cr([(254, 222 - breath), (286, 240 - breath), (290, 290), (278, 330), (262, 332), (252, 290), (246, 246)], 6), 3, 3)]  # chest bib
    # haunch line and a little fur carving
    parts["red_cuts"] += [(cr([(170, 352), (166, 312), (184, 282), (214, 272)], 6, closed=False), 3.0)]
    for k in range(5):
        y = 250 + k * 18
        parts["red_cuts"] += [(np.array([(196 + k * 3, y), (186 + k * 3, y + 9)]), 1.8)]
    # front legs: red, then black socks; the far one first and darker
    parts["black"] += [limb((246, 300), (242, 362), 13, 12)]
    parts["red"] += [limb((268, 276), (268, 328), 17, 15)]
    parts["black"] += [limb((268, 322), (270, 362), 15, 14), ellipse(277, 366, 17, 9)]
    # head on top
    head(parts, 280 - lift * 0.4, 196 - breath - lift, tilt, flick, blink, pom)
    parts["blue"] += [ellipse(214, GROUND + 6, 120, 9)]
    return parts

def fox_trot(t):
    """t in [0, 1): one trot stride in 8 frames, facing right. Diagonal pairs
    move together; the body bobs, the tail streams, the bobble lags behind."""
    parts = {k: [] for k in ("red", "black", "paper", "paper_dots", "hat_trim", "black_lines", "red_cuts", "blue")}
    ph = 2 * math.pi * t
    bob = 5 * math.sin(ph) ** 2
    by = 296 - bob
    # tail streaming behind, with a gentle wave
    w = 8 * math.sin(ph + 1.2)
    tail = zig(cr([(150, by - 18), (104, by - 36 + w * 0.4), (52, by - 44 + w), (30, by - 30 + w), (60, by - 14 + w * 0.6), (110, by + 2), (150, by + 4)], 8), 3, 3)
    parts["red"] += [tail]
    parts["paper"] += [zig(cr([(64, by - 42 + w), (40, by - 40 + w), (28, by - 30 + w), (44, by - 20 + w), (62, by - 22 + w)], 6), 2.5, 2)]
    # legs: (hip/shoulder x, phase offset, near?)
    legs = [(176, 0.0, False), (282, math.pi, False), (176, math.pi, True), (282, 0.0, True)]
    def leg(x0, off, near):
        a = 0.55 * math.sin(ph + off)
        lift = max(0.0, math.sin(ph + off + math.pi / 2)) * 12
        hip = (x0, by + 12)
        knee = (x0 + 28 * math.sin(a), by + 14 + 32 * math.cos(a))
        paw = (knee[0] + 24 * math.sin(a * 0.5) + (6 if x0 > 200 else -4), min(GROUND - 8, knee[1] + 34) - lift)
        return hip, knee, paw
    for x0, off, near in legs:
        hip, knee, paw = leg(x0, off, near)
        if not near:
            parts["black"] += [limb(hip, knee, 11, 9), limb(knee, paw, 9, 8)]
        else:
            parts["red_legs"] = parts.get("red_legs", []) + [limb(hip, knee, 14, 11)]
            parts["black"] += [limb(knee, paw, 10, 9), ellipse(paw[0] + 5, paw[1] + 3, 12, 6)]
    body = cr([(140, by - 10), (176, by - 38), (240, by - 46), (296, by - 40), (322, by - 14), (306, by + 22), (250, by + 30), (190, by + 30), (148, by + 16)], 9)
    parts["red"] += [body] + parts.pop("red_legs", [])
    parts["paper"] += [zig(cr([(300, by - 20), (322, by - 10), (310, by + 18), (280, by + 26), (288, by + 2)], 6), 3, 2)]
    parts["red_cuts"] += [(cr([(190, by + 22), (176, by - 4), (196, by - 26)], 6, closed=False), 2.6)]
    for k in range(4):
        parts["red_cuts"] += [(np.array([(214 + k * 18, by - 34), (206 + k * 18, by - 24)]), 1.8)]
    head(parts, 326, by - 58, 0.06 + 0.03 * math.sin(ph * 2), 0.06 * math.sin(ph * 2), 0.0, -0.8 + 0.5 * math.sin(ph - 1.5))
    parts["blue"] += [ellipse(230, GROUND + 6, 110, 8)]
    return parts

def fox_lookup(t):
    """NYE: sitting, head tipped right back to watch the fireworks, ears up,
    the tail going a little quicker."""
    return fox_sit(t, tilt=-0.42, lift=6.0)

def fox_sleep(t):
    """Stream Ending: curled up on the snow, nose under the tail, eyes shut,
    the hat slipped down. A slow breath and one ear twitch in 4 s."""
    parts = {k: [] for k in ("red", "black", "paper", "paper_dots", "hat_trim", "black_lines", "red_cuts", "blue")}
    ph = 2 * math.pi * t
    br = 2.2 * math.sin(ph)
    twitch = -0.30 * bump(t, 0.72, 0.035)
    # the curled body: a low loaf
    body = cr([(110, 368), (104, 336), (130, 306 - br), (190, 292 - br), (250, 296 - br), (296, 316 - br * 0.6), (318, 350), (300, 372), (200, 378)], 9)
    parts["red"] += [body]
    parts["red_cuts"] += [(cr([(134, 362), (128, 334), (150, 314 - br), (186, 306 - br)], 6, closed=False), 2.8)]
    for k in range(5):
        parts["red_cuts"] += [(np.array([(176 + k * 20, 302 - br), (170 + k * 20, 312 - br)]), 1.8)]
    # head resting down on the snow at the front, eyes shut, hat slipping back
    head(parts, 306, 322 - br * 0.4, 0.30, twitch, 1.0, -1.0 + 0.08 * math.sin(ph))
    # the tail wraps round the front and over the nose, white tip by the snout
    tail = zig(cr([(120, 360), (150, 384), (240, 388), (330, 382), (382, 366), (392, 350), (370, 346), (330, 360), (240, 368), (160, 366)], 8), 3, 3)
    parts["red"] += [tail]
    parts["red_cuts"] += [(cr([(160, 366), (240, 370), (330, 362), (368, 348)], 6, closed=False), 2.6)]
    parts["paper"] += [zig(cr([(352, 380), (384, 368), (392, 350), (372, 346), (350, 360)], 6), 3, 2)]
    parts["blue"] += [ellipse(240, GROUND + 6, 150, 9)]
    return parts

FPS = 60
POSES = {"trot": (fox_trot, 60), "sit": (fox_sit, 240), "sleep": (fox_sleep, 240), "lookup": (fox_lookup, 240)}

# ---------------------------------------------------------------- one hand for the whole loop

class steady_wobble:
    """L.wobble, but the n-th cut of every frame gets the same hand: the noise
    is laid along the cut's length as a fraction, from a seed that depends only
    on which cut it is, so an edge keeps its nicks while the fox moves."""
    N = 360
    def __init__(self): self.i = 0
    def __call__(self, rng, pts, amp, wave=60.0, closed=True, step=3.0):
        self.i += 1
        g = np.random.default_rng(40000 + self.i)
        p = np.asarray(pts, float)
        ring = np.vstack([p, p[:1]]) if closed else p
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ring, axis=0).T))])
        t = np.linspace(0, d[-1], self.N, endpoint=not closed)
        q = np.column_stack([np.interp(t, d, ring[:, 0]), np.interp(t, d, ring[:, 1])])
        e = np.roll(q, -1, 0) - np.roll(q, 1, 0) if closed else np.gradient(q, axis=0)
        nrm = np.column_stack([-e[:, 1], e[:, 0]]); nrm /= np.hypot(*nrm.T)[:, None] + 1e-9
        a = np.linspace(0, 2 * math.pi, self.N, endpoint=False)
        off = np.zeros(self.N)
        k0 = 7 + self.i % 4                       # a fixed number of waves round each cut
        for k in range(2, k0 + 8): off += g.standard_normal() * np.sin(k * a + g.uniform(0, 2 * math.pi)) / k0 ** 0.5
        return q + nrm * (off * amp * 0.8)[:, None]

# ---------------------------------------------------------------- carve, print, cut out

def carve_frame(parts, rng, s):
    W, H = int(CANVAS[0] * 2 * s), int(CANVAS[1] * 2 * s)
    shape = (H, W)
    k = 2 * s
    P = lambda pts: np.asarray(pts, float) * k
    blocks = {n: L.Block(shape, rng, s) for n in L.INKS}
    red, black, blue = blocks["red"], blocks["black"], blocks["blue"]
    for p in parts["red"]: red.add(P(p), amp=0.9, wave=14)
    for p in parts["paper"]: red.remove(P(p), amp=0.8)
    for p in parts["hat_trim"]: red.remove(P(p), amp=0.8)
    sil = red.ink.copy()
    for p in parts["paper"] + parts["hat_trim"]: sil |= L.fill_poly(shape, P(p))
    for p in parts["black"]:
        m = L.fill_poly(shape, L.wobble(rng, P(p), 0.8 * s, 14 * s)); black.ink |= m; sil |= m
    for p in parts["paper_dots"]:
        glint = L.fill_poly(shape, P(p)); black.ink &= ~glint; red.ink &= ~glint   # bare paper, not the red under it
    # keyline: a thin black edge round the whole figure (the key block),
    # broken in places, as a cutter leaves it
    sb = L.blur(sil.astype(np.float32), 4.2 * s)
    edge = (sb > 0.10) & (sb < 0.62)
    gaps = L.noise(rng, shape, 22 * s, 22 * s) > 0.30
    black.ink |= edge & gaps
    sil |= sb > 0.10
    for p in parts["blue"]: blue.add(P(p), amp=1.5, wave=30)
    for b in blocks.values(): b.finish_design(clear_band=6, ridge_spacing=6, ridge_keep=0.25)
    for pts, w in parts["red_cuts"]: red.cut(P(pts), w * s * 2 * 0.9, 1.0, "V")
    for pts, w in parts["black_lines"]:
        sl, d = L.stroke_field(shape, P(pts), w * k * 0.8, "U", (0.2, 0.2))
        if sl: black.h[sl] = np.maximum(black.h[sl], (d > 0.3).astype(np.float32)); sil[sl] |= d > 0.3
    alpha = np.clip(L.blur(sil.astype(np.float32), 0.8 * s) * 1.4, 0, 1)
    shadow = L.blur(blue.ink.astype(np.float32), 0.8 * s)
    return blocks, alpha, shadow

def render_frame(blocks, frame, s, out_png, samples):
    """One pull on the fox's sheet of paper; paper fixed, ink and registration fresh."""
    H, W = blocks["red"].h.shape
    sc, gpu = L.reset_scene(); sc.cycles.samples = samples
    wu, hu = W / 100, H / 100
    L.ortho_cam(sc, wu, hu, W, H)
    alb, ph = L.paper_sheet(np.random.default_rng(77), (H, W), s)   # same sheet every frame
    rng = np.random.default_rng(5000)                  # and the same pull: no flicker at 60 fps
    m = bpy.data.materials.new("paper"); m.use_nodes = True; nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.95
    ta = L.img_node(nt, L.np_image("paper_alb", L.to_lin(alb))); nt.links.new(ta.outputs["Color"], bsdf.inputs["Base Color"])
    th = L.img_node(nt, L.np_image("paper_h", ph)); bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.004
    nt.links.new(th.outputs["Color"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    L.plane("paper", wu, hu, 0, m)
    paper_lin = L.to_lin(L.hexrgb(L.PAPER))
    for li, name in enumerate(L.PRINT_ORDER):
        dens = L.ink_pull(blocks[name], rng, ph, s, body=L.INK_BODY.get(name, 0.0) + (0.08 if name == "red" else 0))
        filt = np.clip(L.to_lin(L.hexrgb(L.INKS[name])) / paper_lin, 0, 1)
        mi = bpy.data.materials.new("ink_" + name); mi.use_nodes = True; nt = mi.node_tree
        for n in list(nt.nodes):
            if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tex = L.img_node(nt, L.np_image("dens_" + name, dens))
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[6].default_value = (1, 1, 1, 1); mix.inputs[7].default_value = (*filt, 1)
        nt.links.new(tex.outputs["Color"], mix.inputs[0]); nt.links.new(mix.outputs[2], tr.inputs["Color"])
        nt.links.new(tr.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        o = L.plane("ink_" + name, wu, hu, 0.002 * (li + 1), mi)
        o.location.x += rng.normal(0, 0.7) * s / 100; o.location.y += rng.normal(0, 0.7) * s / 100
        o.rotation_euler.z = math.radians(rng.normal(0, 0.15))
    L.sun(sc, "scan", math.pi * 0.92, 90, 0)
    L.sun(sc, "rake", math.pi * 0.08 / math.cos(math.radians(70)), 20, -135)
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)

def cut_out(png, alpha, shadow):
    """Cut the printed figure out of its sheet: alpha = figure + its shadow on the snow."""
    img = bpy.data.images.load(png, check_existing=False)
    W, H = img.size; a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a)
    a = a.reshape(H, W, 4)
    if img.is_float:
        a[..., :3] = np.where(a[..., :3] <= 0.0031308, a[..., :3] * 12.92, 1.055 * np.power(np.clip(a[..., :3], 0, None), 1 / 2.4) - 0.055)
    al = np.flipud(np.maximum(alpha, shadow))
    a[..., 3] = al
    out = bpy.data.images.new("cut", W, H, alpha=True)
    out.pixels.foreach_set(np.clip(a, 0, 1).ravel())
    out.filepath_raw = png; out.file_format = "PNG"; out.save()

def main():
    s = 0.5 if PREVIEW else 1.0
    poses = list(POSES) if POSE == "all" else [POSE]
    samples = int(os.environ.get("LINOCUT_SAMPLES", "4")) if PREVIEW else int(os.environ.get("LINOCUT_SAMPLES", "64"))
    for pose in poses:
        fn, n = POSES[pose]
        out_dir = os.path.join(L.OUT_ROOT, "fox", pose + ("-preview" if PREVIEW else ""))
        os.makedirs(out_dir, exist_ok=True)
        for f in range(PART[0], n, PART[1]):
            rng = np.random.default_rng(900)
            L.wobble = steady_wobble()
            blocks, alpha, shadow = carve_frame(fn(f / n), rng, s)
            png = os.path.join(out_dir, "%04d.png" % (f + 1))
            render_frame(blocks, f, s, png, samples)
            cut_out(png, alpha, shadow)
        print("FOX done:", out_dir)

if __name__ == "__main__":
    main()
