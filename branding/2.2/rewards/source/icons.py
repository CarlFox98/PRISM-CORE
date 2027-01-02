from foxsvg import *
import foxsvg
W='#FFFDFA'; MINT='#7FE3BF'; SKY='#7CC0FF'; LIL='#B9A2FF'; PINK='#FF8FB4'; PEACH='#FFA98F'; BUT='#FFD27A'
WATER='#4FA9F5'; WOOD='#D9955A'; WOODD='#B8743F'; RED='#FF4E3A'; GOLD='#FFC93C'
S=13
def o(extra=''): return f'stroke="{INK}" stroke-width="{S}" stroke-linejoin="round" stroke-linecap="round" paint-order="stroke" {extra}'
def eyes_svg(kind):
    E=''
    for i,x in enumerate((204,308)):
        k=-1 if i==0 else 1
        if kind=='open': E+=f'<ellipse cx="{x}" cy="268" rx="17" ry="23" fill="{INK}"/><circle cx="{x-5}" cy="259" r="6" fill="#fff"/>'
        elif kind=='happy': E+=f'<path d="M{x-20},274 Q{x},248 {x+20},274" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
        elif kind=='flat': E+=f'<path d="M{x-20},270 L{x+20},270" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
        elif kind=='shock': E+=f'<circle cx="{x}" cy="266" r="24" fill="#fff" stroke="{INK}" stroke-width="7"/><circle cx="{x}" cy="268" r="9" fill="{INK}"/>'
        elif kind=='squint':
            a=x-k*14; b=x+k*14
            E+=f'<path d="M{a},252 L{b},268 L{a},284" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
        elif kind=='hearts': E+=f'<g transform="translate({x-26},{240}) scale(0.26)"><path d="M100,180 C20,120 10,40 75,45 C92,47 100,62 100,70 C100,62 108,47 125,45 C190,40 180,120 100,180Z" fill="#FF5C93" {o()} stroke-width="22"/></g>'
        elif kind in ('sly','sad'):
            E+=f'<path d="M{x-19},266 A19,19 0 0 0 {x+19},266 Z" fill="{INK}"/><path d="M{x-23},265 L{x+23},265" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
            if kind=='sad': E+=f'<path d="M{x-22},{230+(8 if k<0 else -2)} L{x+22},{230+(-2 if k<0 else 8)}" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
        elif kind=='shadow': E+=f'<circle cx="{x}" cy="268" r="15" fill="#fff"/><circle cx="{x}" cy="268" r="26" fill="#fff" opacity="0.25"/>'
    return E
MOUTH={'w':foxsvg.face.__defaults__ and None}
def mouth_svg(kind):
    return {'w':f'<path d="M234,352 Q245,366 256,350 Q267,366 278,352" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>',
     'open':f'<path d="M236,348 Q256,392 276,348 Z" fill="{DK}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/><path d="M246,370 Q256,380 266,370" fill="none" stroke="{PINK}" stroke-width="7" stroke-linecap="round"/>',
     'frown':f'<path d="M234,364 Q256,346 278,364" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>',
     'flat':f'<path d="M238,356 L274,356" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>',
     'fang':f'<path d="M226,346 Q256,404 286,346 Z" fill="{DK}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/><path d="M234,350 L242,368 L250,351 Z M278,350 L270,368 L262,351 Z" fill="#fff"/>',
     'smirk':f'<path d="M238,352 Q262,368 282,344" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>',
     'cat':f'<path d="M232,350 Q244,364 256,350 Q268,364 280,350" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="M244,358 Q256,372 268,358" fill="none" stroke="{PINK}" stroke-width="0"/>',
    }[kind]
uid=[0]
def head(eyes='open',mouth='w',extra='',over=''):
    uid[0]+=1; u=uid[0]
    b=foxsvg.face('none',mouth='none')  # base without eyes/mouth
    b=b.replace('id="hc"',f'id="hc{u}"').replace('url(#hc)',f'url(#hc{u})').replace('id="erc"',f'id="erc{u}"').replace('url(#erc)',f'url(#erc{u})').replace('id="elc"',f'id="elc{u}"').replace('url(#elc)',f'url(#elc{u})')
    ov=''
    if over=='shadow': ov=f'<path d="M0,0 H512 V300 Q256,250 0,300 Z" fill="#2A1838" opacity="0.78" clip-path="url(#hc{u})"/>'
    return b+ov+eyes_svg(eyes)+mouth_svg(mouth)+extra
def place(inner,x,y,s): return f'<g transform="translate({x},{y}) scale({s})">{inner}</g>'
SWEAT=f'<path d="M408,190 C392,222 384,236 384,248 A24,24 0 0 0 432,248 C432,236 424,222 408,190Z" fill="{SKY}" {o()} stroke-width="8"/><path d="M398,246 Q398,236 404,228" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round"/>'
def heart(x,y,s,c=PINK): return place(f'<path d="M100,180 C20,120 10,40 75,45 C92,47 100,62 100,70 C100,62 108,47 125,45 C190,40 180,120 100,180Z" fill="{c}" {o()}/>',x,y,s)
# ---------- props (local 0..240 box) ----------
P={}
P['clicker']=f'''<path d="M120,46 a22,22 0 1 1 0.1,0" fill="none" stroke="{INK}" stroke-width="22"/><path d="M120,46 a22,22 0 1 1 0.1,0" fill="none" stroke="{LIL}" stroke-width="9"/>
<rect x="45" y="60" width="150" height="170" rx="62" fill="{SKY}" {o()}/><circle cx="120" cy="140" r="44" fill="{W}" {o('stroke-width="8"')}/><circle cx="120" cy="140" r="30" fill="{PINK}"/><circle cx="110" cy="129" r="8" fill="#fff" opacity=".8"/>
<path d="M205,70 l24,-16 M214,110 l28,0 M205,150 l24,16" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'''
P['cup']=f'''<path d="M150,120 L196,6" stroke="{INK}" stroke-width="34" stroke-linecap="round"/><path d="M150,120 L196,6" stroke="{PINK}" stroke-width="16" stroke-linecap="round"/>
<path d="M40,60 L200,60 L182,232 L58,232 Z" fill="#DDF1FF" {o()}/><path d="M48,112 Q90,100 120,112 T194,110 L182,232 L58,232 Z" fill="{WATER}"/><path d="M40,60 L200,60 L182,232 L58,232 Z" fill="none" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>
<path d="M70,130 L78,200" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".7"/><circle cx="150" cy="160" r="9" fill="#fff" opacity=".6"/><circle cx="130" cy="196" r="6" fill="#fff" opacity=".6"/>'''
P['hearts']=heart(20,40,0.95)+heart(140,0,0.55,'#FF5C93')
P['caption']=f'''<rect x="10" y="60" width="226" height="140" rx="30" fill="{W}" {o()}/><path d="M60,175 L40,232 L104,190" fill="{W}" {o()}/><path d="M60,175 L40,232 L104,190" fill="{W}"/><rect x="18" y="68" width="210" height="124" rx="24" fill="{W}"/>
<text x="123" y="170" font-family="Arial Black,Arial" font-weight="900" font-size="120" text-anchor="middle" fill="{INK}">?</text>'''
BITES=[(210,48,40),(232,98,34),(170,22,30)]
def _m(id_,d): return f'<mask id="{id_}"><rect x="-50" y="-50" width="400" height="400" fill="#fff"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="{r+d}" fill="#000"/>' for x,y,r in BITES)+'</mask>'
P['cookie']=f'''<defs>{_m("bk",-7)}{_m("bd",0)}</defs>
<circle cx="120" cy="130" r="108" fill="{INK}" mask="url(#bk)"/>
<g mask="url(#bd)"><circle cx="120" cy="130" r="101" fill="#E3A35C"/><circle cx="120" cy="130" r="80" fill="#EDB673"/>
<ellipse cx="80" cy="100" rx="15" ry="12" fill="{DK}"/><ellipse cx="130" cy="160" rx="16" ry="13" fill="{DK}"/><ellipse cx="70" cy="170" rx="12" ry="10" fill="{DK}"/><ellipse cx="160" cy="100" rx="11" ry="9" fill="{DK}"/><ellipse cx="110" cy="210" rx="11" ry="8" fill="{DK}"/></g>
<circle cx="200" cy="150" r="6" fill="#E3A35C" {o("stroke-width='6'")}/><circle cx="214" cy="172" r="4" fill="#E3A35C" {o("stroke-width='5'")}/>'''
def bone():
    sh=lambda f,sw: f'<g fill="{f}" stroke="{INK if sw else f}" stroke-width="{sw}"><rect x="50" y="98" width="140" height="44" rx="14"/><circle cx="42" cy="92" r="32"/><circle cx="42" cy="148" r="32"/><circle cx="198" cy="92" r="32"/><circle cx="198" cy="148" r="32"/></g>'
    return f'<g transform="rotate(-32 120 120)">{sh(INK,26)}{sh(W,0)}<path d="M60,112 L180,112" stroke="#F2E4D0" stroke-width="0"/></g>'
P['bone']=bone()
P['spring']=f'''<rect x="30" y="196" width="190" height="34" rx="10" fill="{WOOD}" {o()}/><path d="M50,212 L200,212" stroke="{WOODD}" stroke-width="5"/>
<path d="M125,196 l-50,-20 l100,-22 l-100,-22 l100,-22 l-100,-22 l50,-18" fill="none" stroke="{INK}" stroke-width="30" stroke-linejoin="round" stroke-linecap="round"/>
<path d="M125,196 l-50,-20 l100,-22 l-100,-22 l100,-22 l-100,-22 l50,-18" fill="none" stroke="#CFD6E6" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/>
<rect x="60" y="40" width="130" height="34" rx="10" fill="{WOOD}" {o()}/>
<path d="M30,30 q-14,-14 0,-28 M222,30 q14,-14 0,-28" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'''
P['ghost']=f'''<path d="M40,230 L40,110 A80,80 0 0 1 200,110 L200,230 L170,205 L140,230 L110,205 L80,230 L60,210 Z" fill="{W}" {o()}/>
<ellipse cx="95" cy="115" rx="16" ry="24" fill="{INK}"/><ellipse cx="148" cy="115" rx="16" ry="24" fill="{INK}"/><ellipse cx="122" cy="170" rx="20" ry="26" fill="{INK}"/>'''
P['hourglass']=f'''<path d="M60,40 L180,40 Q180,100 130,130 Q180,160 180,220 L60,220 Q60,160 110,130 Q60,100 60,40Z" fill="#E8F6FF" {o()}/>
<path d="M78,70 L162,70 Q150,104 120,124 Q90,104 78,70Z" fill="{BUT}"/><path d="M120,140 L120,190" stroke="{BUT}" stroke-width="6"/><path d="M76,214 Q120,172 164,214Z" fill="{BUT}"/>
<rect x="34" y="16" width="172" height="30" rx="10" fill="{WOOD}" {o()}/><rect x="34" y="214" width="172" height="30" rx="10" fill="{WOOD}" {o()}/>'''
P['cube']=f'''<path d="M120,20 L220,70 L220,190 L120,240 L20,190 L20,70 Z" fill="{INK}" stroke="{INK}" stroke-width="{S*2}" stroke-linejoin="round"/>
<path d="M120,20 L220,70 L120,120 L20,70 Z" fill="#78CF62"/><path d="M20,70 L120,120 L120,240 L20,190 Z" fill="#A86B3F"/><path d="M220,70 L120,120 L120,240 L220,190 Z" fill="#8A5530"/>
<path d="M20,70 L120,120 L120,150 L100,140 L100,156 L70,141 L70,128 L45,116 L45,128 L20,115Z" fill="#5FB64B"/><path d="M220,70 L120,120 L120,148 L140,138 L140,152 L170,137 L170,122 L196,110 L196,124 L220,112Z" fill="#4E9C3C"/>
<rect x="44" y="168" width="14" height="14" fill="#7E4F2C"/><rect x="80" y="196" width="14" height="14" fill="#7E4F2C"/><rect x="160" y="170" width="14" height="14" fill="#6B4123"/><rect x="186" y="140" width="12" height="12" fill="#6B4123"/>'''
P['chair']=f'''<rect x="62" y="10" width="116" height="130" rx="22" fill="{WOOD}" {o()}/><rect x="80" y="28" width="80" height="94" rx="14" fill="{LIL}"/>
<rect x="66" y="150" width="14" height="86" rx="6" fill="{WOODD}" {o()}/><rect x="160" y="150" width="14" height="86" rx="6" fill="{WOODD}" {o()}/>
<rect x="40" y="130" width="160" height="38" rx="14" fill="{WOOD}" {o()}/><rect x="48" y="128" width="144" height="20" rx="10" fill="{LIL}"/>'''
P['mega']=f'''<path d="M30,100 L120,50 L120,190 L30,140 Z" fill="{SKY}" {o()}/><rect x="10" y="94" width="34" height="52" rx="10" fill="{LIL}" {o()}/><rect x="60" y="150" width="26" height="60" rx="10" fill="{LIL}" {o()}/>
<path d="M150,90 q22,30 0,60 M176,66 q40,54 0,108 M202,44 q56,76 0,152" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'''
P['balls']=f'''<circle cx="80" cy="150" r="66" fill="{PINK}" {o()}/><circle cx="168" cy="96" r="54" fill="{MINT}" {o()}/>
<circle cx="58" cy="126" r="14" fill="#fff" opacity=".7"/><circle cx="152" cy="78" r="11" fill="#fff" opacity=".7"/>
<path d="M14,228 q30,-12 60,0 M150,180 q24,-10 48,0" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'''
def die(x,y,r,pips):
    p=''.join(f'<circle cx="{a}" cy="{b}" r="11" fill="{INK}"/>' for a,b in pips)
    return f'<g transform="translate({x},{y}) rotate({r} 55 55)"><rect x="0" y="0" width="110" height="110" rx="24" fill="{W}" {o()}/>{p}</g>'
P['dice']=die(10,90,-14,[(30,30),(55,55),(80,80)])+die(120,40,12,[(30,30),(80,30),(55,55),(30,80),(80,80)])
P['bubble']=f'''<path d="M30,40 H210 a26,26 0 0 1 26,26 V156 a26,26 0 0 1 -26,26 H110 L60,226 L72,182 H30 a26,26 0 0 1 -26,-26 V66 a26,26 0 0 1 26,-26Z" fill="{W}" {o()}/>
<circle cx="70" cy="112" r="15" fill="{INK}"/><circle cx="120" cy="112" r="15" fill="{INK}"/><circle cx="170" cy="112" r="15" fill="{INK}"/>'''
P['drum']=f'''<path d="M60,236 C10,200 30,140 60,110 C64,150 84,150 80,120 C100,150 110,90 100,40 C150,80 170,130 150,180 C176,170 184,140 180,120 C220,170 210,220 170,236Z" fill="{RED}" {o()}/>
<path d="M80,236 C60,210 70,180 86,166 C92,186 104,180 104,160 C124,180 134,206 126,236Z" fill="{GOLD}"/>
<g transform="translate(40,-10) scale(0.78) rotate(-38 130 120)"><rect x="150" y="98" width="70" height="26" rx="10" fill="{W}" {o()}/><circle cx="222" cy="98" r="18" fill="{W}" {o()}/><circle cx="222" cy="124" r="18" fill="{W}" {o()}/><rect x="190" y="100" width="40" height="22" fill="{W}"/>
<ellipse cx="110" cy="111" rx="72" ry="58" fill="#C8743A" {o()}/><path d="M62,92 Q90,70 130,76" stroke="#E39A5C" stroke-width="12" fill="none" stroke-linecap="round"/></g>'''
def wheel(cols,ptr,hub):
    import math
    n=len(cols); seg=''
    for i,c in enumerate(cols):
        a0=2*math.pi*i/n-math.pi/2; a1=2*math.pi*(i+1)/n-math.pi/2; R=100
        seg+=f'<path d="M120,130 L{120+R*math.cos(a0):.1f},{130+R*math.sin(a0):.1f} A{R},{R} 0 0 1 {120+R*math.cos(a1):.1f},{130+R*math.sin(a1):.1f} Z" fill="{c}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
    return f'<circle cx="120" cy="130" r="104" fill="{INK}" stroke="{INK}" stroke-width="{S*2}"/>{seg}<circle cx="120" cy="130" r="20" fill="{hub}" {o("stroke-width=\'8\'")}/><path d="M96,10 L144,10 L120,50 Z" fill="{ptr}" {o()}/>'
P['wheel_lucky']=wheel([MINT,BUT,SKY,PINK,LIL,PEACH],GOLD,W)
P['wheel_risky']=wheel(['#3A2350',RED,'#3A2350',RED,'#3A2350',GOLD],RED,'#3A2350')
SQUEAK=f'<path d="M420,150 l40,-26 M436,196 l48,-6 M430,242 l42,16" stroke="{INK}" stroke-width="12" stroke-linecap="round"/><path d="M92,150 l-40,-26 M76,196 l-48,-6 M82,242 l-42,16" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
BANG=f'<g transform="translate(424,96) rotate(14)"><rect x="-16" y="-64" width="32" height="84" rx="14" fill="{RED}" {o()}/><circle cx="0" cy="48" r="17" fill="{RED}" {o()}/></g>'
ZZ=f'<text x="420" y="120" font-family="Arial Black,Arial" font-weight="900" font-size="72" fill="{LIL}" {o("stroke-width=\'10\'")}>z</text><text x="460" y="70" font-family="Arial Black,Arial" font-weight="900" font-size="52" fill="{LIL}" {o("stroke-width=\'9\'")}>z</text>'
SPARK=lambda x,y,s,c=GOLD: place(f'<path d="M0,-50 C6,-10 10,-6 50,0 C10,6 6,10 0,50 C-6,10 -10,6 -50,0 C-10,-6 -6,-10 0,-50Z" fill="{c}" {o("stroke-width=\'10\'")}/>',x,y,s)
def combo(h,prop,hs=0.8,hx=-6,hy=-14,px=286,py=286,ps=1.0): return place(h,hx,hy,hs)+place(prop,px,py,ps)
def lodge(plus):
    badge=f'<circle cx="0" cy="0" r="74" fill="{MINT if plus else PINK}" {o()}/><rect x="-44" y="-12" width="88" height="24" rx="12" fill="#fff"/>'+(f'<rect x="-12" y="-44" width="24" height="88" rx="12" fill="#fff"/>' if plus else '')
    return (f'<rect x="40" y="56" width="432" height="448" rx="40" fill="{WOOD}" {o()}/><rect x="80" y="96" width="352" height="368" rx="18" fill="#FFF4E6" stroke="{WOODD}" stroke-width="8"/>'
            f'<path d="M170,58 L256,0 L342,58" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/><circle cx="256" cy="6" r="16" fill="{GOLD}" {o("stroke-width=\'8\'")}/>'
            +place(head('open','w'),112,150,0.56)+place(badge,440,450,1))
ICONS={
 'lodge_on':(lodge(True),'#C9F5E4'),
 'lodge_off':(lodge(False),'#FFD3E2'),
 'oh_no_anyways':(head('flat','smirk',SWEAT),'#FFE8C2'),
 'clicker_train_me':(combo(head('happy','open'),P['clicker']),'#D9E9FF'),
 'hydrate':(combo(head('happy','w'),P['cup']),'#CDE8FF'),
 'disappointed':(head('sad','frown'),'#FFD9CF'),
 'sexy_meow':(combo(head('sly','cat'),P['hearts'],px=300,py=300,ps=0.9),'#FFD3E2'),
 'what_bottom_text':(combo(head('open','flat'),P['caption'],py=300),'#E6DEFF'),
 'cartoon_bite':(combo(head('squint','fang'),P['cookie'],px=290,py=290),'#FFE8C2'),
 'good_boy':(combo(head('happy','open'),P['bone'],px=280,py=290),'#D3F5E6'),
 'wooden_boing':(combo(head('shock','open'),P['spring']),'#FFE2CC'),
 'smg4_scary':(combo(head('shadow','flat',over='shadow'),P['ghost'],px=300,py=290,ps=0.92),'#DCCFFF'),
 'one_eternity_later':(combo(head('flat','flat',ZZ.replace('420','330').replace('460','370') if False else ''),P['hourglass'],px=290,py=280),'#FFF0C9'),
 'iaifm':(combo(head('shock','open'),P['cube'],px=280,py=270)+BANG.replace('translate(424,96)','translate(424,80)'),'#D5F2C9'),
 'posture_check':(combo(head('open','w'),P['chair'],px=296,py=270),'#E6DEFF'),
 'text_to_speech':(combo(head('open','open'),P['mega'],px=284,py=284),'#CDE8FF'),
 'fox_squeak':(head('squint','open',SQUEAK),'#FFE2CC'),
 'wiggles_your_balls':(combo(head('happy','w'),P['balls'],px=282,py=280),'#FFD3E2'),
 'lets_go_gambling':(combo(head('shock','open'),P['dice'],px=278,py=270)+SPARK(70,70,0.7),'#FFF0C9'),
 'just_wanna_talk':(combo(head('flat','flat'),P['bubble'],px=280,py=286),'#DDE9FF'),
 'lava_chicken':(combo(head('shock','open'),P['drum'],px=282,py=276),'#FFD9CF'),
 'lucky_wheel':(combo(head('happy','open'),P['wheel_lucky'],px=272,py=262)+SPARK(470,250,0.55)+SPARK(60,80,0.45,MINT),'#FFF0C9'),
 'risky_wheel':(combo(head('open','frown',SWEAT),P['wheel_risky'],px=272,py=262),'#E0D2F5'),
}
if __name__=='__main__':
    import os; os.makedirs('svg',exist_ok=True); os.makedirs('png',exist_ok=True)
    for k,(b,t) in ICONS.items(): open(f'svg/{k}.svg','w').write(svg(b,"-20 -20 552 552"))
    print(len(ICONS))
