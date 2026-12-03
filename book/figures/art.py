import sys, pathlib; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from svgkit import *
import math
def cover():
    W,H=1000,760
    o=head(W,H).replace('<rect width="1000" height="760" fill="#FFFFFF"/>','')
    pts=[(110,640),(250,560),(380,600),(500,470),(640,500),(740,350),(880,250)]
    cols=["blue","blue","green","green","green","orange","orange"]
    d="M"+" ".join(f"{x} {y}" if i==0 else f"Q{(pts[i-1][0]+x)/2} {min(pts[i-1][1],y)-40} {x} {y}" for i,(x,y) in enumerate(pts))
    o+=f'<path d="{d}" fill="none" stroke="#CBD5E1" stroke-width="5" stroke-dasharray="2 14" stroke-linecap="round"/>'
    for i,((x,y),c) in enumerate(zip(pts,cols)):
        r=30+i*5
        o+=circle(x,y,r,c,seed=200+i)
        f,s,t=PAL[c]
        o+=f'<text x="{x}" y="{y}" text-anchor="middle" dominant-baseline="middle" font-size="{18+i*1.6}" font-weight="700" fill="{t}">L{i}</text>'
    # summit: a system of connected boxes
    for (x,y,w,h,c,sd) in [(800,60,90,60,"blue",301),(910,110,70,70,"green",302),(830,150,60,45,"orange",303)]:
        o+=box(x,y,w,h,c,seed=sd,rad=12)
    o+=arrow(890,90,912,118,color="#94A3B8",width=2)
    o+=arrow(860,122,858,148,color="#94A3B8",width=2)
    return o+"</svg>"
def part3():
    W,H=700,260
    o=head(W,H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>','')
    from figures import doc_icon, cylinder, bubble
    o+=doc_icon(40,90,1.3)
    o+=arrow(130,130,230,130,color="#22A06B",bend=-10)
    o+=f'<g>'+cylinder(310,80,120,90,"blue","").replace('<text','<text display="none"')+'</g>'
    o+=arrow(380,130,470,130,hot=True,bend=-10,width=3)
    o+=box(480,85,180,90,"orange",seed=401)
    for k in range(3): o+=f'<path d="M505 {112+k*18} q60 -3 {120-k*25} 0" stroke="#F08A24" stroke-width="4" stroke-linecap="round" fill="none" opacity=".7"/>'
    o+=f'<circle cx="640" cy="160" r="13" fill="#fff" stroke="#22A06B" stroke-width="2.4" filter="url(#sh)"/><path d="M634 160 l4 4 l8 -8" stroke="#15803D" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    return o+"</svg>"
open(HERE/"cover.svg","w").write(cover()); open(HERE/"part3.svg","w").write(part3())
