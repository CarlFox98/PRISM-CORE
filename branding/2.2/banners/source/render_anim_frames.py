# Renders the animated offline banner's 3D layer (200 frames, 50 fps loop) on the RX 7900 XTX.
# Run:  "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -y prism-soft-brand-anim.blend -S Banner -P render_anim_frames.py
import bpy
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'HIP'
prefs.refresh_devices()
for d in prefs.devices:
    d.use = (d.type == 'HIP' and 'XTX' in d.name)
sc = bpy.data.scenes['Banner']
sc.cycles.device = 'GPU'
for col in sc.collection.children:
    col.hide_render = (col.name != 'layout_offline')
print('DEVICES', [(d.name, d.use) for d in prefs.devices], flush=True)
bpy.ops.render.render(animation=True, scene=sc.name)
print('ANIM_DONE', flush=True)
