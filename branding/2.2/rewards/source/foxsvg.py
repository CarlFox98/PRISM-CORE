def mir(p): return (512-p[0],p[1])
def half_path(start,segs):
    """segs: list of (c1,c2,p) cubic on right half from top-centre to bottom-centre; returns full symmetric closed path"""
    d=f"M{start[0]},{start[1]} "; pts=[start]
    for c1,c2,p in segs: d+=f"C{c1[0]},{c1[1]} {c2[0]},{c2[1]} {p[0]},{p[1]} "; pts.append(p)
    for i in range(len(segs)-1,-1,-1):
        c1,c2,p=segs[i]; p0=pts[i]; a,b,q=mir(c2),mir(c1),mir(p0)
        d+=f"C{a[0]},{a[1]} {b[0]},{b[1]} {q[0]},{q[1]} "
    return d+"Z"
HEAD=half_path((256,140),[((318,140),(368,168),(386,230)),((392,252),(406,268),(448,288)),((424,300),(410,304),(398,308)),((412,318),(422,326),(432,340)),((382,380),(318,412),(256,418))])
EAR_R="M300,176 C318,124 356,78 402,56 C414,112 408,172 388,226 Z"
EARIN_R="M322,184 C338,146 364,114 390,96 C394,134 390,172 378,206 Z"
def flip(d):
    import re
    nums=re.findall(r'[A-Z]|-?\d+\.?\d*,-?\d+\.?\d*',d); out=[]
    for t in nums:
        if ',' in t: x,y=t.split(','); out.append(f"{512-float(x):g},{y}")
        else: out.append(t)
    s=' '.join(out); return s.replace('M ','M').replace('C ','C').replace(' Z','Z')
MASK=half_path((256,322),[((292,298),(350,282),(480,282)),((480,350),(480,420),(480,470)),((400,470),(320,470),(256,470))])
OR='#F2741E'; CR='#FFF4E6'; DK='#3B2026'; INK='#2A1838'
def face(eyes='open',extra='',mouth='w'):
    E=''
    for x in (204,308):
        if eyes=='open': E+=f'<ellipse cx="{x}" cy="268" rx="17" ry="23" fill="{INK}"/><circle cx="{x-5}" cy="259" r="6" fill="#fff"/>'
        elif eyes=='happy': E+=f'<path d="M{x-20},274 Q{x},248 {x+20},274" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
        elif eyes=='flat': E+=f'<path d="M{x-20},268 L{x+20},268" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
    M={'w':f'<path d="M234,352 Q245,366 256,350 Q267,366 278,352" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>',
       'open':f'<path d="M236,348 Q256,392 276,348 Z" fill="{DK}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>','none':''}[mouth]
    return f'''
<defs><clipPath id="hc"><path d="{HEAD}"/></clipPath><clipPath id="erc"><path d="{EAR_R}"/></clipPath><clipPath id="elc"><path d="{flip(EAR_R)}"/></clipPath></defs>
<g stroke="{INK}" stroke-width="16" stroke-linejoin="round" fill="{INK}"><path d="{EAR_R}"/><path d="{flip(EAR_R)}"/><path d="{HEAD}"/></g>
<path d="{EAR_R}" fill="{OR}"/><path d="{flip(EAR_R)}" fill="{OR}"/>
<circle cx="404" cy="58" r="52" fill="{DK}" clip-path="url(#erc)"/><circle cx="108" cy="58" r="52" fill="{DK}" clip-path="url(#elc)"/>
<path d="{EARIN_R}" fill="{CR}"/><path d="{flip(EARIN_R)}" fill="{CR}"/>
<path d="{HEAD}" fill="{OR}"/>
<path d="{MASK}" fill="{CR}" clip-path="url(#hc)"/>
{E}
<path d="M236,318 Q256,312 276,318 Q272,336 256,340 Q240,336 236,318 Z" fill="{INK}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
{M}{extra}'''
def svg(body,vb="0 0 512 512"): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="1024" height="1024">{body}</svg>'
