from PIL import Image, ImageFilter, ImageChops
import numpy as np
from scipy import ndimage
def trim(im,pad=0.0):
    bb=im.getchannel('A').point(lambda a:255 if a>8 else 0).getbbox(); im=im.crop(bb)
    s=int(max(im.size)*(1+pad)); c=Image.new('RGBA',(s,s)); c.paste(im,((s-im.width)//2,(s-im.height)//2)); return c
def sticker(im,border=0.055,outline=0.014,ink=(42,24,56)):
    """im: RGBA. returns square RGBA with white die-cut border + thin plum outline + soft shadow"""
    im=trim(im); S=1024; im=im.resize((int(S*0.8),int(S*0.8)),Image.LANCZOS)
    c=Image.new('RGBA',(S,S)); o=(S-im.width)//2; c.paste(im,(o,o)); a=np.array(c.getchannel('A'))>40
    a=ndimage.binary_fill_holes(a)
    b=int(S*border); ol=int(S*outline)
    yy,xx=np.mgrid[-b:b+1,-b:b+1]; disk=(xx*xx+yy*yy)<=b*b
    d=ndimage.distance_transform_edt(~a)
    white=d<=b; outer=d<=b+ol
    def soft(m): return Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.6))
    out=Image.new('RGBA',(S,S))
    sh=soft(outer).filter(ImageFilter.GaussianBlur(10)); shadow=Image.new('RGBA',(S,S),(42,24,56,0)); shadow.putalpha(sh.point(lambda v:int(v*0.35)))
    out.alpha_composite(shadow,(0,int(S*0.012)))
    lay=Image.new('RGBA',(S,S),ink+(255,)); lay.putalpha(soft(outer)); out.alpha_composite(lay)
    lay=Image.new('RGBA',(S,S),(255,253,250,255)); lay.putalpha(soft(white)); out.alpha_composite(lay)
    out.alpha_composite(c)
    return trim(out,0.02)
