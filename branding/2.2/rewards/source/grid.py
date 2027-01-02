import sys; sys.path.insert(0,'.')
from sticker import sticker
from icons import ICONS
from PIL import Image, ImageDraw, ImageFont
import os
os.makedirs('st',exist_ok=True)
keys=list(ICONS); C=6; W=300; H=380
rows=(len(keys)+C-1)//C; sh=Image.new('RGB',(C*W,rows*H),'#1A1030'); d=ImageDraw.Draw(sh)
try: fnt=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except: fnt=None
for i,k in enumerate(keys):
    t=ICONS[k][1]; im=sticker(Image.open(f'png/{k}.png').convert('RGBA'),border=0.045,outline=0.0); im.save(f'st/{k}.png')
    x=(i%C)*W; y=(i//C)*H
    tile=Image.new('RGB',(W-16,W-16),t); s=im.resize((W-56,W-56),Image.LANCZOS); tile.paste(s,(20,20),s); sh.paste(tile,(x+8,y+8))
    xx=x+30
    for z in (56,28):
        sm=im.resize((z,z),Image.LANCZOS); bg=Image.new('RGB',(z+8,z+8),t); bg.paste(sm,(4,4),sm); sh.paste(bg,(xx,y+W+2)); xx+=z+18
    d.text((xx+6,y+W+20),k,fill='#FFF7F0',font=fnt)
sh.save(sys.argv[1])
