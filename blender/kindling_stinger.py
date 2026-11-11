"""
PRISM Kindling: the stinger transition, built and rendered in Blender.

  blender --background --factory-startup --python blender/kindling_stinger.py -- [--preview]

Three sheets of hand-cut card stock (ochre, rust, plum: the hillside layers)
slide in from the right one after another and settle, so for a beat the
plum sheet covers the whole frame with a cut-paper maple leaf on it; that is
where OBS cuts to the new scene underneath. Then they peel away to the left,
front sheet first, revealing the new scene layer by layer. A flurry of paper
leaves rides the sheets' edges in and out. The background is transparent and a shadow
catcher lays the leaves' and sheets' shadows onto the scene below.

1920x1080, 60 fps, 72 frames (1.2 s). Transition point: frame 36 = 600 ms.
Frames go to blender/out/stinger/; scripts/kindling-stinger.sh encodes them
to stingers/kindling.webm (VP9 with alpha).
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in argv
W, H, FPS, N, MID = 1920, 1080, 60, 72, 36
rng = random.Random(1107)

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
try:
    cp = bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type = 'HIP'; cp.refresh_devices()
    for d in cp.devices: d.use = d.type != 'CPU'
    sc.cycles.device = 'GPU'
except Exception as e:
    print("GPU unavailable:", e)
sc.cycles.samples = 16 if PREVIEW else 48
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.fps = FPS
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.18   # leaves at speed smear a touch, like film
sc.frame_start, sc.frame_end = 1, N
world = bpy.data.worlds.new("sky"); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = srgb("#8A6A8E")
world.node_tree.nodes['Background'].inputs[1].default_value = 0.9

_mats = {}
def paper(hexc):
    if hexc in _mats: return _mats[hexc]
    m = bpy.data.materials.new("paper" + hexc); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexc); b.inputs['Roughness'].default_value = 0.92
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs: b.inputs[k].default_value = 0.12; break
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 0.35; n.inputs['Detail'].default_value = 8
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.10; bu.inputs['Distance'].default_value = 2.0
    nt.links.new(n.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    _mats[hexc] = m
    return m

def flat(name, pts, hexc, thick=3.0, bevel=0.6):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, 0, y)) for x, y in pts]); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(paper(hexc))
    s = ob.modifiers.new("card", 'SOLIDIFY'); s.thickness = thick; s.offset = 0
    if bevel:
        b = ob.modifiers.new("edge", 'BEVEL'); b.width = bevel; b.segments = 1; b.limit_method = 'ANGLE'
    return ob

def cut_edge(x, y0, y1, amp, rnd):
    """a vertical scissor cut: straight segments that wander"""
    pts, y = [], y0
    while y < y1:
        pts.append((x + amp * math.sin(y / 170.0 + rnd) + rnd * 6 + rng.uniform(-5, 5), y)); y += rng.uniform(40, 110)
    pts.append((x + rng.uniform(-6, 6), y1))
    return pts

def ease_out(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def ease_in(t):  t = max(0.0, min(1.0, t)); return t ** 3

SW = 2300                       # sheet width: covers 1920 with margin to spare
OFF = 960 + SW / 2 + 40         # centre x of a sheet just off either edge
IN_LEN, OUT_LEN = 24, 24
def sheet_x(f, in_at, out_at):
    """slide in from the right and stop dead centre, hold, then slide out left"""
    if f < out_at:
        return OFF * (1 - ease_out((f - in_at) / IN_LEN))
    return -OFF * ease_in((f - out_at) / OUT_LEN)

# camera: orthographic, looking at the X-Z plane, 1 unit = 1 px
cam = bpy.data.cameras.new("cam"); cam.type = 'ORTHO'; cam.ortho_scale = W; cam.clip_end = 5000
co = bpy.data.objects.new("cam", cam); bpy.context.collection.objects.link(co)
co.location = (0, -2000, 0); co.rotation_euler = (math.radians(90), 0, 0); sc.camera = co

sun = bpy.data.lights.new("sun", 'SUN'); sun.energy = 4.2; sun.color = (1.0, 0.86, 0.68); sun.angle = math.radians(3)
so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so)
so.rotation_euler = (math.radians(52), math.radians(-6), math.radians(-38))

fill = bpy.data.lights.new("fill", 'AREA'); fill.energy = 2.2e7; fill.size = 3000; fill.color = (1.0, 0.92, 0.85)
fo = bpy.data.objects.new("fill", fill); bpy.context.collection.objects.link(fo)
fo.location = (-400, -1800, 600); fo.rotation_euler = (math.radians(90), 0, math.radians(-12))

# the live scene sits behind everything: catch only the shadows thrown on it
me = bpy.data.meshes.new("catcher"); bm = bmesh.new()
bm.faces.new([bm.verts.new(v) for v in ((-3000, 0, -2000), (3000, 0, -2000), (3000, 0, 2000), (-3000, 0, 2000))]); bm.to_mesh(me); bm.free()
catcher = bpy.data.objects.new("catcher", me); bpy.context.collection.objects.link(catcher)
catcher.location = (0, 120, 0); catcher.is_shadow_catcher = True

# ---- the three sheets ----
# (colour, depth, frame it starts in, frame it starts out). In back to front,
# out front to back: the cover peels away layer by layer. The front sheet is
# still from frame 31 to 39, so the cut at MID (36) lands on a held frame.
SHEETS = [("#D99A3E", 80, 1, 46), ("#B4532A", 50, 4, 43), ("#4E3150", 20, 7, 40)]
sheets = []
for i, (hexc, depth, in_at, out_at) in enumerate(SHEETS):
    left = cut_edge(-SW / 2, -H / 2 - 80, H / 2 + 80, 26, rng.uniform(0, 6))
    right = cut_edge(SW / 2, -H / 2 - 80, H / 2 + 80, 30, rng.uniform(0, 6))
    ob = flat("sheet%d" % i, left + list(reversed(right)), hexc, thick=4, bevel=1.0)
    ob.location.y = depth
    sheets.append(ob)
    tilt = (1 if i % 2 else -1) * 1.4
    for f in range(1, N + 1):
        ob.location.x = sheet_x(f, in_at, out_at); ob.keyframe_insert("location", index=0, frame=f)
        moving = 0 if in_at + IN_LEN <= f < out_at else 1
        ob.rotation_euler.y = math.radians(tilt * moving * (0.5 + 0.5 * math.sin(f * 0.4)))
        ob.keyframe_insert("rotation_euler", index=1, frame=f)

# ---- the emblem on the front sheet: a cut maple leaf on a cream disc ----
front = sheets[-1]
disc_pts = [(math.cos(a) * 170 + rng.uniform(-2, 2), math.sin(a) * 170 + rng.uniform(-2, 2)) for a in [k * 2 * math.pi / 48 for k in range(48)]]
disc = flat("disc", disc_pts, "#F3E7CF", thick=3, bevel=0.6); disc.parent = front; disc.location = (0, -8, 0)
MAPLE = [(0,-10),(3,-4),(9,-6),(6,0),(10,3),(3,4),(0,10),(-3,4),(-10,3),(-6,0),(-9,-6),(-3,-4)]
leaf = flat("emblem", [(x * 11, -y * 11) for x, y in MAPLE], "#F08A3C", thick=3, bevel=0.6); leaf.parent = front; leaf.location = (0, -16, 6)
stem = flat("stem", [(-4, -40), (4, -40), (6, -150), (-2, -150)], "#6B4430", thick=3, bevel=0.4); stem.parent = front; stem.location = (0, -12, 0)

# ---- the leaf flurry ----
SHAPES = [MAPLE, [(0,-10),(5,-6),(4,-1),(7,2),(3,6),(0,10),(-3,6),(-7,2),(-4,-1),(-5,-6)], [(0,-11),(6,-3),(4,6),(0,11),(-4,6),(-6,-3)]]
COLS = ["#B4532A", "#D99A3E", "#8E2C3A", "#F6C35B", "#C9692E", "#4F6B45"]
COUNT = 70 if PREVIEW else 170
for k in range(COUNT):
    size = rng.uniform(4.0, 10.5)
    lf = flat("leaf%d" % k, [(x * size, -y * size) for x, y in rng.choice(SHAPES)], rng.choice(COLS), thick=1.6, bevel=0)
    bend = lf.modifiers.new("curl", 'SIMPLE_DEFORM'); bend.deform_method = 'BEND'; bend.deform_axis = 'Z'; bend.angle = math.radians(rng.uniform(-45, 45))
    # each leaf rides one sheet's leading edge in, or its trailing edge out,
    # a little ahead of it, drifting and tumbling
    i = rng.randrange(3); _, sdepth, in_at, out_at = SHEETS[i]
    going_in = rng.random() < 0.5
    depth = sdepth - rng.uniform(15, 70)
    y0 = rng.uniform(-H / 2 - 60, H / 2 + 60)
    ahead = rng.uniform(30, 320)
    lag = rng.uniform(-3, 3)
    spin = [rng.uniform(-3.5, 3.5) for _ in range(3)]
    for f in range(1, N + 1):
        x = sheet_x(f + lag, in_at, out_at)
        if going_in:
            edge = x - SW / 2 - ahead                      # ahead of the leading (left) edge on the way in
            if f + lag >= out_at: edge = -OFF - 400          # gone once its sheet stops
        else:
            edge = x + SW / 2 + ahead * 0.6                # trailing the right edge on the way out
            if f + lag < out_at: edge = OFF + 900            # waits offscreen right until its sheet leaves
        lf.location = (edge + 30 * math.sin(f * 0.21 + k), depth, y0 + 50 * math.sin(f * 0.09 + k * 1.7) - (f - MID) * 0.8)
        lf.rotation_euler = (spin[0] * f * 0.06 + k, spin[1] * f * 0.06, spin[2] * f * 0.06 + k * 0.7)
        lf.keyframe_insert("location", frame=f); lf.keyframe_insert("rotation_euler", frame=f)

d = os.path.join(HERE, "out", "stinger" + ("-preview" if PREVIEW else "")); os.makedirs(d, exist_ok=True)
if PREVIEW:
    for f in (10, 22, 36, 44, 52, 62):
        sc.frame_set(f); sc.render.filepath = os.path.join(d, "f%02d.png" % f); bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(d, ""); bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kindling-stinger.blend"))
print("KINDLING stinger done", d)
