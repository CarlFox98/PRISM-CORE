"""
PRISM Kindling: the paper fox, built and rendered in Blender.

Run headless (it builds everything from scratch, nothing to open first):
  blender --background --factory-startup --python blender/kindling_fox.py -- [sit|sleep|both] [--preview]

Makes the fox from the same cut shapes the SVG fox used (so it stays the
Kindling fox), but as real card stock: every piece has thickness, sits a
little in front of the one behind it so they shadow each other, and has a
paper-fibre bump. The ears are folded. A warm low sun rakes in from the
left, a cool sky fills the shadows, and a shadow catcher gives the paws a
contact shadow on whatever ridge the sprite stands on.

Animation is stop-motion: one key per frame, rendered at 8 fps.
  sit    48 frames (6 s): two tail swishes, a slow head tilt, breathing,
         one blink, one ear flick
  sleep  24 frames (3 s): a slow breath, one ear twitch

Lighting follows the scene the sprite lands in:
  sit         golden hour: the low sun rakes in from the left
  sit-night   the wallpaper at night: lit by the campfire on its right,
              a cool moon rim, deep blue sky fill; the firelight flickers
              frame to frame, baked in
  sleep       Stream Ending: curled up with the embers on its left

Frames go to blender/out/<pose>/0001.png ...; scripts/kindling-sprites.py
packs them into the sprite sheets the set ships. The .blend is saved next to
this script so the model can be opened and tweaked by hand.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
POSES = ["sit", "sit-night", "sleep"] if (not argv or argv[0] in ("both", "all")) else [argv[0]]
PREVIEW = "--preview" in argv

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)

COL = {"rust": "#C45A2B", "tail": "#B24E24", "cream": "#F3E7CF", "sock": "#2B211C"}
GROUND = 172.0          # SVG y of the ground line (per pose); Blender Z = GROUND - y
GROUNDS = {"sit": 172.0, "sit-night": 172.0, "sleep": 104.0}

# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        cp = bpy.context.preferences.addons['cycles'].preferences
        cp.compute_device_type = 'HIP'; cp.refresh_devices()
        for d in cp.devices: d.use = d.type != 'CPU'
        sc.cycles.device = 'GPU'
    except Exception as e:
        print("GPU unavailable, rendering on CPU:", e)
    sc.cycles.samples = 24 if PREVIEW else 96
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'   # palette hexes must come out as themselves
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.fps = 8
    w = bpy.data.worlds.new("sky"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = srgb("#7A5E86"); bg.inputs[1].default_value = 0.42
    return sc

_mats = {}
def paper(name):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new("paper_" + name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = srgb(COL[name])
    bsdf.inputs['Roughness'].default_value = 0.92
    for k in ('Specular IOR Level', 'Specular'):
        if k in bsdf.inputs: bsdf.inputs[k].default_value = 0.15; break
    # light through thin card: a little subsurface so backlit edges warm up
    if 'Subsurface Weight' in bsdf.inputs: bsdf.inputs['Subsurface Weight'].default_value = 0.08
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 1.6; noise.inputs['Detail'].default_value = 8
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.12; bump.inputs['Distance'].default_value = 0.4
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    _mats[name] = m
    return m

FIRE_W = 4.0e5          # campfire point light (scene units are SVG px, so watts look huge)
DEPTH_STEP = 2.4        # gap between paper layers (SVG units)
THICK = 0.7             # card thickness

def piece(name, pts, color, layer, pivot=None, parent=None):
    """A flat cut of card stock from SVG points, its origin at `pivot`."""
    px, py = pivot if pivot else pts[0]
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new(((x - px), 0.0, (py - y))) for x, y in pts]
    bm.faces.new(vs); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(paper(color))
    sol = ob.modifiers.new("card", 'SOLIDIFY'); sol.thickness = THICK; sol.offset = 0
    bev = ob.modifiers.new("edge", 'BEVEL'); bev.width = 0.18; bev.segments = 1; bev.limit_method = 'ANGLE'
    world = Vector((px, layer * DEPTH_STEP, GROUND - py))   # bigger layer = farther from the camera (at -Y)
    if parent:
        ob.parent = parent
        ob.location = world - parent.matrix_world.translation
    else:
        ob.location = world
    bpy.context.view_layer.update()
    return ob

def camera_and_lights(x0, x1, y0, y1, px_per_unit, light='sun', fire_x=None, frames=48):
    sc = bpy.context.scene
    w, h = x1 - x0, y1 - y0
    sc.render.resolution_x = round(w * px_per_unit); sc.render.resolution_y = round(h * px_per_unit)
    cam = bpy.data.cameras.new("cam"); cam.type = 'ORTHO'; cam.ortho_scale = max(w, h)
    co = bpy.data.objects.new("cam", cam); bpy.context.collection.objects.link(co)
    co.location = ((x0 + x1) / 2, -400, GROUND - (y0 + y1) / 2); co.rotation_euler = (math.radians(90), 0, 0)
    cam.clip_end = 1000
    sc.camera = co
    if light == 'sun':
        # the low November sun, raking in from the fox's left and a little in front
        sun = bpy.data.lights.new("sun", 'SUN'); sun.energy = 4.6; sun.color = (1.0, 0.78, 0.55); sun.angle = math.radians(2.5)
        so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so)
        so.rotation_euler = (math.radians(58), math.radians(-8), math.radians(-48))
        # a cool rim from behind-right so the back edge separates from the hill
        rim = bpy.data.lights.new("rim", 'SUN'); rim.energy = 1.1; rim.color = (0.70, 0.72, 1.0); rim.angle = math.radians(8)
        ro = bpy.data.objects.new("rim", rim); bpy.context.collection.objects.link(ro)
        ro.rotation_euler = (math.radians(-60), math.radians(10), math.radians(150))
    else:
        # night: the sky is a dim blue fill, the moon a cool rim from above,
        # and the campfire (at fire_x, SVG units, on the ground) does the work
        sc.world.node_tree.nodes['Background'].inputs[0].default_value = srgb("#2A3058")
        sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.30
        moon = bpy.data.lights.new("moon", 'SUN'); moon.energy = 0.55; moon.color = (0.72, 0.78, 1.0); moon.angle = math.radians(1)
        mo = bpy.data.objects.new("moon", moon); bpy.context.collection.objects.link(mo)
        mo.rotation_euler = (math.radians(-35), math.radians(15), math.radians(160))
        fire = bpy.data.lights.new("fire", 'POINT'); fire.color = (1.0, 0.52, 0.22); fire.shadow_soft_size = 6
        fo = bpy.data.objects.new("fire", fire); bpy.context.collection.objects.link(fo)
        fo.location = (fire_x, -26, 26)
        # flicker: one key per frame, a few incommensurate sines (loops cleanly)
        for f in range(1, frames + 1):
            t = (f - 1) / frames
            e = 1.0 + 0.16 * math.sin(2 * math.pi * 3 * t) + 0.09 * math.sin(2 * math.pi * 7 * t + 1.3) + 0.05 * math.sin(2 * math.pi * 11 * t + 0.4)
            fire.energy = FIRE_W * e; fire.keyframe_insert("energy", frame=f)
            fo.location.z = 26 + 3 * math.sin(2 * math.pi * 5 * t); fo.keyframe_insert("location", index=2, frame=f)
    # ground: catches only the shadow, so the sprite stands on any ridge
    me = bpy.data.meshes.new("ground"); bm = bmesh.new()
    s = 400
    bm.faces.new([bm.verts.new(v) for v in ((-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0))]); bm.to_mesh(me); bm.free()
    g = bpy.data.objects.new("ground", me); bpy.context.collection.objects.link(g)
    g.location = ((x0 + x1) / 2, 0, -0.4)   # just under the paws
    g.is_shadow_catcher = True

def key(ob, f, rot=None, scale=None):
    if rot is not None:
        ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        ob.scale = scale; ob.keyframe_insert("scale", frame=f)

def constant_interp():
    for a in bpy.data.actions:
        try:
            for fc in a.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
        except AttributeError:
            # 4.4+ layered actions
            for layer in a.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------------------------------------------------------------- the sitting fox
def build_sit(light='sun'):
    L = iter(range(40, 0, -1))   # first built = farthest back
    piece("backleg", [(54,126),(63,128),(64,170),(52,170)], "tail", next(L))
    piece("backsock", [(52,148),(63.5,148),(64,170),(52,170)], "sock", next(L))
    body = piece("body", [(50,58),(72,46),(86,60),(102,88),(114,124),(110,152),(94,166),(46,166),(46,140),(40,110),(40,88)], "rust", next(L), pivot=(76,166))
    piece("frontleg", [(38,110),(51,113),(52,170),(32,170),(36,150)], "rust", next(L), pivot=(42,170))
    piece("frontsock", [(35,144),(51.6,144),(52,170),(32,170),(35,150)], "sock", next(L), pivot=(42,170))
    # the brush wraps round in front of the paws, cream tip forward
    tail = piece("tail", [(100,122),(124,128),(142,146),(146,162),(136,171),(86,172),(40,172),(30,166),(48,160),(98,158),(112,150)], "tail", next(L), pivot=(102,136))
    piece("tailtip", [(48,160),(30,166),(24,172),(52,172)], "cream", next(L), pivot=(40,168), parent=tail)
    piece("bib", [(22,58),(40,64),(58,62),(52,84),(44,108),(36,90),(28,72)], "cream", next(L), pivot=(44,100), parent=body)
    backear = piece("backear", [(54,27),(61,3),(70,31)], "rust", next(L), pivot=(62,29))
    backin = piece("backear_in", [(59,11),(65,29),(59.5,28)], "sock", next(L), pivot=(62,29), parent=backear)
    head = piece("head", [(6,53),(28,38),(36,24),(50,25),(56,26),(69,30),(73,46),(61,61),(40,65),(18,60)], "rust", next(L), pivot=(56,60), parent=body)
    frontear = piece("frontear", [(35,25),(38,6),(50,26)], "rust", next(L), pivot=(43,26), parent=head)
    piece("frontear_in", [(39.5,13),(46,25),(41,26)], "sock", next(L), pivot=(43,26), parent=frontear)
    piece("cheek", [(6,53),(18,60),(32,60),(22,55)], "cream", next(L), pivot=(18,58), parent=head)
    piece("nose", [(4,52),(9,50),(10,55)], "sock", next(L), pivot=(7,53), parent=head)
    eye = piece("eye", [(26,45),(33,43),(31,47)], "sock", next(L), pivot=(30,45), parent=head)
    # reparent the back ear to the head keeping its world position
    bpy.context.view_layer.update()
    mw = backear.matrix_world.copy(); backear.parent = head; backear.matrix_parent_inverse = head.matrix_world.inverted(); backear.matrix_world = mw
    # folded ears: card creased at the base, tips leaning toward the viewer
    for ear in (frontear, backear): ear.rotation_euler = (math.radians(-22), 0, 0)
    base_ear = frontear.rotation_euler.copy()
    N = 48
    for f in range(1, N + 1):
        t = (f - 1) / N
        key(tail, f, rot=(0, math.radians(5.5 * math.sin(2 * math.pi * 2 * t)), 0))
        key(head, f, rot=(0, math.radians(-2.2 * math.sin(2 * math.pi * t + 0.6)), 0))
        key(body, f, scale=(1, 1, 1 + 0.014 * math.sin(2 * math.pi * 3 * t)))
        key(eye, f, scale=(1, 1, 0.15 if f in (14, 15) else 1))
        flick = {31: -24, 32: 9, 33: -5}.get(f, 0)
        lag = {32: -14, 33: 5}.get(f, 0)
        key(backear, f, rot=(base_ear.x, math.radians(flick), 0))
        key(frontear, f, rot=(base_ear.x, math.radians(lag), 0))
    constant_interp()
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, N
    # frame: SVG x -10..160, y -14..182 (keep in step with kindling-scene.js)
    # wallpaper at night: the fire sits ~154 units to the fox's right (see wallpaper.html)
    camera_and_lights(-10, 160, -14, 182, 2.0, light=light, fire_x=75 + 154, frames=N)

# ---------------------------------------------------------------- the sleeping fox
def build_sleep():
    L = iter(range(40, 0, -1))
    body = piece("body", [(30,70),(38,52),(56,38),(80,30),(106,30),(128,38),(146,52),(154,70),(152,86),(138,94),(40,94)], "rust", next(L), pivot=(92,96))
    tail = piece("tail", [(152,74),(156,88),(146,98),(120,102),(70,102),(34,100),(14,94),(10,86),(24,86),(48,90),(96,92),(128,88),(144,82)], "tail", next(L), pivot=(150,90))
    piece("tailtip", [(10,86),(14,94),(30,99),(36,92),(24,86)], "cream", next(L), pivot=(22,92), parent=tail)
    head = piece("head", [(14,76),(20,62),(32,52),(50,50),(62,58),(62,72),(52,82),(34,86),(20,84)], "rust", next(L), pivot=(40,84), parent=body)
    ear = piece("ear", [(34,54),(28,30),(48,50)], "rust", next(L), pivot=(41,52), parent=head)
    piece("ear_in", [(34,50),(31,37),(42,49)], "sock", next(L), pivot=(41,52), parent=ear)
    piece("cheek", [(14,76),(20,84),(34,86),(26,76)], "cream", next(L), pivot=(22,82), parent=head)
    piece("nose", [(12,74),(17,72),(16,78)], "sock", next(L), pivot=(15,75), parent=head)
    piece("eye", [(26,66),(36,68),(26,69)], "sock", next(L), pivot=(30,68), parent=head)
    ear.rotation_euler = (math.radians(-18), 0, 0)
    base = ear.rotation_euler.copy()
    N = 24
    for f in range(1, N + 1):
        t = (f - 1) / N
        key(body, f, scale=(1 + 0.008 * math.sin(2 * math.pi * t), 1, 1 + 0.035 * math.sin(2 * math.pi * t)))
        key(ear, f, rot=(base.x, math.radians({17: -16, 18: 6}.get(f, 0)), 0))
        key(tail, f, rot=(0, math.radians(0.8 * math.sin(2 * math.pi * t)), 0))
    constant_interp()
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, N
    # Stream Ending: the embers sit ~118 units to the fox's left (see stream-ending.html)
    camera_and_lights(-8, 168, -10, 112, 2.0, light='fire', fire_x=80 - 118, frames=N)

for pose in POSES:
    GROUND = GROUNDS[pose]
    reset(); _mats.clear()
    if pose == "sit": build_sit('sun')
    elif pose == "sit-night": build_sit('fire')
    else: build_sleep()
    d = os.path.join(OUT, pose + ("-preview" if PREVIEW else "")); os.makedirs(d, exist_ok=True)
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(d, "")
    if PREVIEW:
        sc.frame_set(31 if pose.startswith("sit") else 1)
        sc.render.filepath = os.path.join(d, "still.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kindling-fox-%s.blend" % pose))
    print("KINDLING done", pose, sc.render.resolution_x, sc.render.resolution_y)
