"""Composite Blender frames with the fixed background/text layers and encode the 50 fps GIF."""
import sys, glob, os, subprocess, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
from PIL import Image
frames_dir, out, bayer = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv)>3 else '3'
fs = sorted(glob.glob(os.path.join(frames_dir, 'f_*.png')))
bg = Image.open(os.path.join(HERE,'anim_layers','layer_bg.png')).convert('RGBA'); tx = Image.open(os.path.join(HERE,'anim_layers','layer_text.png')).convert('RGBA')
os.makedirs('comp', exist_ok=True)
from scipy.ndimage import binary_dilation
ref = np.asarray(Image.open(fs[0]).convert('RGBA'), dtype=np.int16)
# pass 1: a pixel counts as animated only if it moves on >=5% of frames; one-off render specks stay locked to frame 1
cnt = np.zeros(ref.shape[:2], np.int32)
for f in fs[1:]:
    a = np.asarray(Image.open(f).convert('RGBA'), dtype=np.int16)
    cnt += (np.abs(a - ref).max(axis=2) > 3)
moving = binary_dilation(cnt >= max(2, int(0.05*len(fs))), iterations=3)
print('animated area: %.1f%% of frame' % (moving.mean()*100))
for i, f in enumerate(fs):
    a = np.asarray(Image.open(f).convert('RGBA'), dtype=np.int16)
    a = np.where(moving[..., None], a, ref)
    c = bg.copy(); c.alpha_composite(Image.fromarray(a.astype('uint8'), 'RGBA')); c.alpha_composite(tx)
    c.convert('RGB').save(f'comp/c_{i:04d}.png')
n = len(fs)
import imagequant
step=max(1,n//24); samp=[Image.open(f'comp/c_{i:04d}.png').convert('RGBA') for i in range(0,n,step)]
W,H=samp[0].size; mos=Image.new('RGBA',(W,H*len(samp)))
for k,im in enumerate(samp): mos.paste(im,(0,k*H))
q=imagequant.quantize_pil_image(mos,dithering_level=1.0,max_colors=256,min_quality=0,max_quality=100)
pal=(q.getpalette()[:768]+[0]*768)[:768]; pi=Image.new('RGB',(16,16)); pi.putdata([tuple(pal[i*3:i*3+3]) for i in range(256)]); pi.save('comp/pal.png')
subprocess.run(['ffmpeg','-v','error','-y','-framerate','50','-i','comp/c_%04d.png','-i','comp/pal.png','-lavfi',f'paletteuse=dither=bayer:bayer_scale={bayer}:diff_mode=rectangle','-loop','0',out],check=True)
subprocess.run(['gifsicle','-O3','-b',out],check=False)
print(n, 'frames', '%.2f MB' % (os.path.getsize(out)/1048576))
